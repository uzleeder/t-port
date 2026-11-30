"""T-AI milestones AI-06/07: day-by-day plans from the regional guide, and known-cost budgets."""

from __future__ import annotations

import json
import shutil
import subprocess
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.ai.budget import Fare, build_budget, trip_days, trip_nights
from app.ai.itinerary import DATA, MAX_DAYS, build_itinerary, guide_regions, guide_stops
from app.ai.language import uz_out
from app.ai.trip import Rate, TripDetails, extract_trip, without_prices
from app.api.v1.plan_schemas import cheapest_real_fare
from app.data.regions import REGIONS
from app.domain.models import PriceType, TransportMode

from .conftest import TODAY, TOMORROW
from .test_t_ai_conversation import _turns

ROOT = Path(__file__).resolve().parents[2]


# --- the guide data ------------------------------------------------------------------------------


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node to read the frontend guide")
def test_region_guide_json_matches_the_website_guide(tmp_path):
    """The backend copy is generated from frontend/src/lib/region-guide.ts; it must not drift."""
    out = tmp_path / "guide.json"
    subprocess.run(
        ["node", "--no-warnings", str(ROOT / "scripts" / "export_region_guide.mjs"), str(out)],
        check=True,
        capture_output=True,
    )
    assert json.loads(out.read_text(encoding="utf-8")) == json.loads(DATA.read_text(encoding="utf-8")), (
        "Run: node scripts/export_region_guide.mjs"
    )


def test_every_region_has_a_guide_and_every_place_a_source():
    assert guide_regions() == {r.id for r in REGIONS}
    for rid in guide_regions():
        for s in guide_stops(rid):
            assert s.source.startswith("https://"), (rid, s.slug)
            assert s.name and s.category in {"heritage", "culture", "outdoors"}


# --- itinerary -----------------------------------------------------------------------------------


def _names(day):
    return [s.name for s in day.stops]


def test_samarkand_follows_the_guides_own_route():
    it = build_itinerary("samarkand", 3, start_date=TOMORROW)
    assert it.basis == "owner_route"
    d1, d2, d3 = it.days
    assert _names(d1) == ["Registan Square", "Bibi-Khanym Mosque", "Siyob Bazaar", "Shah-i-Zinda"]
    assert _names(d2) == [
        "Gur-e-Amir",
        "Afrasiyab Museum",
        "Ulugh Beg Observatory",
        "Eternal City at Silk Road Samarkand",
    ]
    # "Add Konigil or Urgut on day 3": alternatives, flagged as a trip out.
    assert (
        d3.options and d3.kind == "outing" and _names(d3) == ["Konigil paper-making village", "Urgut Bazaar"]
    )
    assert [d.date for d in it.days] == [TOMORROW.replace(day=12 + i) for i in range(3)]


@pytest.mark.parametrize("region", sorted(r.id for r in REGIONS))
@pytest.mark.parametrize("days", [1, 2, 4, 7, 20])
def test_plans_use_only_guide_places_once_and_exactly_the_days_asked(region, days):
    it = build_itinerary(region, days, interests=("history", "kids"))
    assert len(it.days) == min(days, MAX_DAYS)
    planned = [s.slug for d in it.days for s in d.stops]
    assert len(planned) == len(set(planned)), "a place appears twice"
    guide = {s.slug for s in guide_stops(region)}
    assert set(planned) | {s.slug for s in it.more} == guide  # nothing invented, nothing lost
    assert "no_hours" in it.notes


def test_outings_get_their_own_day_after_the_main_places():
    it = build_itinerary("karakalpakstan", 4)
    kinds = [d.kind for d in it.days]
    assert kinds == ["guide", "guide", "outing", "outing"]
    assert all(len(d.stops) == 1 and d.stops[0].outing for d in it.days[2:])
    assert "outing_transport" in it.notes


def test_days_beyond_the_guide_are_left_free_not_invented():
    it = build_itinerary("syrdarya", 5)
    assert [d.kind for d in it.days][-2:] == ["free", "free"] and not it.days[-1].stops
    assert "guide_exhausted" in it.notes


def test_interests_choose_places_but_unknown_ones_are_reported():
    it = build_itinerary("tashkent-city", 1, interests=("museums", "kids"))
    assert all("Museum" in n for n in _names(it.days[0])[:2])
    assert it.interests_unmatched == ("kids",)


