"""Measure T-AI's language understanding on the benchmark. Deterministic and offline."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from app.ai.benchmarks.synthetic import NEGATIVES, synthetic_cases
from app.ai.understanding import Understander
from app.services.catalog import LocationCatalog

CASES = Path(__file__).with_name("language_cases.jsonl")
TODAY = date(2026, 11, 24)


def load_cases() -> list[dict]:
    return [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines() if line.strip()]


@dataclass
class Report:
    route_accuracy: float  # hand-written requests: origin and destination both right
    route_total: int
    route_failures: list[str]
    date_accuracy: float
    language_accuracy: float
    synthetic_resolved: float  # misspelled place found (applied or suggested) and correct
    synthetic_auto: float  # share applied automatically (no question needed)
    synthetic_wrong: float  # resolved to the WRONG place (must stay near 0)
    synthetic_total: int
    false_positive_rate: float  # everyday words T-AI asked about ("did you mean …?")
    false_positive_auto_rate: float  # everyday words silently turned into places (must be 0)
    p95_latency_ms: float

    def as_dict(self) -> dict:
        return self.__dict__.copy()


def evaluate(catalog: LocationCatalog, *, auto: float | None = None, suggest: float | None = None) -> Report:
    u = Understander(catalog, **{k: v for k, v in {"auto": auto, "suggest": suggest}.items() if v})
    rel = {"today": TODAY, "tomorrow": TODAY + timedelta(days=1)}

    route_ok = date_ok = date_n = lang_ok = 0
    failures: list[str] = []
    timings: list[float] = []
    cases = [c for c in load_cases() if not c.get("known_gap")]
    for c in cases:
        t0 = time.perf_counter()
        res = u.understand(c["text"], TODAY, confirm_suggestions=True)
        timings.append((time.perf_counter() - t0) * 1000)
        got = (res.intent.origin_id, res.intent.destination_id)
        if got == (c["origin"], c["destination"]):
            route_ok += 1
        else:
            failures.append(f"{c['id']}: {c['text']!r} -> {got}, expected {(c['origin'], c['destination'])}")
        if "date" in c:
            date_n += 1
            date_ok += res.intent.travel_date == rel[c["date"]].isoformat()
        lang_ok += res.language.code == c["lang"]

    syn = synthetic_cases()
    resolved = auto_n = wrong = exact = 0
    for s in syn:
        t0 = time.perf_counter()
        r = u.matcher.correct(s.text)
        timings.append((time.perf_counter() - t0) * 1000)
        if not r.corrections and s.expected in u.matcher.exact_ids(s.text):
            resolved += 1  # e.g. Qoqon / Fargʻona: an accepted spelling, nothing to correct
            auto_n += 1
            exact += 1
        elif r.corrections:
            c0 = r.corrections[0]
            if c0.location_id == s.expected:
                resolved += 1
                auto_n += c0.action == "auto"
            else:
                wrong += 1
    neg = [u.matcher.correct(w).corrections for w in NEGATIVES]
    fp = sum(bool(c) for c in neg)
    fp_auto = sum(any(x.action == "auto" for x in c) for c in neg)

    timings.sort()
    return Report(
        route_accuracy=round(route_ok / len(cases), 3),
        route_total=len(cases),
        route_failures=failures,
        date_accuracy=round(date_ok / date_n, 3) if date_n else 1.0,
        language_accuracy=round(lang_ok / len(cases), 3),
        synthetic_resolved=round(resolved / len(syn), 3),
        synthetic_auto=round(auto_n / len(syn), 3),
        synthetic_wrong=round(wrong / len(syn), 3),
        synthetic_total=len(syn),
        false_positive_rate=round(fp / len(NEGATIVES), 3),
        false_positive_auto_rate=round(fp_auto / len(NEGATIVES), 3),
        p95_latency_ms=round(timings[int(len(timings) * 0.95) - 1], 1),
    )
