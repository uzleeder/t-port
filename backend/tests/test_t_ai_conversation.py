"""T-AI milestone AI-03: trip details, missing-date questions, conversation memory, localised replies."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from app.ai.conversation import ConversationState, sanitize
from app.ai.language import uz_out
from app.ai.trip import check_trip, extract_trip

from .conftest import TODAY

INTERPRET = "/api/v1/ai/interpret"


def _turns(client, *messages, context=None):
    """Send messages in order, carrying T-AI's state like the chat page does."""
    bodies = []
    for text in messages:
        r = client.post(INTERPRET, json={"text": text, "context": context})
        assert r.status_code == 200, r.text
        body = r.json()
        context = body["state"]
        bodies.append(body)
    return bodies


# --- trip extraction -----------------------------------------------------------------------------


def test_spec_family_request_is_extracted():
    t = extract_trip(
        "I want to travel from Tashkent to Istanbul from May 15 to May 20 with two adults and a "
        "six-year-old child. Our budget excluding flights is $1,500. We like historical places, "
        "children's attractions, and local food. We want a central hotel near the metro.",
        TODAY,
    )
    assert (t.adults, t.children, t.child_ages) == (2, 1, (6,))
    assert t.start_date == date(2027, 5, 15) and t.end_date == date(2027, 5, 20) and t.year_assumed
    assert (t.budget_amount, t.budget_currency, t.budget_excludes) == (Decimal("1500"), "USD", ("flights",))
    assert set(t.interests) == {"history", "kids", "food"}
    assert set(t.stay) == {"hotel", "central", "near_metro"}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "Toshkntdan samrqandga oilam blan boraman 2 katta 1 bola",
            {"adults": 2, "children": 1, "family": True},
        ),
        (
            "Toshkentdan Buxoroga 3 kunga oilam bilan marshrut tuz",
            {"days": 3, "family": True, "plan_requested": True},
        ),
        ("15-maydan 20-maygacha Buxoroga 2 kishi", {"people": 2, "start_date": date(2027, 5, 15)}),
        ("с 15 по 20 мая, 2 взрослых и 1 ребенок 6 лет", {"adults": 2, "children": 1, "child_ages": (6,)}),
        ("Plan a five-day trip for my family", {"days": 5, "family": True, "plan_requested": True}),
        ("budjetni 500 dollarga tushir", {"budget_amount": Decimal("500"), "budget_currency": "USD"}),
        ("3 nights in Khiva", {"nights": 3}),
    ],
)
def test_trip_details_in_three_languages(text, expected):
    t = extract_trip(text, TODAY)
    assert {k: getattr(t, k) for k in expected} == expected


def test_nothing_is_filled_in_when_not_stated():
    t = extract_trip("Toshkentdan Samarqandga ertaga", TODAY)
    assert t.travellers is None and t.days is None and t.budget_amount is None and not t.is_trip


def test_dates_are_checked_against_days_and_nights():
    ok = check_trip(extract_trip("May 15 to May 20", TODAY), TODAY)
    assert "span:6:5" in ok.notes and ok.conflict is None  # 6 calendar days, 5 nights
    assert (
        check_trip(extract_trip("May 15 to May 20, 5 days", TODAY), TODAY).conflict is None
    )  # nights or days: fine
    assert (
        check_trip(extract_trip("May 15 to May 20, 4 days", TODAY), TODAY).conflict == "days_vs_dates:4:6:5"
    )


# --- missing date: asked, never assumed ----------------------------------------------------------


def test_scenario_1_family_request_asks_when_in_uzbek(client):
    (first, second) = _turns(client, "Toshkntdan samrqandga oilam blan boraman", "ertaga")
    assert first["needs_clarification"] and first["results"] is None
    assert first["clarification"].startswith("Samarqand")  # asked in Uzbek
    assert [r["text"] for r in first["quick_replies"]] == ["bugun", "ertaga"]
    assert first["trip"]["travellers"]["family"] is True and first["trip"]["origin"] == uz_out("Toshkent")
    # Answering only "ertaga" completes the request from memory.
    assert second["intent"]["origin_id"] == "tashkent" and second["intent"]["destination_id"] == "samarkand"
    assert second["results"] is not None and second["explanation"]


