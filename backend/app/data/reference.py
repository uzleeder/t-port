"""Reference geography for the initial market (Uzbekistan).

City names, regions and approximate coordinates are public geographic facts.
Stations are the 11 airports only (verified IATA codes, see app/data/regions.py).
The generic rail/bus points of the demo days are test fixtures now
(tests/support/fixture_stations.py).
"""

from app.data.administrative import administrative_locations
from app.domain.models import Location, Station, StationKind

TZ = "Asia/Tashkent"

_CITIES: tuple[Location, ...] = (
    Location(
        "tashkent",
        "Tashkent",
        "UZ",
        "Tashkent City",
        TZ,
        41.2995,
        69.2401,
        ("Toshkent", "Ташкент", "Tashkent City", "Toshkent shahri"),
    ),
    Location(
        "samarkand", "Samarkand", "UZ", "Samarkand Region", TZ, 39.6542, 66.9597, ("Samarqand", "Самарканд")
    ),
    Location("bukhara", "Bukhara", "UZ", "Bukhara Region", TZ, 39.7681, 64.4556, ("Buxoro", "Бухара")),
    Location("khiva", "Khiva", "UZ", "Khorezm Region", TZ, 41.3783, 60.3639, ("Xiva", "Хива")),
    Location("urgench", "Urgench", "UZ", "Khorezm Region", TZ, 41.5500, 60.6333, ("Urganch", "Ургенч")),
    Location("nukus", "Nukus", "UZ", "Republic of Karakalpakstan", TZ, 42.4531, 59.6103, ("Nukus", "Нукус")),
    Location("navoi", "Navoi", "UZ", "Navoiy Region", TZ, 40.0844, 65.3792, ("Navoiy", "Навои")),
    Location("karshi", "Karshi", "UZ", "Kashkadarya Region", TZ, 38.8606, 65.7891, ("Qarshi", "Карши")),
    Location("termez", "Termez", "UZ", "Surkhandarya Region", TZ, 37.2242, 67.2783, ("Termiz", "Термез")),
    Location("jizzakh", "Jizzakh", "UZ", "Jizzakh Region", TZ, 40.1158, 67.8422, ("Jizzax", "Джизак")),
    Location("andijan", "Andijan", "UZ", "Andijan Region", TZ, 40.7821, 72.3442, ("Andijon", "Андижан")),
    Location("namangan", "Namangan", "UZ", "Namangan Region", TZ, 40.9983, 71.6726, ("Namangan", "Наманган")),
    Location(
        "fergana", "Fergana", "UZ", "Fergana Region", TZ, 40.3842, 71.7843, ("Farg'ona", "Fargona", "Фергана")
    ),
    Location("kokand", "Kokand", "UZ", "Fergana Region", TZ, 40.5286, 70.9425, ("Qo'qon", "Qoqon", "Коканд")),
)

LOCATIONS = _CITIES + administrative_locations(_CITIES, TZ)

_AIR = StationKind.AIRPORT

# Airports only: the IATA codes and names are the verified ones in app/data/regions.py. T-Port has
# no verified rail or bus station registry, so it lists none (rail and bus tickets are bought on
# the providers' websites, which show their own stations).
STATIONS: tuple[Station, ...] = (
    Station("tashkent-air", "Tashkent International Airport", "tashkent", _AIR, "TAS"),
    Station("samarkand-air", "Samarkand International Airport", "samarkand", _AIR, "SKD"),
    Station("bukhara-air", "Bukhara International Airport", "bukhara", _AIR, "BHK"),
    Station("urgench-air", "Urgench International Airport", "urgench", _AIR, "UGC"),
    Station("nukus-air", "Nukus Airport", "nukus", _AIR, "NCU"),
    Station("termez-air", "Termez Airport", "termez", _AIR, "TMJ"),
    Station("andijan-air", "Andijan Airport", "andijan", _AIR, "AZN"),
    Station("fergana-air", "Fergana International Airport", "fergana", _AIR, "FEG"),
    Station("namangan-air", "Namangan Airport", "namangan", _AIR, "NMA"),
    Station("karshi-air", "Karshi Airport", "karshi", _AIR, "KSQ"),
    Station("navoi-air", "Navoi International Airport", "navoi", _AIR, "NVI"),
)
