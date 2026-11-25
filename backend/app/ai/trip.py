"""Trip details T-AI extracts besides the route (milestone AI-03).

Travellers (adults, children, children's ages, "with my family"), trip length (days / nights),
a date range ("May 15 to May 20", "15–20 мая", "15-maydan 20-maygacha"), a trip budget in the
currency the user stated (never converted), what the budget excludes (flights), interests and
accommodation wishes, and whether the user asked for a plan / itinerary.

Deterministic, multilingual (Uzbek Latin after transliteration, Russian, English). Values are
only ever taken from the text; nothing is filled in. Checks such as "May 15–20 is 6 calendar
days and 5 nights" are reported as notes or conflicts for T-AI to state or ask about.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from datetime import date
from decimal import Decimal

_NUM_WORDS = {
    # English
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "a": 1, "an": 1,
    # Uzbek
    "bir": 1, "ikki": 2, "uch": 3, "to'rt": 4, "tort": 4, "besh": 5, "olti": 6, "yetti": 7,
    "sakkiz": 8, "to'qqiz": 9, "toqqiz": 9, "o'n": 10, "on": 10,
    # Russian
    "один": 1, "одна": 1, "одного": 1, "одним": 1, "два": 2, "две": 2, "двух": 2, "двое": 2,
    "три": 3, "трое": 3, "трех": 3, "трёх": 3, "четыре": 4, "четверо": 4, "пять": 5, "шесть": 6,
    "семь": 7, "восемь": 8, "девять": 9, "десять": 10,
}  # fmt: skip
_NUM = r"(\d{1,2}|" + "|".join(sorted((re.escape(w) for w in _NUM_WORDS), key=len, reverse=True)) + r")"

_ADULT = r"(?:adults?|grown[- ]?ups?|katta(?:lar)?|kattalar|взрослы[хйе]|взрослого)"
_CHILD = r"(?:children|child|kids?|bola(?:lar)?|farzand(?:im|lar)?|детей|дети|ребен(?:ок|ка)|ребён(?:ок|ка))"
_DAYS = r"(?:days?|kun(?:ga|lik|lar)?|дн(?:я|ей)|день|суток)"
_NIGHTS = r"(?:nights?|kecha(?:ga|lik)?|ноч(?:и|ей|ь))"

_MONTHS = {
    1: ("jan", "yanvar", "январ"), 2: ("feb", "fevral", "феврал"), 3: ("mar", "mart", "март"),
    4: ("apr", "aprel", "апрел"), 5: ("may", "may", "ма"), 6: ("jun", "iyun", "июн"),
    7: ("jul", "iyul", "июл"), 8: ("aug", "avgust", "август"), 9: ("sep", "sentabr", "сентябр"),
    10: ("oct", "oktabr", "октябр"), 11: ("nov", "noyabr", "ноябр"), 12: ("dec", "dekabr", "декабр"),
}  # fmt: skip
_MONTH_RE = (
    r"((?:"
    + "|".join(sorted({s for v in _MONTHS.values() for s in v}, key=len, reverse=True))
    + r")[a-zа-я'ʻ]*)"
)

_INTERESTS = {
    "history": r"histor|heritage|tarix|истори|достопримечат|ancient|qadimiy",
    "kids": r"child(?:ren)?'?s? (?:attraction|activit|park)|kids'? (?:attraction|activit|park|club)|for (?:the )?kids|bolalar uchun|детск|для детей|aquapark|zoo|hayvonot",
    "food": r"\bfood|cuisine|restaurant|taom|oshxona|ovqat|кухн|\bеда|ресторан|plov|\bosh\b",
    "nature": r"nature|mountain|lake|tabiat|tog'|tog\b|ko'l|природ|горы|озер",
    "museums": r"museum|muzey|музе",
    "shopping": r"shopping|bazaar|market|bozor|рынок|базар|шопинг",
}
_STAY = {
    "hotel": r"hotel|mehmon[xh]ona|гостиниц|отел|hostel|guest ?house",
    "central": r"central|city cent|markaz|центр",
    "near_metro": r"metro|метро",
    "family_room": r"family room|oilaviy xona|семейн(?:ый|ого) номер",
}
_PLAN = (
    r"itinerar|day[- ]by[- ]day|plan (?:a |an |my |our |the )?(?:[\w-]+ ){0,2}(?:trip|journey|holiday|vacation|visit)|"
    r"create (?:a |an )?(?:plan|itinerary)|marshrut tuz|reja tuz|sayohat rejas|"
    r"маршрут|план поездки|спланир|составь план"
)
_FAMILY = (
    r"\boila(?:m|miz|vi)?\b.{0,10}(?:bilan|blan)|oilaviy|(?:with|for) (?:my|our|the) (?:family|kids|children)|"
    r"family (?:trip|holiday|vacation)|с семь[её]й|семьёй|семьей|для семьи"
)
_FLIGHTS_EXCLUDED = (
    r"(?:excluding|without|not including|except|excl\.?) (?:the )?(?:flights?|air ?fares?|plane tickets?)|"
    r"aviachiptalar(?:siz|dan tashqari)|samolyot(?:siz| chiptasidan tashqari)|"
    r"без (?:учета )?(?:перел[её]т|авиабилет)"
)


@dataclass(frozen=True, slots=True)
class TripDetails:
    adults: int | None = None
    people: int | None = None  # "2 kishi" / "3 people": travellers without the adult/child split
    children: int | None = None
    child_ages: tuple[int, ...] = ()
    family: bool = False
    days: int | None = None
    nights: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    year_assumed: bool = False
    budget_amount: Decimal | None = None
    budget_currency: str | None = None
    budget_excludes: tuple[str, ...] = ()
    interests: tuple[str, ...] = ()
    stay: tuple[str, ...] = ()
    plan_requested: bool = False
    rates: tuple[Rate, ...] = ()  # stated prices: hotel per night, food per day ...

    @property
    def travellers(self) -> int | None:
        if self.adults is None and self.children is None:
            return self.people
        return (self.adults or 0) + (self.children or 0)

    @property
    def is_trip(self) -> bool:
        """More than a single transport search: plan, stay, length, interests or travellers."""
        return bool(
            self.plan_requested or self.days or self.nights or self.end_date or self.interests
            or self.stay or self.family or self.children or (self.adults or 0) > 1 or (self.people or 0) > 1
        )  # fmt: skip

    @property
    def has_plan_details(self) -> bool:
        """Concrete trip facts (not just an interest word such as "museum")."""
        return bool(
            self.plan_requested or self.days or self.nights or self.end_date or self.family or self.children
            or (self.adults or 0) > 1 or (self.people or 0) > 1
        )  # fmt: skip

    def merged_with(self, newer: TripDetails) -> TripDetails:
        """Keep everything known; take whatever the newer message stated."""
        changes = {}
        for f in self.__dataclass_fields__:
            value = getattr(newer, f)
            if value not in (None, (), False):
                changes[f] = value
        # A new budget replaces the old one as a whole (amount, currency and exclusions).
        if "budget_amount" in changes and "budget_excludes" not in changes:
            changes["budget_excludes"] = ()
        # A new hotel price replaces the old hotel price; other stated prices are kept.
        if "rates" in changes:
            kinds = {r.kind for r in newer.rates}
            changes["rates"] = tuple(r for r in self.rates if r.kind not in kinds) + newer.rates
        return replace(self, **changes)


def _num(word: str) -> int | None:
    w = word.lower().replace("ʻ", "'")
    return int(w) if w.isdigit() else _NUM_WORDS.get(w)


def _month(token: str) -> int | None:
    t = token.lower()
    for m, prefixes in _MONTHS.items():
        if any(t.startswith(p) for p in prefixes):
            if m == 5 and t.startswith("ма") and not t.startswith(("мая", "май", "мае")):
                continue  # "март", "марта" are March; only май/мая/мае are May
            return m
    return None


def _on_or_after(month: int, day: int, today: date) -> tuple[date | None, bool]:
    """The next date with this month/day (this year or next). Returns (date, year_assumed)."""
    for year in (today.year, today.year + 1):
        try:
            d = date(year, month, day)
        except ValueError:
            return None, False
        if d >= today:
            return d, True
    return None, False


def _date_range(t: str, today: date) -> tuple[date | None, date | None, bool]:
    patterns = [
        # May 15 to May 20 / May 15 - May 20 / from May 15 until 20
        rf"{_MONTH_RE}\s+(\d{{1,2}})(?:st|nd|rd|th)?\s*(?:to|until|till|-|–|—)\s*(?:{_MONTH_RE}\s+)?(\d{{1,2}})",
        # 15 May to 20 May / 15-20 May / с 15 по 20 мая / 15-maydan 20-maygacha
        rf"(\d{{1,2}})(?:-|\s)?(?:{_MONTH_RE})?(?:dan)?\s*(?:to|until|till|по|до|-|–|—)\s*(\d{{1,2}})(?:-|\s)?{_MONTH_RE}",
    ]
    # Uzbek: 15-maydan 20-maygacha
    uz = re.search(rf"(\d{{1,2}})-?\s*{_MONTH_RE}\s+(\d{{1,2}})-?\s*{_MONTH_RE}", t)
    if uz and uz.group(2).endswith("dan") and uz.group(4).endswith(("gacha", "ga")):
        return _finish(_month(uz.group(2)), int(uz.group(1)), _month(uz.group(4)), int(uz.group(3)), today)
    m = re.search(patterns[0], t)
    if m:
        m1, d1, m2, d2 = (
            _month(m.group(1)),
            int(m.group(2)),
            _month(m.group(3) or m.group(1)),
            int(m.group(4)),
        )
    else:
        m = re.search(patterns[1], t)
        if not m:
            return None, None, False
        d1, d2, m2 = int(m.group(1)), int(m.group(3)), _month(m.group(4))
        m1 = _month(m.group(2)) if m.group(2) else m2
    return _finish(m1, d1, m2, d2, today)


def _finish(
    m1: int | None, d1: int, m2: int | None, d2: int, today: date
) -> tuple[date | None, date | None, bool]:
    if not (m1 and m2):
        return None, None, False
    start, assumed = _on_or_after(m1, d1, today)
    if start is None:
        return None, None, False
    try:
        end = date(start.year + (1 if m2 < m1 else 0), m2, d2)
    except ValueError:
        return start, None, assumed
    return start, end, assumed


_MONEY = re.compile(
    r"(\$|usd|us dollars?|dollar(?:s|ga|lik)?|доллар\w*|€|eur(?:o|os)?|евро|so'm|сум|uzs|rub\b|руб\w*)\s*"
    r"(\d[\d\s,.]*\d|\d)\s*(k|ming|тыс\w*|million|mln|млн)?|"
    r"(\d[\d\s,.]*\d|\d)\s*(k|ming|тыс\w*|million|mln|млн)?\s*"
    r"(\$|usd|dollar(?:s|ga|lik)?|доллар\w*|€|eur(?:o|os)?|евро|so'm|som\b|sum\b|сум|uzs|rub(?:les?)?\b|руб\w*)"
)
# A stated rate: "hotel $50 a night", "ovqatga kuniga 200 ming so'm", "еда 30$ в день на человека".
_PER_NIGHT = r"(?:a|per|each|/)\s*night|nightly|kechasiga|bir kechaga|(?:за|в)\s*ноч[ьи]|/\s*ночь"
_PER_DAY = r"(?:a|per|each|/)\s*day|daily|kuniga|bir kunga|(?:в|за)\s*(?:день|сутки)|sutkasiga|/\s*день"
_PER_PERSON = (
    r"per (?:person|head)|each|a head|kishi boshiga|har bir kishi|на (?:человека|персону)|с человека"
)
_LODGING = r"hotel|stay|room|accommodation|hostel|guest ?house|mehmon[xh]ona|xona|turar joy|гостиниц|отел|номер|жиль[её]|проживан"
_MEALS = r"food|meals?|eat|dining|ovqat|taom|еда|питани|ед[уы]\b"
_CLAUSE_END = r"[;!?]|[,.](?!\d)|\band\b|\bva\b"


@dataclass(frozen=True, slots=True)
class Rate:
    """A price the user stated for part of the trip (never looked up, never converted)."""

    kind: str  # "lodging" (per night), "meals" (per day), "daily" (other spending per day)
    amount: Decimal
    currency: str
    per: str  # "night" or "day"
    per_person: bool


def _money(t: str) -> list[tuple[Decimal, str, int, int]]:
    found = []
    for m in _MONEY.finditer(t):
        if m.group(1):
            cur, amount, mult = m.group(1), m.group(2), m.group(3)
        else:
            amount, mult, cur = m.group(4), m.group(5), m.group(6)
        digits = re.sub(r"[\s,]", "", amount).rstrip(".")
        try:
            value = Decimal(digits)
        except ArithmeticError:
            continue
        if mult and mult[0] in "kmт" and not mult.startswith(("mil", "mln", "млн")):
            value *= 1000
        elif mult and mult.startswith(("mil", "mln", "млн")):
            value *= 1_000_000
        currency = (
            "USD" if cur.startswith(("$", "usd", "us ", "dollar", "доллар"))
            else "EUR" if cur.startswith(("€", "eur", "евро"))
            else "RUB" if cur.startswith(("rub", "руб"))
            else "UZS"
        )  # fmt: skip
        found.append((value, currency, m.start(), m.end()))
    return found


def _rate(t: str, start: int, end: int, value: Decimal, currency: str) -> Rate | None:
    """The money at t[start:end] as a per-night / per-day rate, judged within its own clause."""
    before = re.split(_CLAUSE_END, t[:start])[-1]
    after = re.split(_CLAUSE_END, t[end:])[0]
    clause = f"{before} {after}"
    night = re.search(_PER_NIGHT, clause)
    per_day = re.search(_PER_DAY, clause)
    if not (night or per_day):
        return None
    lodging = re.search(_LODGING, clause)
    if night or (lodging and re.search(r"сутки|sutkasiga", clause)):
        return Rate("lodging", value, currency, "night", bool(re.search(_PER_PERSON, clause)))
    kind = "meals" if re.search(_MEALS, clause) else "lodging" if lodging else "daily"
    per = "night" if kind == "lodging" else "day"
    return Rate(kind, value, currency, per, bool(re.search(_PER_PERSON, clause)))


def _blank_prices(t: str) -> str:
    """``t`` with each stated-rate clause ("hotel $50 a night") blanked out, same length."""
    out = t
    for value, currency, start, end in _money(t):
        if _rate(t, start, end, value, currency):
            lo = start - len(re.split(_CLAUSE_END, t[:start])[-1])
            hi = end + len(re.split(_CLAUSE_END, t[end:])[0])
            out = out[:lo] + " " * (hi - lo) + out[hi:]
    return out


def without_prices(text: str) -> str:
    """The message without its stated prices, for the transport parser: "hotel $50 a night" must
    not ask for night departures, and "food $20 a day" sets no fare limit."""
    t = text.lower().replace("ʻ", "'").replace("’", "'")
    if len(t) != len(text):
        return text
    blanked = _blank_prices(t)
    return "".join(c if b != " " or c == " " else " " for c, b in zip(text, blanked, strict=True))


def _length(t: str, unit: str) -> int | None:
    """Trip length in nights/days. "a night" / "a day" count only as "for a night", since
    "$50 a night" or "$20 a day" are prices, not the trip's length."""
    for m in re.finditer(rf"{_NUM}\s*(?:[- ]?){unit}", t):
        if m.group(1) in ("a", "an") and not re.search(r"\bfor\s+$", t[: m.start()]):
            continue
        return _num(m.group(1))
    return None


