"""T-AI in Uzbek (official Latin alphabet) and English: letters, guide translation, page language."""

from __future__ import annotations

import json
import re

import pytest

from app.ai import language, messages
from app.ai.itinerary import DATA_UZ, guide_regions, guide_stops
from app.ai.knowledge import PlaceKnowledge
from app.ai.language import OKINA, TUTUQ, new_uz_letters, official_uz
from app.api.v1.ai_routes import _KEEP
from app.data.gazetteer import COUNTRIES, PLACES
from app.providers import directory_i18n

from .test_t_ai_conversation import INTERPRET, _turns

LOOKALIKE = re.compile(r"[‘’'`´ʹ′]")  # never inside an Uzbek word in T-AI's output


def official_problems(text: str) -> list[str]:
    """Look-alike apostrophes inside words, or ʻ / ʼ in the wrong place."""
    bad = []
    if official_uz(text) != text:
        bad.append("look-alike apostrophe")
    if re.search(rf"(?<![oOgG]){OKINA}", text):
        bad.append("ʻ after a letter other than o/g")
    if re.search(rf"[oOgG]{TUTUQ}(?=\w)", text):
        bad.append("ʼ used for oʻ/gʻ")
    return bad


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Yo‘q, qayta yozaman", "Yoʻq, qayta yozaman"),
        ("O'zbekiston, G`ijduvon, to‘g’ridan-to‘g‘ri", "Oʻzbekiston, Gʻijduvon, toʻgʻridan-toʻgʻri"),
        ("ma’lumot, san'at, qal’a", "maʼlumot, sanʼat, qalʼa"),
        ("“Toshkentdan” ‘quoted’", "“Toshkentdan” ‘quoted’"),  # quotation marks are left alone
        ("Oʻzbekiston maʼlumot", "Oʻzbekiston maʼlumot"),  # already official: unchanged
    ],
)
def test_official_uzbek_letters(text, expected):
    assert official_uz(text) == expected


def _uzbek_strings():
    for name in dir(messages):
        table = getattr(messages, name)
        if isinstance(table, dict):
            for key, row in table.items():
                if isinstance(row, dict) and isinstance(row.get("uz"), str):
                    yield f"messages.{name}[{key}]", row["uz"]
                elif isinstance(row, dict):  # _MONTHS / _WEEKDAYS style tables
                    pass
    for c in COUNTRIES.values():
        yield f"country {c.code}", c.names["uz"]
    for p in PLACES:
        yield f"abroad {p.id}", p.name("uz")
    for pid, row in directory_i18n._DESCRIPTION.items():
        yield f"provider {pid}", row["uz"]
    for label, row in directory_i18n._ACTION.items():
        yield f"action {label}", row["uz"]
    yield "coverage note", directory_i18n._COVERAGE_NOTE["uz"]


def test_every_uzbek_template_uses_the_official_alphabet():
    problems = [
        (where, text, official_problems(text)) for where, text in _uzbek_strings() if official_problems(text)
    ]
    assert not problems, problems[:5]


def test_place_knowledge_answers_in_official_uzbek():
    knowledge = PlaceKnowledge.load()
    for p in knowledge.places:
        for field, value in vars(p.text["uz"]).items():
            assert not official_problems(value), (p.key, field, value)


# --- the guide in Uzbek ---------------------------------------------------------------------------


def test_every_guide_place_and_region_has_uzbek_text_in_the_official_alphabet():
    uz = json.loads(DATA_UZ.read_text(encoding="utf-8"))
    assert uz["reviewed"] is False  # stated honestly until a native editor reviews it
    regions = uz["regions"]
    assert set(regions) == guide_regions()
    for rid in guide_regions():
        assert regions[rid]["intro"] and not official_problems(regions[rid]["intro"])
        places = regions[rid]["places"]
        assert set(places) == {s.slug for s in guide_stops(rid)}, rid
        for slug, entry in places.items():
            stop = next(s for s in guide_stops(rid) if s.slug == slug)
            assert entry["name"] and (entry["text"] or not stop.text), (rid, slug)
            if stop.location:
                assert entry.get("location"), (rid, slug, "location line not translated")
            for value in entry.values():
                assert not official_problems(value), (rid, slug, value)
                assert not LOOKALIKE.search(value), (rid, slug, value)