def test_unknown_region_or_no_days_gives_no_plan():
    assert build_itinerary("atlantis", 3) is None
    assert build_itinerary("bukhara", 0) is None


# --- stated prices -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "kind", "amount", "currency", "per_person"),
    [
        ("hotel $50 a night", "lodging", "50", "USD", False),
        ("food $20 a day per person", "meals", "20", "USD", True),
        ("mehmonxona kechasiga 400 ming so'm", "lodging", "400000", "UZS", False),
        ("ovqatga kuniga 150 ming so'm", "meals", "150000", "UZS", False),
        ("гостиница 3000 руб в сутки", "lodging", "3000", "RUB", False),
        ("еда 30$ в день на человека", "meals", "30", "USD", True),
    ],
)
def test_stated_prices_are_read_in_three_languages(text, kind, amount, currency, per_person):
    (rate,) = extract_trip(text, TODAY).rates
    assert (rate.kind, rate.amount, rate.currency, rate.per_person) == (
        kind,
        Decimal(amount),
        currency,
        per_person,
    )


def test_a_price_is_not_the_budget_the_trip_length_or_an_interest():
    t = extract_trip("3 days, budget $500, hotel $50 a night, food $20 a day", TODAY)
    assert t.budget_amount == Decimal(500) and t.days == 3 and t.nights is None
    assert "food" not in t.interests and {r.kind for r in t.rates} == {"lodging", "meals"}
    assert extract_trip("for a night in Khiva", TODAY).nights == 1


def test_prices_never_reach_the_transport_parser():
    text = "Tashkent to Bukhara tomorrow, hotel $50 a night"
    cleaned = without_prices(text)
    assert "night" not in cleaned and cleaned.startswith("Tashkent to Bukhara tomorrow")
    assert len(cleaned) == len(text)


def test_a_new_hotel_price_replaces_only_the_hotel_price():
    old = extract_trip("hotel $50 a night, food $20 a day", TODAY)
    new = old.merged_with(extract_trip("hotel $60 a night", TODAY))
    assert {r.kind: r.amount for r in new.rates} == {"lodging": Decimal(60), "meals": Decimal(20)}


# --- budget --------------------------------------------------------------------------------------


def _fare(price="120000", currency="UZS", **kw):
    return Fare(
        Decimal(price),
        kw.get("price_max"),
        currency,
        kw.get("estimate", False),
        kw.get("flight", False),
        "indicative",
    )


def test_known_costs_add_up_exactly_and_the_rest_is_unknown():
    t = TripDetails(
        adults=2,
        days=3,
        budget_amount=Decimal("400"),
        budget_currency="USD",
        rates=(
            Rate("lodging", Decimal("50.10"), "USD", "night", False),
            Rate("meals", Decimal("0.10"), "USD", "day", True),
        ),
    )
    b = build_budget(t, None)
    lines = {line.category: line for line in b.lines}
    assert lines["lodging"].amount == Decimal("100.20")  # 2 nights
    assert lines["meals"].amount == Decimal("0.60")  # 3 days x 2 people, exact decimals
    assert b.totals == {"USD": Decimal("100.80")} and b.remaining == Decimal("299.20")
    assert set(b.unknown) == {"transport_out", "transport_back", "sights", "local_transport"}


def test_fares_count_per_adult_children_stay_unknown_and_currencies_are_not_mixed():
    t = TripDetails(adults=2, children=1, budget_amount=Decimal(500), budget_currency="USD")
    b = build_budget(t, _fare())
    lines = {line.category: line for line in b.lines}
    assert lines["transport_out"].amount == Decimal(240000) and lines["transport_out"].count == 2
    assert lines["children_tickets"].status == "unknown"
    assert b.remaining is None and "mixed_currency" in b.notes  # UZS fare, USD budget: no conversion


def test_ranges_are_shown_not_added_and_excluded_flights_are_excluded():
    taxi = build_budget(TripDetails(people=2), _fare("300000", price_max=Decimal(450000), estimate=True))
    assert taxi.lines[0].status == "range" and taxi.totals == {}
    flight = build_budget(TripDetails(people=2, budget_excludes=("flights",)), _fare(flight=True))
    assert flight.lines[0].status == "excluded" and flight.totals == {}


