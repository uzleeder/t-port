"""Placeholder stations from the demo days: test fixtures only.

Generic rail and bus points ("Samarkand railway station") and door-to-door city points that the
demo timetable and the TEST booking feed refer to. They are not a verified station registry, so
the app ships only the airports (``app.data.reference.STATIONS``).
"""

from app.data.reference import _CITIES, STATIONS
from app.domain.models import Station, StationKind

_RAIL = StationKind.RAIL_STATION
_BUS = StationKind.BUS_TERMINAL

_PLACEHOLDERS = (
    Station("tashkent-rail", "Tashkent railway station", "tashkent", _RAIL),
    Station("tashkent-bus", "Tashkent intercity bus terminal", "tashkent", _BUS),
    Station("samarkand-rail", "Samarkand railway station", "samarkand", _RAIL),
    Station("samarkand-bus", "Samarkand bus terminal", "samarkand", _BUS),
    Station("bukhara-rail", "Bukhara railway station", "bukhara", _RAIL),
    Station("bukhara-bus", "Bukhara bus terminal", "bukhara", _BUS),
    Station("khiva-rail", "Khiva railway station", "khiva", _RAIL),
    Station("khiva-bus", "Khiva bus stop", "khiva", _BUS),
    Station("urgench-rail", "Urgench railway station", "urgench", _RAIL),
    Station("urgench-bus", "Urgench bus terminal", "urgench", _BUS),
    Station("navoi-rail", "Navoi railway station", "navoi", _RAIL),
    Station("karshi-rail", "Karshi railway station", "karshi", _RAIL),
    Station("karshi-bus", "Karshi bus terminal", "karshi", _BUS),
    Station("termez-rail", "Termez railway station", "termez", _RAIL),
    Station("jizzakh-bus", "Jizzakh bus terminal", "jizzakh", _BUS),
    Station("andijan-rail", "Andijan railway station", "andijan", _RAIL),
    Station("andijan-bus", "Andijan bus terminal", "andijan", _BUS),
    Station("namangan-rail", "Namangan railway station", "namangan", _RAIL),
    Station("namangan-bus", "Namangan bus terminal", "namangan", _BUS),
    Station("fergana-rail", "Fergana railway station", "fergana", _RAIL),
    Station("fergana-bus", "Fergana bus terminal", "fergana", _BUS),
    Station("kokand-rail", "Kokand railway station", "kokand", _RAIL),
    Station("kokand-bus", "Kokand bus terminal", "kokand", _BUS),
    # Door-to-door points for on-demand services such as taxis.
    *(
        Station(f"{loc.id}-city", f"{loc.name} (door-to-door)", loc.id, StationKind.CITY_POINT)
        for loc in _CITIES
    ),
)

FIXTURE_STATIONS: tuple[Station, ...] = STATIONS + _PLACEHOLDERS
