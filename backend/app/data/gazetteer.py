"""International places T-AI can recognise (milestone AI-04).

T-Port has no transport data outside Uzbekistan, so these places are **not searchable**: they let
T-AI understand "Istanbulga", "в Алматы" or "to Bishkek", name the place and its country, and say
honestly that it cannot compare journeys there yet, instead of calling the place unknown.

Each entry holds only a city's common names (English, Uzbek Latin, Russian, plus frequent
spellings) and its country: widely known facts, entered by hand and marked ``verification:
unverified`` until checked against a licensed gazetteer (e.g. GeoNames, CC BY 4.0). Coordinates,
airports, distances, visa or entry rules are deliberately **not** stored here.

Structure: country -> city. Expand by adding entries; ids are ``intl-<city>``.
"""

from __future__ import annotations

from dataclasses import dataclass

VERIFICATION = "unverified: names entered by hand; check against a licensed gazetteer before relying on them"


@dataclass(frozen=True, slots=True)
class Country:
    code: str  # ISO 3166-1 alpha-2
    names: dict[str, str]  # en / uz / ru


@dataclass(frozen=True, slots=True)
class AbroadPlace:
    id: str
    country: str  # ISO code
    names: dict[str, str]  # en / uz / ru
    aliases: tuple[str, ...] = ()

    def name(self, lang: str) -> str:
        return self.names.get(lang) or self.names["en"]


COUNTRIES: dict[str, Country] = {
    c.code: c
    for c in (
        Country("KZ", {"en": "Kazakhstan", "uz": "Qozogʻiston", "ru": "Казахстан"}),
        Country("KG", {"en": "Kyrgyzstan", "uz": "Qirgʻiziston", "ru": "Киргизия"}),
        Country("TJ", {"en": "Tajikistan", "uz": "Tojikiston", "ru": "Таджикистан"}),
        Country("TM", {"en": "Turkmenistan", "uz": "Turkmaniston", "ru": "Туркменистан"}),
        Country("TR", {"en": "Türkiye", "uz": "Turkiya", "ru": "Турция"}),
        Country("RU", {"en": "Russia", "uz": "Rossiya", "ru": "Россия"}),
        Country("AE", {"en": "United Arab Emirates", "uz": "Birlashgan Arab Amirliklari", "ru": "ОАЭ"}),
    )
}

PLACES: tuple[AbroadPlace, ...] = (
    # Kazakhstan
    AbroadPlace("intl-almaty", "KZ", {"en": "Almaty", "uz": "Olmaota", "ru": "Алматы"}, ("Alma-Ata", "Алма-Ата", "Olma-ota")),
    AbroadPlace("intl-astana", "KZ", {"en": "Astana", "uz": "Ostona", "ru": "Астана"}),
    AbroadPlace("intl-shymkent", "KZ", {"en": "Shymkent", "uz": "Chimkent", "ru": "Шымкент"}, ("Чимкент",)),
    AbroadPlace("intl-turkistan", "KZ", {"en": "Turkistan", "uz": "Turkiston", "ru": "Туркестан"}),
    # Kyrgyzstan
    AbroadPlace("intl-bishkek", "KG", {"en": "Bishkek", "uz": "Bishkek", "ru": "Бишкек"}),
    AbroadPlace("intl-osh", "KG", {"en": "Osh", "uz": "Oʻsh", "ru": "Ош"}),
    # Tajikistan
    AbroadPlace("intl-dushanbe", "TJ", {"en": "Dushanbe", "uz": "Dushanbe", "ru": "Душанбе"}),
    AbroadPlace("intl-khujand", "TJ", {"en": "Khujand", "uz": "Xoʻjand", "ru": "Худжанд"}),
    # Turkmenistan
    AbroadPlace("intl-ashgabat", "TM", {"en": "Ashgabat", "uz": "Ashxobod", "ru": "Ашхабад"}),
    AbroadPlace("intl-turkmenabat", "TM", {"en": "Turkmenabat", "uz": "Turkmanobod", "ru": "Туркменабад"}),
    # Türkiye
    AbroadPlace("intl-istanbul", "TR", {"en": "Istanbul", "uz": "Istanbul", "ru": "Стамбул"}, ("İstanbul",)),
    AbroadPlace("intl-ankara", "TR", {"en": "Ankara", "uz": "Anqara", "ru": "Анкара"}),
    AbroadPlace("intl-antalya", "TR", {"en": "Antalya", "uz": "Antaliya", "ru": "Анталья"}),
    # Other frequent destinations
    AbroadPlace("intl-moscow", "RU", {"en": "Moscow", "uz": "Moskva", "ru": "Москва"}),
    AbroadPlace("intl-saint-petersburg", "RU", {"en": "Saint Petersburg", "uz": "Sankt-Peterburg", "ru": "Санкт-Петербург"}, ("St Petersburg", "Peterburg", "Петербург")),
    AbroadPlace("intl-dubai", "AE", {"en": "Dubai", "uz": "Dubay", "ru": "Дубай"}),
)  # fmt: skip

_BY_ID = {p.id: p for p in PLACES}


def get_abroad(place_id: str | None) -> AbroadPlace | None:
    return _BY_ID.get(place_id or "")


def spellings(place: AbroadPlace) -> tuple[str, ...]:
    """Every spelling a traveller might type (the matcher folds case and apostrophes)."""
    return (*place.names.values(), *place.aliases)