def test_unknown_travellers_counts_one_ticket_and_says_so():
    b = build_budget(TripDetails(), _fare())
    assert b.lines[0].count == 1 and "per_traveller" in b.notes


def test_nights_and_days_come_from_what_was_stated():
    assert (trip_nights(TripDetails(days=3)), trip_days(TripDetails(nights=4))) == (2, 5)
    span = TripDetails(start_date=TOMORROW, end_date=TOMORROW.replace(day=15))
    assert (trip_nights(span), trip_days(span)) == (3, 4)


def _journey(price, *, demo=False, currency="UZS", price_type=PriceType.INDICATIVE):
    return SimpleNamespace(
        price=Decimal(price),
        price_max=None,
        currency=currency,
        is_demo=demo,
        price_type=PriceType.DEMO if demo else price_type,
        is_price_estimate=False,
        modes=(TransportMode.TRAIN,),
    )


def test_demo_fares_are_never_used():
    only_demo = SimpleNamespace(journeys=[_journey("1000", demo=True)])
    assert cheapest_real_fare(only_demo) is None
    mixed = SimpleNamespace(journeys=[_journey("1000", demo=True), _journey("90000"), _journey("80000")])
    assert cheapest_real_fare(mixed).price == Decimal(80000)


# --- through the API -----------------------------------------------------------------------------


def test_plan_and_costs_in_the_answer(client):
    (body,) = _turns(
        client,
        "Plan 3 days in Bukhara from Tashkent tomorrow, 2 adults, budget $400, hotel $50 a night, "
        "food $20 a day per person",
    )
    it = body["itinerary"]
    assert it["region_id"] == "bukhara" and len(it["days"]) == 3
    assert [d["date"] for d in it["days"]] == ["2026-11-12", "2026-11-13", "2026-11-14"]
    assert all(s["source"].startswith("https://") for d in it["days"] for s in d["stops"])
    assert body["trip"]["itinerary_available"] is True
    assert body["explanation"].startswith("Here is a 3-day plan made from T-Port's guide to Bukhara")
    assert body["intent"]["time_preference"] == "any"  # "a night" is the hotel price, not a departure time
    budget = body["budget"]
    assert budget["remaining"]["amount"] == "180" and budget["remaining"]["currency"] == "USD"
    lines = {line["category"]: line for line in budget["lines"]}
    assert lines["transport_out"]["status"] == "unknown"  # the test providers only have demo fares
    assert lines["lodging"]["detail"] == "50 USD × 2 night(s)"


def test_plan_in_russian_and_uzbek(client):
    (ru,) = _turns(client, "План поездки в Хиву на 2 дня")
    assert (
        ru["itinerary"]["region"] == "Хорезмская область"
        and ru["itinerary"]["days"][0]["label"] == "Из путеводителя"
    )
    assert "Описания мест пока на английском языке." in ru["itinerary"]["notes"]
    assert ru["budget"] is None  # no budget or price given: nothing to add up
    (uz,) = _turns(
        client, "Samarqandga 4 kunlik sayohat, ertaga Toshkentdan, mehmonxona kechasiga 500 ming so'm"
    )
    assert (
        uz["itinerary"]["basis"] == "owner_route"
        and uz["itinerary"]["days"][2]["label"] == "Bittasini tanlang"
    )
    lodging = next(line for line in uz["budget"]["lines"] if line["category"] == "lodging")
    assert lodging["amount"] == "1500000" and lodging["detail"] == uz_out("500 000 UZS × 3 kecha")


def test_the_plan_follows_the_conversation(client):
    first, second = _turns(client, "3 days in Bukhara", "make it 5 days")
    assert len(first["itinerary"]["days"]) == 3 and len(second["itinerary"]["days"]) == 5


def test_no_plan_without_a_length_or_for_places_abroad(client):
    (body,) = _turns(client, "Tashkent to Samarkand tomorrow with my family")
    assert body["itinerary"] is None and body["trip"]["itinerary_available"] is False
    (abroad,) = _turns(client, "Plan 4 days in Istanbul")
    assert abroad["itinerary"] is None and abroad["budget"] is None
