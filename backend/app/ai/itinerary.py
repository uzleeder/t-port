"""Day-by-day trip plans, built only from T-Port's regional guide (AI-06).

Every stop is a place from the owner's guide (``app/data/region_guide.json``, exported from the
website's region guide) and carries the guide's own source link. Nothing else is added:

* no opening hours, clock times, distances or travel times (T-Port has none of these), so a day is
  a short list of stops in the guide's order, with "check opening hours locally" notes;
* where the owner wrote a day-by-day route (Samarkand), it is followed as written;
* places the guide itself calls an excursion or a separate outing get a day of their own, flagged
  so the traveller checks transport there first;
* stated interests decide which places are kept when there are more places than days, never the
  order within a day;
* if the guide runs out of places, the remaining days say so instead of inventing activities.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from functools import cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "region_guide.json"
# The same guide in Uzbek (official Latin), translated from the English text; see its "about".
DATA_UZ = DATA.with_name("region_guide_uz.json")

MAX_DAYS = 14
STOPS_PER_DAY = 3

# How the guide's own text marks a place that needs its own trip out of town.
_OUTING = re.compile(
    r"excursion|separate (?:\w+ )?(?:outing|journey|trip|archaeological stop)|travelling out|"
    r"\bremote\b|specialist trip|overnight",
    re.IGNORECASE,
)

# Interests (TripDetails vocabulary) -> which guide places serve them. Matched on the guide's own
# category, name and text; "kids" has no reliable guide signal, so it is reported, not guessed.
_INTEREST_CATEGORIES = {"history": {"heritage"}, "museums": {"culture"}}
_INTEREST_WORDS = {
    "museums": r"museum",
    "nature": r"mountain|lake|reservoir|park|garden|plateau|waterfall|forest|trail|wetland|river|nature",
    "shopping": r"bazaar|market|stalls|trading domes|workshop",
    "food": r"bazaar|bread|dish|dried fruit|spices",
}


@dataclass(frozen=True, slots=True)
class Stop:
    slug: str
    name: str
    category: str  # heritage | culture | outdoors (the guide's categories)
    text: str  # the guide's text (or the owner's card description when the guide line is empty)
    source: str
    location: str | None  # the owner's location line, when there is one
    outing: bool  # the guide calls it an excursion / separate outing


@dataclass(frozen=True, slots=True)
class Day:
    number: int
    date: date | None
    kind: str  # "route" (owner's route), "guide", "outing", "free"
    stops: tuple[Stop, ...]
    options: bool = False  # True: the stops are alternatives ("Konigil or Urgut"), pick one


@dataclass(frozen=True, slots=True)
class Itinerary:
    region_id: str
    days: tuple[Day, ...]
    basis: str  # "owner_route" (owner's day-by-day route, extended from the guide) or "guide"
    intro: str
    more: tuple[Stop, ...]  # guide places that did not fit
    notes: tuple[str, ...] = field(default=())  # message keys: "kids_none", "travel_days", ...
    interests_unmatched: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class _Guide:
    intro: str
    route: str | None
    stops: tuple[Stop, ...]


@cache
def _guides() -> dict[str, _Guide]:
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    out = {}
    for rid, g in raw["regions"].items():
        stops = []
        for p in g["places"]:
            text = p["text"] or p["about"] or ""
            source = p["source"] if p["text"] or not p["about_source"] else p["about_source"]
            stops.append(
                Stop(
                    slug=p["slug"],
                    name=p["name"],
                    category=p["category"],
                    text=text,
                    source=source,
                    location=p["location"],
                    outing=bool(_OUTING.search(text)),
                )
            )
        out[rid] = _Guide(intro=g["intro"], route=g["route"], stops=tuple(stops))
    return out


@cache
def _uzbek() -> dict:
    return json.loads(DATA_UZ.read_text(encoding="utf-8"))["regions"]


def translated(region_id: str, slug: str, lang: str) -> dict[str, str] | None:
    """Name, text and location of a guide place in ``lang`` (only Uzbek besides English)."""
    if lang != "uz":
        return None
    return _uzbek().get(region_id, {}).get("places", {}).get(slug)


def intro_in(region_id: str, lang: str) -> str | None:
    return _uzbek().get(region_id, {}).get("intro") if lang == "uz" else None


def guide_regions() -> frozenset[str]:
    return frozenset(_guides())


def guide_stops(region_id: str) -> tuple[Stop, ...]:
    g = _guides().get(region_id)
    return g.stops if g else ()


def _fold(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower().replace("’", "'")).strip()


def _find(stops: tuple[Stop, ...], label: str) -> Stop | None:
    """The guide place a route label names ("Bibi-Khanym" -> "Bibi-Khanym Mosque")."""
    key = _fold(label)
    for s in stops:
        if _fold(s.name) == key:
            return s
    for s in stops:
        name = _fold(s.name)
        if name.startswith(key) or f" {key}" in f" {name}":
            return s
    return None


def _route_days(guide: _Guide) -> tuple[list[list[Stop]], list[Stop]]:
    """Parse "Day 1: A → B. Day 2: C → D. Add E or F on day 3." into days and day-3 options."""
    days: list[list[Stop]] = []
    options: list[Stop] = []
    if not guide.route:
        return days, options
    for m in re.finditer(r"Day \d+:\s*([^.]+)\.", guide.route):
        day = [s for label in m.group(1).split("→") if (s := _find(guide.stops, label.strip()))]
        if day:
            days.append(day)
    m = re.search(r"Add (.+?) on day \d+", guide.route)
    if m:
        options = [s for label in re.split(r",| or ", m.group(1)) if (s := _find(guide.stops, label.strip()))]
    return days, options


def serves(stop: Stop, interest: str) -> bool:
    if stop.category in _INTEREST_CATEGORIES.get(interest, ()):
        return True
    words = _INTEREST_WORDS.get(interest)
    return bool(words and re.search(words, f"{stop.name} {stop.text}", re.IGNORECASE))


def _companions(outing: Stop, pool: list[Stop]) -> list[Stop]:
    """Places the guide puts next to an outing ("A historic garden setting near Urgut")."""
    words = [w for w in re.findall(r"[A-Z][\w-]{4,}", outing.name) if w.lower() not in {"bazaar", "village"}]
    return [s for s in pool if not s.outing and any(w in s.text for w in words)]


def build_itinerary(
    region_id: str,
    days: int,
    interests: tuple[str, ...] = (),
    start_date: date | None = None,
    with_travel: bool = False,
) -> Itinerary | None:
    """A ``days``-day plan for a region, or None when T-Port has no guide for it."""
    guide = _guides().get(region_id)
    if guide is None or days < 1:
        return None
    days = min(days, MAX_DAYS)
    plan: list[tuple[str, list[Stop], bool]] = []  # (kind, stops, options)
    used: set[str] = set()

    route, route_options = _route_days(guide)
    basis = "owner_route" if route else "guide"
    for day in route[:days]:
        plan.append(("route", day, False))
        used.update(s.slug for s in day)
    if route and len(plan) < days and route_options:
        plan.append(("outing", route_options, True))
        used.update(s.slug for s in route_options)

    remaining = [s for s in guide.stops if s.slug not in used]
    outings = [s for s in remaining if s.outing]
    core = [s for s in remaining if not s.outing]

    def wanted(s: Stop) -> bool:
        return any(serves(s, i) for i in interests)

    free_days = days - len(plan)
    if free_days > 0:
        # The region's main places come first; outings (a day each) use the days left over.
        town_days = min(free_days, -(-len(core) // STOPS_PER_DAY))
        outing_days = min(len(outings), free_days - town_days)
        chosen_outings = sorted(outings, key=lambda s: not wanted(s))[:outing_days]
        slots = town_days * STOPS_PER_DAY
        keep = set(s.slug for s in sorted(core, key=lambda s: not wanted(s))[:slots])
        # Companions of a chosen outing travel with it rather than filling a town day.
        companions = {o.slug: [c for c in _companions(o, core) if c.slug in keep] for o in chosen_outings}
        travelling = {c.slug for cs in companions.values() for c in cs}
        town = [s for s in core if s.slug in keep and s.slug not in travelling]
        for i in range(town_days):
            chunk = town[i * STOPS_PER_DAY : (i + 1) * STOPS_PER_DAY]
            plan.append(("guide" if chunk else "free", chunk, False))
        for o in sorted(chosen_outings, key=lambda s: guide.stops.index(s)):
            plan.append(("outing", [o, *companions[o.slug]], False))
        used.update(s.slug for _, stops, _ in plan for s in stops)
        # A town day left empty because outings took the places: drop it if outings remain unused.
        plan = [p for p in plan if p[0] != "free"] + [p for p in plan if p[0] == "free"]
    while len(plan) < days:
        plan.append(("free", [], False))

    more = tuple(s for s in guide.stops if s.slug not in used)
    out_days = tuple(
        Day(
            number=i + 1,
            date=start_date + timedelta(days=i) if start_date else None,
            kind=kind,
            stops=tuple(stops),
            options=options,
        )
        for i, (kind, stops, options) in enumerate(plan[:days])
    )
    notes = ["no_hours"]
    if with_travel:
        notes.append("travel_days")
    if any(d.kind == "outing" for d in out_days):
        notes.append("outing_transport")
    if any(d.kind == "free" for d in out_days):
        notes.append("guide_exhausted")
    unmatched = tuple(i for i in interests if not any(serves(s, i) for s in guide.stops))
    return Itinerary(
        region_id=region_id,
        days=out_days,
        basis=basis,
        intro=guide.intro,
        more=more,
        notes=tuple(notes),
        interests_unmatched=unmatched,
    )
