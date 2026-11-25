"""Turns the real provider directory into "search directly with providers" options for a route.

These options are never journeys: they carry no price, time or availability, are not ranked by
anything unknown, and always say that route coverage must be checked on the provider's website
(no provider has confirmed its route coverage to T-Port yet).
"""

from __future__ import annotations

from dataclasses import dataclass

from app.data.regions import AIRPORTS, REGIONS, Region
from app.domain.models import Location, TransportMode
from app.providers.directory import DirectoryProvider, booking_target, route_options
from app.services.catalog import _fold

CHECK_WITH_PROVIDER = "check_with_provider"
COVERAGE_CONFIRMED = "confirmed"
COVERAGE_NOT_CONFIRMED = "not_confirmed"


@dataclass(frozen=True, slots=True)
class ProviderOption:
    provider: DirectoryProvider
    url: str
    modes: tuple[TransportMode, ...]  # the provider's modes that the search asked for
    coverage: str
    data_status: str = CHECK_WITH_PROVIDER


def region_of(location: Location) -> Region | None:
    """The first-level region of a city, district or region (English or Uzbek region names)."""
    key = _fold(location.region)
    if key == _fold("Namangan shahri"):
        key = _fold("Namangan viloyati")
    return next((r for r in REGIONS if key in (_fold(r.catalog_region), _fold(r.name_uz))), None)


def airport_note(location: Location) -> str | None:
    """Explain how to reach ``location`` by air when it has no airport of its own."""
    if location.id.startswith("region-") or any(a.location_id == location.id for a in AIRPORTS.values()):
        return None
    region = region_of(location)
    if region is None:
        return None
    codes = [a.iata for a in region.airports] or list(region.nearest_airports)
    if not codes:
        return None
    hubs = ", ".join(f"{AIRPORTS[c].city} ({c})" for c in codes)
    return f"{location.name} has no airport. The nearest: {hubs}; continue by road or rail."


def options_for_route(
    origin: Location, destination: Location, modes: frozenset[TransportMode]
) -> list[ProviderOption]:
    out = []
    wanted = modes or frozenset(TransportMode)
    for p in route_options(modes):
        url = booking_target(p)
        if url is None:  # never offer a link that fails the redirect allow-list
            continue
        served = p.supported_location_ids
        covered = served is not None and {origin.id, destination.id} <= served
        out.append(
            ProviderOption(
                provider=p,
                url=url,
                modes=tuple(m for m in TransportMode if m in p.modes and m in wanted),
                coverage=COVERAGE_CONFIRMED if covered else COVERAGE_NOT_CONFIRMED,
            )
        )
    return out


def route_access_notes(origin: Location, destination: Location, modes: frozenset[TransportMode]) -> list[str]:
    """Plain facts about reaching the endpoints, e.g. a destination without an airport."""
    notes: list[str] = []
    if not modes or TransportMode.FLIGHT in modes:
        for loc in (origin, destination):
            note = airport_note(loc)
            if note and note not in notes:
                notes.append(note)
    return notes
