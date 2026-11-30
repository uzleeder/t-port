"""Measure T-AI's language understanding on the benchmark. Deterministic and offline."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from app.ai.benchmarks.synthetic import NEGATIVES, synthetic_cases
from app.ai.trip import TripDetails, extract_trip
from app.ai.understanding import Understander
from app.services.catalog import LocationCatalog

CASES = Path(__file__).with_name("language_cases.jsonl")
TRIP_CASES = Path(__file__).with_name("trip_cases.jsonl")
ABROAD_CASES = Path(__file__).with_name("abroad_cases.jsonl")
TRIP_FIELDS = (
    "adults", "people", "children", "child_ages", "family", "days", "nights", "start_date", "end_date",
    "budget_amount", "budget_currency", "budget_excludes", "interests", "stay", "plan_requested",
)  # fmt: skip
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
    trip_case_accuracy: float  # trip-detail cases where every extracted field is exactly right
    trip_field_accuracy: float  # share of expected fields extracted correctly (and nothing extra)
    trip_total: int
    abroad_accuracy: float  # AI-04: places outside Uzbekistan recognised (and not invented)
    abroad_failures: list[str]
    trip_failures: list[str]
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

    trip_ok = field_ok = field_n = 0
    trip_failures: list[str] = []
    trip_cases = [json.loads(x) for x in TRIP_CASES.read_text(encoding="utf-8").splitlines() if x.strip()]
    for c in trip_cases:
        got = _trip_fields(extract_trip(c["text"], TODAY))
        want = c["expect"]
        keys = set(got) | set(want)
        field_n += len(keys)
        field_ok += sum(got.get(k) == want.get(k) for k in keys)
        if got == want:
            trip_ok += 1
        else:
            trip_failures.append(f"{c['id']}: got {got}, expected {want}")

    abroad_ok = 0
    abroad_failures: list[str] = []
    abroad_cases = [json.loads(x) for x in ABROAD_CASES.read_text(encoding="utf-8").splitlines() if x.strip()]
    for c in abroad_cases:
        got = [pid for pid, _ in u.prepare(c["text"]).abroad]
        if (got[:1] or [None])[0] == c["abroad"]:
            abroad_ok += 1
        else:
            abroad_failures.append(f"{c['id']}: got {got}, expected {c['abroad']}")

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
        trip_case_accuracy=round(trip_ok / len(trip_cases), 3),
        trip_field_accuracy=round(field_ok / field_n, 3) if field_n else 1.0,
        trip_total=len(trip_cases),
        abroad_accuracy=round(abroad_ok / len(abroad_cases), 3),
        abroad_failures=abroad_failures,
        trip_failures=trip_failures,
        p95_latency_ms=round(timings[int(len(timings) * 0.95) - 1], 1),
    )


def _trip_fields(t: TripDetails) -> dict:
    """Comparable view of the stated trip fields (dates as MM-DD, since the year is inferred)."""
    out: dict = {}
    for f in TRIP_FIELDS:
        v = getattr(t, f)
        if v in (None, (), False):
            continue
        if isinstance(v, date):
            v = v.strftime("%m-%d")
        elif isinstance(v, Decimal):
            v = format(v.normalize(), "f")
        elif isinstance(v, tuple):
            v = sorted(v) if v and isinstance(v[0], str) else list(v)
        out[f] = v
    return out