# --- through the API -----------------------------------------------------------------------------


_SKIP = {"understanding", "source", "explore_url", "search_query", "state", "intent", "results"}


def _strings(node, skip=_SKIP):
    """Every string T-AI wrote, leaving out the user's own words, links and ids."""
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for k, v in node.items():
            if k not in skip:
                yield from _strings(v, skip)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v, skip)


@pytest.mark.parametrize(
    "text",
    [
        "Buxoroga 3 kunlik sayohat rejasi, byudjet 400 dollar, mehmonxona kechasiga 40 dollar",
        "Ertaga Toshkentdan Samarqandga eng arzon yo'l",
        "Juma kuni Toshkentdan Buxoroga eng tez yo‘l",
        "Toshkentdan Olmaotaga",
        "Samarqandda nimalarni ko‘rish mumkin?",
    ],
)
def test_uzbek_replies_use_the_official_alphabet_whatever_the_user_typed(client, text):
    (body,) = _turns(client, text)
    assert body["understanding"]["reply_language"] == "uz"
    for s in _strings(body, skip=_KEEP):
        assert not official_problems(s), s


def test_a_plan_in_uzbek_uses_the_uzbek_guide_text(client):
    (body,) = _turns(client, "Buxoroga 3 kunlik sayohat rejasi")
    stops = body["itinerary"]["days"][0]["stops"]
    assert [s["name"] for s in stops] == ["Poyi Kalon", "Ark qalʼasi", "Bolo Hovuz masjidi"]
    assert all(s["language"] == "uz" for s in stops)
    assert stops[0]["location"] == "Tarixiy Buxoro" and stops[0]["source"].startswith("https://")
    assert "tarjima qilingan" in body["itinerary"]["notes"][-1]
    assert body["itinerary"]["intro"].startswith("Tarixiy markazni piyoda")
    (en,) = _turns(client, "Plan 3 days in Bukhara")
    assert en["itinerary"]["days"][0]["stops"][0]["name"] == "Poi Kalon"


def test_seeing_words_are_not_mistaken_for_places(client):
    (body,) = _turns(client, "Xivada nimalarni koʻrish mumkin?")
    assert body["understanding"]["suggested_text"] is None
    assert [p["key"] for p in body["places"]][:1] == ["itchan-kala"]


@pytest.mark.parametrize(
    ("text", "page", "reply"),
    [
        ("Samarqand", "uz", "uz"),  # no language markers: the page's language
        ("Samarkand", "ru", "ru"),
        ("Samarkand", "en", "en"),
        ("Samarkand", None, "en"),
        ("What can I see in Khiva?", "uz", "en"),  # an English message is answered in English
        ("Xivada nimalarni ko'rish mumkin?", "en", "uz"),  # an Uzbek message in Uzbek
    ],
)
def test_the_page_language_only_decides_when_the_message_shows_none(client, text, page, reply):
    body = client.post(INTERPRET, json={"text": text, "ui_language": page}).json()
    assert body["understanding"]["reply_language"] == reply


def test_unknown_page_language_is_rejected(client):
    assert client.post(INTERPRET, json={"text": "Samarkand", "ui_language": "de"}).status_code == 422


