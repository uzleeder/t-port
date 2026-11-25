"""T-AI milestone AI-01/02: language layer, typo correction and the specification's scenarios."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from app.ai.benchmarks.evaluate import evaluate
from app.ai.language import detect_language, normalize, transliterate_uz_cyrillic
from app.ai.places import PlaceMatcher, distance

APP = Path(__file__).resolve().parents[1] / "app"


# --- independence: no external AI inference ------------------------------------------------


def test_no_external_ai_client_in_the_code():
    assert importlib.util.find_spec("anthropic") is None or True  # may be installed; must be unused
    banned = ("import anthropic", "from anthropic", "import openai", "from openai", "google.generativeai")
    hits = [
        f"{p.relative_to(APP)}: {b}"
        for p in APP.rglob("*.py")
        for b in banned
        if b in p.read_text(encoding="utf-8")
    ]
    assert hits == []


def test_external_ai_engine_setting_is_refused():
    from pydantic import ValidationError

    from app.core.config import Settings

    with pytest.raises(ValidationError):
        Settings(ai_engine="anthropic")


# --- language layer ---------------------------------------------------------------------------


def test_apostrophe_variants_are_unified_and_original_is_untouched():
    original = "Fargʻona va Qo‘qon, Gʼijduvon"
    assert normalize(original) == "Farg'ona va Qo'qon, G'ijduvon"
    assert original == "Fargʻona va Qo‘qon, Gʼijduvon"


@pytest.mark.parametrize(
    ("cyr", "lat"),
    [
        ("Тошкентдан Самарқандга эртага", "Toshkentdan Samarqandga ertaga"),
        ("Фарғона", "Farg'ona"),
        ("Ўзбекистон", "O'zbekiston"),
        ("Ейилган ер", "Yeyilgan yer"),
        ("Шаҳрисабз", "Shahrisabz"),
    ],
)
def test_uzbek_cyrillic_transliteration(cyr, lat):
    assert transliterate_uz_cyrillic(cyr) == lat


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("Toshkentdan Samarqandga ertaga boraman", "uz-Latn"),
        ("Тошкентдан Самарқандга эртага", "uz-Cyrl"),
        ("Как добраться из Ташкента в Бухару", "ru"),
        ("Cheapest train from Tashkent to Bukhara tomorrow", "en"),
    ],
)
def test_language_detection(text, code):
    assert detect_language(text).code == code


def test_mixed_language_is_detected():
    g = detect_language("Мне нужно поехать из Ташкента в Самарканд tomorrow.")
    assert g.code == "ru" and g.mixed and "en" in g.others and g.reply_language == "ru"


def test_keyboard_neighbours_cost_less():
    assert distance("toshkent", "tishkent") < distance("toshkent", "tmshkent")  # o/i neighbours, o/m not


# --- place correction ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def matcher():
    from app.data.reference import LOCATIONS, STATIONS
    from app.services.catalog import LocationCatalog

    return PlaceMatcher(LocationCatalog(LOCATIONS, STATIONS))


def test_typos_are_corrected_with_roles_and_endings_kept(matcher):
    r = matcher.correct("Toshkntdan samrqandga ertaga")
    by_id = {c.location_id: c for c in r.corrections}
    assert by_id["tashkent"].corrected == "Toshkentdan" and by_id["tashkent"].role == "origin"
    assert by_id["samarkand"].corrected == "Samarqandga" and by_id["samarkand"].role == "destination"
    assert all(0 < c.confidence <= 1 for c in r.corrections)


def test_everyday_words_and_unknown_places_are_left_alone(matcher):
    for text in ("mehmonhona kerak", "poyez qachon ketadi", "oilam blan sayohat", "Bozorga borish kerak"):
        r = matcher.correct(text)
        assert r.corrections == [] and r.abroad == [], text


def test_places_abroad_are_recognised_not_forced_onto_uzbekistan(matcher):
    r = matcher.correct("Istambulga bormoqchiman")
    assert r.abroad == [("intl-istanbul", "destination")]
    assert all(not c.location_id.startswith(("district-", "city-")) for c in r.corrections)


def test_city_wins_over_a_district_of_the_same_name(matcher):
    r = matcher.correct("andijnga")
    assert not r.ambiguous and r.corrections[0].location_id == "andijan"


def test_benchmark_meets_acceptance_thresholds(catalog):
    """The AI-01/02 acceptance gate (docs/EVALUATION.md). Raise thresholds, never lower them."""
    r = evaluate(catalog)
    assert r.route_accuracy >= 0.95, r.route_failures
    assert r.language_accuracy >= 0.95
    assert r.date_accuracy == 1.0
    assert r.synthetic_resolved >= 0.95
    assert r.synthetic_auto >= 0.75
    assert r.synthetic_wrong == 0.0  # never the wrong place
    assert r.false_positive_auto_rate == 0.0  # never silently turn a word into a place
    assert r.false_positive_rate <= 0.05
    assert r.trip_case_accuracy >= 0.9, r.trip_failures  # AI-03 trip details
    assert r.trip_field_accuracy >= 0.97
    assert r.abroad_accuracy >= 0.9, r.abroad_failures  # AI-04 places abroad


# --- the specification's scenarios through the API ------------------------------------------------


def _ask(client, text):
    r = client.post("/api/v1/ai/interpret", json={"text": text})
    assert r.status_code == 200
    return r.json()


def test_scenario_1_misspelled_uzbek_request_is_understood_without_inventing(client):
    body = _ask(client, "Toshkntdan samrqandga oilam blan boraman")
    u = body["understanding"]
    assert u["original"] == "Toshkntdan samrqandga oilam blan boraman"
    assert u["language"] == "uz-Latn"
    assert {c["location_id"] for c in u["corrections"]} == {"tashkent", "samarkand"}
    assert body["intent"]["origin_id"] == "tashkent" and body["intent"]["destination_id"] == "samarkand"
    # No date given: T-AI asks which day (in Uzbek) instead of assuming, and searches nothing.
    assert body["needs_clarification"] is True and body["results"] is None
    assert body["state"]["pending"] in ("date", "trip_dates")
    assert {r["text"] for r in body["quick_replies"]} == {"bugun", "ertaga"}
    assert body["trip"]["travellers"]["family"] is True  # "oilam bilan"


def test_scenario_4_mixed_language_request(client):
    body = _ask(client, "Мне нужно поехать из Ташкента в Самарканд tomorrow.")
    assert body["understanding"]["language"] == "ru" and body["understanding"]["reply_language"] == "ru"
    assert body["intent"]["origin_id"] == "tashkent" and body["intent"]["destination_id"] == "samarkand"
    assert body["intent"]["travel_date"] is not None


def test_scenario_5_place_resolved_from_the_catalogue(client):
    body = _ask(client, "Men Chortoqga boraman.")
    assert body["intent"]["destination_id"] == "district-namangan-chortoq"


def test_uzbek_cyrillic_request_reaches_search(client):
    body = _ask(client, "Тошкентдан Самарқандга эртага")
    assert body["understanding"]["language"] == "uz-Cyrl"
    assert body["understanding"]["corrected"] == "Toshkentdan Samarqandga ertaga"
    assert body["results"] is not None


def test_medium_confidence_correction_is_confirmed_in_the_users_language(client):
    body = _ask(client, "Как добраться из Ташкента в Бухру завтра")
    assert body["needs_clarification"] is True and body["results"] is None
    assert body["clarification"].startswith("Вы имели в виду")
    suggested = body["understanding"]["suggested_text"]
    assert "Бухара" in suggested
    again = _ask(client, suggested)  # the user says yes: the suggestion is sent back as the request
    assert again["intent"]["destination_id"] == "bukhara" and again["results"] is not None


def test_russian_case_forms_are_not_typos(client):
    body = _ask(client, "Как добраться из Ташкента в Бухару завтра")
    assert body["understanding"]["corrections"] == []
    assert body["intent"]["destination_id"] == "bukhara"


def test_landmark_names_are_not_corrected(client):
    for text in (
        "Tell me about Poi Kalon",
        "Tell me about Rishtan Ceramics",
        "Tell me about Moynaq Ship Graveyard",
    ):
        body = _ask(client, text)
        assert body["understanding"]["corrections"] == [], text
        assert body["places"], text  # T-AI still answers from its place knowledge
