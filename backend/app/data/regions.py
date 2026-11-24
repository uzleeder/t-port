"""Uzbekistan's 14 first-level regions for destination discovery (Phase 4).

Hierarchy: country -> region (here) -> city or district (``reference.py`` / ``administrative.py``)
-> station or airport. Region ids match the website's Explore pages (``/explore/<id>``).

Airports are listed by their public IATA codes, which identify real, operating airports. The
station list in ``reference.py`` is a set of generic demo anchor points, not a verified station
registry, so rail and bus stations are deliberately not claimed here: travellers are sent to the
operators to check stations. Regions without an airport name the nearest ones instead.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Airport:
    iata: str
    name: str
    city: str
    location_id: str  # canonical T-Port location id of the city it serves


@dataclass(frozen=True, slots=True)
class Region:
    id: str
    name_en: str
    name_uz: str
    name_ru: str
    catalog_region: str  # Location.region value for places in this region
    search_location_id: str  # canonical location used when searching journeys "to this region"
    airports: tuple[Airport, ...]  # airports inside the region
    nearest_airports: tuple[str, ...] = ()  # IATA codes outside the region, when it has none
    access_note: str = ""


_A = {
    a.iata: a
    for a in (
        Airport("TAS", "Tashkent International Airport", "Tashkent", "tashkent"),
        Airport("SKD", "Samarkand International Airport", "Samarkand", "samarkand"),
        Airport("BHK", "Bukhara International Airport", "Bukhara", "bukhara"),
        Airport("UGC", "Urgench International Airport", "Urgench", "urgench"),
        Airport("FEG", "Fergana International Airport", "Fergana", "fergana"),
        Airport("AZN", "Andijan Airport", "Andijan", "andijan"),
        Airport("NMA", "Namangan Airport", "Namangan", "namangan"),
        Airport("KSQ", "Karshi Airport", "Karshi", "karshi"),
        Airport("TMJ", "Termez Airport", "Termez", "termez"),
        Airport("NVI", "Navoi International Airport", "Navoi", "navoi"),
        Airport("NCU", "Nukus Airport", "Nukus", "nukus"),
    )
}

AIRPORTS: dict[str, Airport] = _A

REGIONS: tuple[Region, ...] = (
    Region(
        "tashkent-city",
        "Tashkent City",
        "Toshkent shahri",
        "Город Ташкент",
        "Tashkent City",
        "tashkent",
        (_A["TAS"],),
    ),
    Region(
        "tashkent-region",
        "Tashkent Region",
        "Toshkent viloyati",
        "Ташкентская область",
        "Tashkent Region",
        "tashkent",
        (),
        ("TAS",),
        "Mountain areas such as Bostanliq are reached by road from Tashkent.",
    ),
    Region(
        "samarkand",
        "Samarkand Region",
        "Samarqand viloyati",
        "Самаркандская область",
        "Samarkand Region",
        "samarkand",
        (_A["SKD"],),
    ),
    Region(
        "bukhara",
        "Bukhara Region",
        "Buxoro viloyati",
        "Бухарская область",
        "Bukhara Region",
        "bukhara",
        (_A["BHK"],),
    ),
    Region(
        "khorezm",
        "Khorezm Region",
        "Xorazm viloyati",
        "Хорезмская область",
        "Khorezm Region",
        "urgench",
        (_A["UGC"],),
        (),
        "Khiva is about 35 km from Urgench airport; continue by road.",
    ),
    Region(
        "fergana",
        "Fergana Region",
        "Fargʻona viloyati",
        "Ферганская область",
        "Fergana Region",
        "fergana",
        (_A["FEG"],),
    ),
    Region(
        "andijan",
        "Andijan Region",
        "Andijon viloyati",
        "Андижанская область",
        "Andijan Region",
        "andijan",
        (_A["AZN"],),
    ),
    Region(
        "namangan",
        "Namangan Region",
        "Namangan viloyati",
        "Наманганская область",
        "Namangan Region",
        "namangan",
        (_A["NMA"],),
    ),
    Region(
        "kashkadarya",
        "Kashkadarya Region",
        "Qashqadaryo viloyati",
        "Кашкадарьинская область",
        "Kashkadarya Region",
        "karshi",
        (_A["KSQ"],),
        (),
        "Shahrisabz is reached by road from Karshi or Samarkand.",
    ),
    Region(
        "surkhandarya",
        "Surkhandarya Region",
        "Surxondaryo viloyati",
        "Сурхандарьинская область",
        "Surkhandarya Region",
        "termez",
        (_A["TMJ"],),
    ),
    Region(
        "jizzakh",
        "Jizzakh Region",
        "Jizzax viloyati",
        "Джизакская область",
        "Jizzakh Region",
        "jizzakh",
        (),
        ("SKD", "TAS"),
        "The region has no airport; fly to Samarkand or Tashkent and continue by road or rail.",
    ),
    Region(
        "syrdarya",
        "Syrdarya Region",
        "Sirdaryo viloyati",
        "Сырдарьинская область",
        "Syrdarya Region",
        "city-guliston",
        (),
        ("TAS",),
        "The region has no airport; Tashkent is the nearest.",
    ),
    Region(
        "navoi",
        "Navoiy Region",
        "Navoiy viloyati",
        "Навоийская область",
        "Navoiy Region",
        "navoi",
        (_A["NVI"],),
    ),
    Region(
        "karakalpakstan",
        "Republic of Karakalpakstan",
        "Qoraqalpogʻiston Respublikasi",
        "Республика Каракалпакстан",
        "Republic of Karakalpakstan",
        "nukus",
        (_A["NCU"],),
        ("UGC",),
        "Moynaq and the Aral Sea shore are long road trips from Nukus.",
    ),
)

_BY_ID = {r.id: r for r in REGIONS}


def get_region(region_id: str) -> Region | None:
    return _BY_ID.get(region_id)