# --- the 2027 alphabet (law O'RQ-1184: Ö, Ğ, Ş, Ç replace Oʻ, Gʻ, Sh, Ch; the tutuq stays) -------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Oʻzbekiston", "Özbekiston"),
        ("ogʻirligi", "oğirligi"),
        ("saqlash sharoiti", "saqlaş şaroiti"),
        ("choy, Chorsu, SHAHAR", "çoy, Çorsu, ŞAHAR"),
        ("Toʻgʻridan-toʻgʻri", "Töğridan-töğri"),
        ("maʼlumot, qalʼa, tong", "maʼlumot, qalʼa, tong"),  # tutuq and ng stay
        (
            "avtobus (Demo Coach Lines), AvtoTicket",
            "avtobus (Demo Coach Lines), AvtoTicket",
        ),  # foreign names kept
        ("Yo‘q", "Yöq"),  # look-alike apostrophes first become the official oʻ
    ],
)
def test_the_2027_alphabet(text, expected):
    assert new_uz_letters(text) == expected


def test_the_old_alphabet_can_be_kept_by_setting(monkeypatch):
    monkeypatch.setattr(language, "UZ_ALPHABET", "1995")
    assert language.uz_out("Yo‘q, choy") == "Yoʻq, choy"
    monkeypatch.setattr(language, "UZ_ALPHABET", "2027")
    assert language.uz_out("Yo‘q, choy") == "Yöq, çoy"


def test_uzbek_answers_are_written_in_the_2027_letters(client):
    (body,) = _turns(client, "Buxoroga 3 kunlik sayohat rejasi, mehmonxona kechasiga 40 dollar")
    assert body["clarification"] == "Qayerdan yölga çiqasiz?"
    assert body["trip"]["destination"] == "Buxoro"
    for s in _strings(body, skip=_KEEP):
        assert new_uz_letters(s) == s, s  # nothing left to convert: no oʻ, gʻ, sh or ch
    lodging = next(line for line in body["budget"]["lines"] if line["category"] == "lodging")
    assert lodging["detail"] == "40 USD × 2 keça"


def test_english_and_russian_answers_are_untouched(client):
    (en,) = _turns(client, "Plan 3 days in Bukhara")
    assert not any(c in s for s in _strings(en) for c in "öğşçÖĞŞÇ")
    (ru,) = _turns(client, "План поездки в Хиву на 2 дня")
    assert ru["clarification"] == "Откуда вы отправляетесь?"


@pytest.mark.parametrize(
    "text",
    [
        "Ertaga Toşkentdan Şahrisabzga",  # 2027 letters
        "Ertaga Toshkentdan Shahrisabzga",  # current letters
        "Ertaga Toshkentdan Shahrisabzga".replace("sh", "ş"),
    ],
)
def test_both_alphabets_are_understood(client, text):
    (body,) = _turns(client, text)
    assert body["intent"]["origin_id"] == "tashkent" and body["intent"]["destination_id"] == "city-shahrisabz"
    assert body["understanding"]["reply_language"] == "uz"


def test_location_search_accepts_the_2027_letters(client):
    names = [item["id"] for item in client.get("/api/v1/locations", params={"q": "Çirçiq"}).json()["items"]]
    assert "city-chirchiq" in names


def test_place_questions_in_uzbek_are_answered_in_uzbek(client):
    body = client.post(INTERPRET, json={"text": "Registon haqida aytib bering"}).json()
    assert body["understanding"]["reply_language"] == "uz"
    assert body["places"][0]["name"] == "Registon maydoni"


@pytest.mark.parametrize(
    ("text", "lang"),
    [
        ("Cheapest way from Tashkent to Samarkand", "en"),
        ("Toshkentdan Samarqandga qanday borsam boʻladi?", "uz"),
        ("Как доехать из Ташкента в Самарканд?", "ru"),
    ],
)
def test_the_disclaimer_is_in_the_reply_language(client, text, lang):
    body = client.post(INTERPRET, json={"text": text}).json()
    assert body["understanding"]["reply_language"] == lang
    expected = messages.say("disclaimer", lang)
    assert body["disclaimer"] == (language.uz_out(expected) if lang == "uz" else expected)