def test_plain_route_without_date_asks_with_quick_replies(client):
    (body,) = _turns(client, "cheapest way from Tashkent to Bukhara")
    assert body["clarification"] == "Which day do you want to travel from Tashkent to Bukhara?"
    assert {r["label"] for r in body["quick_replies"]} == {"Today", "Tomorrow"}
    assert body["state"]["pending"] == "date"


# --- conversation memory ---------------------------------------------------------------------


def test_spec_conversation_keeps_and_updates_only_what_changes(client):
    bodies = _turns(
        client,
        "I want to visit Samarkand.",
        "For three days.",
        "We are two adults and one child.",
        "Reduce the budget to $300.",
        "From Tashkent, tomorrow",
    )
    trip = bodies[-1]["trip"]
    assert trip["destination"] == "Samarkand" and trip["origin"] == "Tashkent"
    assert trip["days"] == 3
    assert (trip["travellers"]["adults"], trip["travellers"]["children"]) == (2, 1)
    assert trip["budget"]["amount"] == "300" and trip["budget"]["currency"] == "USD"
    assert (
        bodies[-1]["results"] is not None
    )  # transport search ran, with the $ budget NOT used as a fare limit
    assert bodies[-1]["intent"]["max_price"] is None
    # Never asks again for what is known: after "For three days" it asks only for the origin.
    assert bodies[1]["clarification"] == "Where will you be starting from?"


def test_scenario_6_budget_change_keeps_the_rest(client):
    first, second = _turns(
        client,
        "Toshkentdan Samarqandga 15-maydan 20-maygacha 2 kishi, byudjet 1000 dollar",
        "Oldingi rejamni saqla, lekin budjetni 500 dollarga tushir.",
    )
    before, after = first["trip"], second["trip"]
    assert before["budget"]["amount"] == "1000" and after["budget"]["amount"] == "500"
    for key in ("origin", "destination", "start_date", "end_date", "travellers"):
        assert after[key] == before[key], key


def test_reset_starts_a_new_trip(client):
    _, reset, after = _turns(client, "Toshkentdan Buxoroga ertaga", "yangi sayohat", "Xivaga")
    assert reset["state"]["origin_id"] is None and reset["state"]["destination_id"] is None
    assert after["intent"]["destination_id"] == "khiva" and after["intent"]["origin_id"] is None
    assert after["clarification"] == uz_out("Qayerdan yoʻlga chiqasiz?")


def test_answering_where_from_with_a_bare_place_fills_the_origin(client):
    first, second = _turns(client, "Xivaga ertaga", "Toshkent")
    assert first["state"]["pending"] == "origin"
    assert second["intent"]["origin_id"] == "tashkent" and second["intent"]["destination_id"] == "khiva"


def test_a_place_question_does_not_lose_the_trip(client):
    first, second = _turns(client, "Toshkentdan Buxoroga 3 kunga", "Savitsky museum")
    assert second["places"]  # answered from the knowledge base
    assert second["state"]["destination_id"] == "bukhara" and second["state"]["trip"]["days"] == 3


def test_tampered_context_is_revalidated(client):
    forged = {
        "origin_id": "paris",
        "destination_id": "district-made-up",
        "travel_date": "2001-01-01",
        "trip": {"adults": 2},
    }
    (body,) = _turns(client, "ertaga", context=forged)
    assert body["state"]["origin_id"] is None and body["state"]["destination_id"] is None
    bad = client.post(INTERPRET, json={"text": "hi", "context": {"trip": {"adults": 10_000}}})
    assert bad.status_code == 422


def test_sanitize_drops_past_dates_and_unknown_places(catalog):
    s = sanitize(
        ConversationState(origin_id="tashkent", destination_id="nowhere", travel_date=date(2020, 1, 1)),
        catalog,
        TODAY,
    )
    assert (s.origin_id, s.destination_id, s.travel_date) == ("tashkent", None, None)


# --- honest limits and languages -------------------------------------------------------------