def extract_trip(text: str, today: date) -> TripDetails:
    t = text.lower().replace("ʻ", "'").replace("’", "'")
    out: dict = {}

    m = re.search(rf"{_NUM}\s*(?:[- ]?)?(?:kishi|people|persons|travell?ers|человек\w*|персон\w*)\b", t)
    if m:
        out["people"] = _num(m.group(1))
    m = re.search(rf"{_NUM}\s*(?:[- ]?)?{_ADULT}", t)
    if m:
        out["adults"] = _num(m.group(1))
    m = re.search(rf"{_NUM}\s*(?:[- ]?)?(?:\w+[- ]year[- ]old\s+|yoshli\s+|летн\w+\s+)?{_CHILD}", t)
    if m:
        out["children"] = _num(m.group(1))
    age_unit = r"(?:years?[- ]old|yosh(?:li|da)?|(?:-?ти|-?х)?\s*лет(?:н\w+)?|год(?:а|ик)?)"
    ages = []
    # "5 va 9 yosh", "5 and 9 years old", "5 и 9 лет": every number before the unit is an age.
    for group in re.finditer(rf"((?:{_NUM}\s*(?:,|va|and|и)\s*)+){_NUM}[- ]?{age_unit}", t):
        ages += [_num(a) for a in re.findall(rf"\b{_NUM}\b", group.group(1))]
    ages += [_num(a) for a in re.findall(rf"{_NUM}[- ]?{age_unit}", t)]
    ages = [a for a in ages if a is not None and a < 18]
    if ages:
        out["child_ages"] = tuple(ages)
        if out.get("children") is None:
            out["children"] = len(ages)
    if re.search(_FAMILY, t):
        out["family"] = True

    out["nights"] = _length(t, _NIGHTS)
    out["days"] = _length(t, _DAYS)

    start, end, assumed = _date_range(t, today)
    if start:
        out["start_date"], out["year_assumed"] = start, assumed
    if end:
        out["end_date"] = end

    rates = []
    for value, currency, start, end in _money(t):
        rate = _rate(t, start, end, value, currency)
        if rate:
            if not any(r.kind == rate.kind for r in rates):
                rates.append(rate)
        elif "budget_amount" not in out:
            out["budget_amount"], out["budget_currency"] = value, currency
    priced = _blank_prices(t)  # "food $20 a day" is a price, not an interest in food
    if rates:
        out["rates"] = tuple(rates)
    if re.search(_FLIGHTS_EXCLUDED, t):
        out["budget_excludes"] = ("flights",)

    out["interests"] = tuple(k for k, rx in _INTERESTS.items() if re.search(rx, priced))
    out["stay"] = tuple(k for k, rx in _STAY.items() if re.search(rx, t))
    out["plan_requested"] = bool(re.search(_PLAN, t))
    return TripDetails(**out)


@dataclass(frozen=True, slots=True)
class TripCheck:
    notes: list[str] = field(default_factory=list)  # facts to state ("6 calendar days, 5 nights")
    conflict: str | None = None  # something to ask about before planning


def check_trip(trip: TripDetails, today: date) -> TripCheck:
    notes: list[str] = []
    if trip.start_date and trip.end_date:
        if trip.end_date < trip.start_date:
            return TripCheck(conflict="end_before_start")
        span = (trip.end_date - trip.start_date).days
        notes.append(f"span:{span + 1}:{span}")  # calendar days, nights
        if trip.days and trip.days not in (span, span + 1):
            return TripCheck(notes, conflict=f"days_vs_dates:{trip.days}:{span + 1}:{span}")
        if trip.nights and trip.nights != span:
            return TripCheck(notes, conflict=f"nights_vs_dates:{trip.nights}:{span}")
    if trip.year_assumed and trip.start_date:
        notes.append(f"year:{trip.start_date.year}")
    if trip.children and trip.child_ages and len(trip.child_ages) != trip.children:
        notes.append("ages_partial")
    return TripCheck(notes)
