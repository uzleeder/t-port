"""Reproducible synthetic misspellings for the place matcher (labelled synthetic, seeded).

Error types (from the T-AI specification): missing, extra, transposed and wrong characters
(wrong = a neighbouring keyboard key), and apostrophe variants. Each misspelled place is used
alone and with the Uzbek case endings -dan / -ga, which is how places appear in requests.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from app.ai.places import _NEAR

# Main cities with the spellings people type (Uzbek Latin and English). Expected id = catalogue id.
PLACES: dict[str, tuple[str, ...]] = {
    "tashkent": ("Toshkent", "Tashkent"),
    "samarkand": ("Samarqand", "Samarkand"),
    "bukhara": ("Buxoro", "Bukhara"),
    "khiva": ("Xiva", "Khiva"),
    "urgench": ("Urganch", "Urgench"),
    "nukus": ("Nukus",),
    "navoi": ("Navoiy", "Navoi"),
    "karshi": ("Qarshi", "Karshi"),
    "termez": ("Termiz", "Termez"),
    "jizzakh": ("Jizzax", "Jizzakh"),
    "andijan": ("Andijon", "Andijan"),
    "namangan": ("Namangan",),
    "fergana": ("Farg'ona", "Fergana"),
    "kokand": ("Qo'qon", "Kokand"),
}

# Everyday words (not in the matcher's built-in list) that must stay untouched.
NEGATIVES = (
    "maktab", "ishxona", "do'kon", "bozor", "bozorga", "ovqat", "restoran", "muzey", "muzeyga",
    "chiroyli", "qimmat", "arzonroq", "tezroq", "kechqurun", "ertalab", "tushlik", "dam", "olish",
    "hamma", "joylar", "vaqtida", "soatda", "pulim", "naqd", "kartaga", "vokzal", "vokzalga",
    "aeroport", "aeroportga", "bekat", "metroga", "uyimga", "ishga", "dachaga", "tog'ga",
    "dengizga", "kinoteatr", "kitob", "do'stim", "akam", "opam", "onam", "otam", "farzandim",
    "station", "airport", "museum", "market", "ticket", "tickets", "price", "weekend", "holiday",
    "mountains", "beach", "breakfast", "luggage", "passport", "return", "single", "seats",
    "вокзал", "аэропорт", "рынок", "музей", "цена", "утром", "вечером", "выходные", "гостиница",
    "ресторан", "метро", "дети", "ребенок",
)  # fmt: skip


@dataclass(frozen=True, slots=True)
class SyntheticCase:
    text: str
    expected: str  # catalogue location id
    error: str  # deletion | insertion | transposition | substitution | apostrophe
    ending: str  # "", "dan" or "ga"


def _mutations(word: str, rng: random.Random) -> list[tuple[str, str]]:
    w = word.lower()
    inner = range(1, len(w) - 1)  # keep the first and last letters (people rarely miss those)
    out = []
    i = rng.choice(list(inner))
    out.append((w[:i] + w[i + 1 :], "deletion"))
    i = rng.choice(list(inner))
    near = sorted(_NEAR.get(w[i], {w[i]}))
    out.append((w[:i] + rng.choice(near) + w[i:], "insertion"))
    i = rng.choice(list(range(1, len(w) - 2)) or [1])
    out.append((w[:i] + w[i + 1] + w[i] + w[i + 2 :], "transposition"))
    i = rng.choice(list(inner))
    if w[i] in _NEAR:
        out.append((w[:i] + rng.choice(sorted(_NEAR[w[i]])) + w[i + 1 :], "substitution"))
    if "'" in w:
        out.append((w.replace("'", "ʻ"), "apostrophe"))
        out.append((w.replace("'", ""), "apostrophe"))
    return [(m, e) for m, e in out if m != w]


def synthetic_cases(seed: int = 20261124) -> list[SyntheticCase]:
    rng = random.Random(seed)  # noqa: S311 - reproducible test data, not security
    cases = []
    for loc_id, spellings in PLACES.items():
        for spelling in spellings:
            if len(spelling) < 5:
                continue  # too short to misspell meaningfully (Xiva, Nukus are covered unmodified)
            for typo, error in _mutations(spelling, rng):
                for ending in ("", "dan", "ga"):
                    text = typo + ending
                    cases.append(SyntheticCase(text[:1].upper() + text[1:], loc_id, error, ending))
    return cases