def test_scenario_2_international_destination_is_named_not_guessed(client):
    (body,) = _turns(
        client,
        "I want to travel from Tashkent to Istanbul from May 15 to May 20 with two adults and a six-year-old "
        "child. Our budget excluding flights is $1,500.",
    )
    # AI-04: Istanbul is recognised abroad and answered honestly (no data, no guess).
    assert body["needs_clarification"] is False and body["results"] is None
    assert body["explanation"].startswith("Istanbul (Türkiye) is outside Uzbekistan")
    assert body["provider_options"] and all(
        o["coverage"] == "not_confirmed" for o in body["provider_options"]
    )
    trip = body["trip"]
    assert trip["destination"] == "Istanbul (Türkiye)" and trip["origin"] == "Tashkent"
    assert trip["calendar_days"] == 6 and trip["nights"] == 5
    assert any("6 calendar days and 5 nights" in n for n in trip["notes"])
    assert trip["budget"]["excludes"] == ["flights"] and trip["itinerary_available"] is False


def test_trip_beyond_the_search_window_is_kept_with_a_note(client):
    (body,) = _turns(client, "Toshkentdan Samarqandga 15-maydan 20-maygacha 2 kishi")
    assert body["needs_clarification"] is False and body["results"] is None
    assert "90" in body["explanation"] and body["trip"]["destination"] == "Samarqand"


def test_dates_conflict_is_asked(client):
    (body,) = _turns(client, "Trip from Tashkent to Bukhara May 15 to May 20, 4 days")
    assert "6 calendar days and 5 nights" in body["clarification"] and "4 days" in body["clarification"]


def test_dollar_fare_limit_without_trip_still_asks_for_uzs(client):
    (body,) = _turns(client, "Tashkent to Samarkand tomorrow under $50")
    assert "UZS" in body["clarification"] and body["trip"] is None


@pytest.mark.parametrize(
    ("text", "start"),
    [
        ("Toshkentdan Samarqandga ertaga", "Toshkent → Samarqand"),
        ("Из Ташкента в Самарканд завтра", "Ташкент → Самарканд"),
        ("Tashkent to Samarkand tomorrow", "I found"),
    ],
)
def test_explanations_follow_the_users_language(client, text, start):
    (body,) = _turns(client, text)
    assert uz_out(start) in body["explanation"]  # Uzbek answers use the configured alphabet


def test_budget_excluding_flights_does_not_mean_travel_by_air(client):
    (body,) = _turns(client, "Tashkent to Samarkand with 2 adults, budget $1,500 excluding flights")
    assert body["intent"]["modes"] == []


# --- AI-04: geography ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "place", "start"),
    [
        ("Istambulga bormoqchiman", "intl-istanbul", "Istanbul (Turkiya)"),
        ("Как добраться из Ташкента в Алматы завтра", "intl-almaty", "Алматы (Казахстан)"),
        ("Toshkentdan Olmaotaga", "intl-almaty", "Olmaota (Qozogʻiston)"),
        ("Flights to Dubai next week", "intl-dubai", "Dubai (United Arab Emirates)"),
    ],
)
def test_places_abroad_are_named_with_their_country_in_the_users_language(client, text, place, start):
    (body,) = _turns(client, text)
    assert body["state"]["abroad_destination_id"] == place
    uz = body["understanding"]["reply_language"] == "uz"
    assert body["explanation"].startswith(uz_out(start) if uz else start)
    assert body["results"] is None  # no transport data abroad: nothing searched, nothing invented


def test_choosing_a_place_in_uzbekistan_replaces_the_one_abroad(client):
    _, second = _turns(client, "Toshkentdan Istanbulga", "Actually, let's go to Samarkand instead, tomorrow")
    assert second["state"]["abroad_destination_id"] is None
    assert second["intent"]["destination_id"] == "samarkand" and second["results"] is not None


def test_forged_abroad_id_is_dropped(client):
    (body,) = _turns(client, "ertaga", context={"abroad_destination_id": "intl-atlantis"})
    assert body["state"]["abroad_destination_id"] is None


def test_every_location_belongs_to_one_of_the_14_regions(client):
    from app.data.reference import LOCATIONS
    from app.services.provider_directory import region_of

    assert all(region_of(loc) for loc in LOCATIONS)
    xiva = client.get("/api/v1/locations", params={"q": "Xiva"}).json()["items"]
    assert {(x["id"], x["kind"], x["region_id"]) for x in xiva} >= {
        ("khiva", "city", "khorezm"),
        ("district-xorazm-xiva", "district", "khorezm"),
    }
