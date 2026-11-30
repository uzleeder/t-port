"""Phase 4: real provider directory, safe booking redirects, provider options, regions, guards."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlsplit

import pytest
from fastapi.testclient import TestClient

from app.ai.service import NO_VERIFIED_DATA
from app.core.config import Settings
from app.data.regions import REGIONS
from app.domain.models import TransportMode
from app.providers.base import validate_booking_url
from app.providers.directory import (
    PROVIDERS,
    IntegrationLevel,
    booking_target,
    get_provider,
    route_options,
)

from .conftest import TOMORROW

REGISTRY_URLS = {booking_target(p) for p in PROVIDERS if p.can_redirect}


@pytest.fixture
def no_demo_client(app_factory, settings):
    """The app as shipped: no data source is registered, so no journeys at all."""
    with TestClient(app_factory(providers=None)) as c:
        yield c


# --- directory ----------------------------------------------------------------------------


def test_directory_ids_are_unique_and_core_providers_present():
    ids = [p.id for p in PROVIDERS]
    assert len(ids) == len(set(ids))
    for required in ("uzbekistan-railways", "uzbekistan-airways", "avtoticket", "yandex-go", "indrive"):
        assert get_provider(required) is not None


def test_no_provider_claims_data_access_it_does_not_have():
    for p in PROVIDERS:
        # Nobody has granted data access yet, so nothing may sit above a public redirect.
        assert p.integration_level <= IntegrationLevel.PUBLIC_REDIRECT, p.id
        assert not (p.supports_live_prices or p.supports_schedules or p.supports_availability), p.id
        assert not p.supports_deep_links, p.id


def test_every_enabled_booking_url_passes_the_redirect_allow_list():
    for p in PROVIDERS:
        if p.can_redirect:
            url = booking_target(p)
            assert url and url.startswith("https://"), p.id
            assert urlsplit(url).hostname in p.booking_hosts, p.id


def test_unverified_providers_are_disabled():
    for pid in ("air-samarkand", "skyscanner", "tashkent-bus-station", "dtransport"):
        p = get_provider(pid)
        assert not p.can_redirect, pid


def test_route_options_skip_duplicates_info_sites_and_disabled_entries():
    ids = {p.id for p in route_options(frozenset())}
    assert {"atto", "uztrans", "mintrans", "data-egov", "skyscanner", "air-samarkand"}.isdisjoint(ids)
    trains = [p.id for p in route_options(frozenset({TransportMode.TRAIN}))]
    assert trains == ["uzbekistan-railways"]
    flights = {p.id for p in route_options(frozenset({TransportMode.FLIGHT}))}
    assert {"uzbekistan-airways", "silk-avia", "centrum-air", "qanot-sharq"} <= flights


@pytest.mark.parametrize(
    "url",
    [
        "http://eticket.railway.uz/en/",  # not https
        "https://user:pw@eticket.railway.uz/",  # credentials
        "https://eticket.railway.uz:8443/",  # odd port
        "https://eticket.railway.uz.evil.example/",  # look-alike host
        "https://evil-eticket.railway.uz.example/",
        "javascript:alert(1)",
    ],
)
def test_unsafe_redirect_destinations_are_rejected(url):
    p = get_provider("uzbekistan-railways")
    assert validate_booking_url(url, p.booking_hosts) is None


# --- API ------------------------------------------------------------------------------------


def test_providers_endpoint_lists_enabled_providers(client):
    r = client.get("/api/v1/providers")
    assert r.status_code == 200
    body = r.json()
    ids = {p["id"] for p in body}
    assert "uzbekistan-railways" in ids and "air-samarkand" not in ids
    rail = next(p for p in body if p["id"] == "uzbekistan-railways")
    assert rail["integration_level"] == 1 and rail["supports_live_prices"] is False
    assert rail["booking_url"] == "https://eticket.uzrailpass.uz/en/home"
    everything = client.get("/api/v1/providers", params={"include_disabled": True}).json()
    sam = next(p for p in everything if p["id"] == "air-samarkand")
    assert sam["booking_url"] is None and sam["action_label"] is None


def test_booking_link_comes_from_the_registry_only(client):
    r = client.get(
        "/api/v1/providers/uzbekistan-airways/booking-link",
        params={"url": "https://evil.example/", "next": "https://evil.example/"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["url"] == "https://booking.uzairways.com/"
    assert body["host"] == "booking.uzairways.com"
    redirect = client.get(
        "/api/v1/providers/uzbekistan-airways/booking-link",
        params={"redirect": True, "url": "https://evil.example/"},
        follow_redirects=False,
    )
    assert redirect.status_code == 303
    assert redirect.headers["location"] == "https://booking.uzairways.com/"


def test_disabled_and_unknown_providers_cannot_redirect(client):
    for pid in ("air-samarkand", "skyscanner", "uztrans"):
        r = client.get(
            f"/api/v1/providers/{pid}/booking-link", params={"redirect": True}, follow_redirects=False
        )
        assert r.status_code == 409, pid
        assert r.json()["error"]["code"] == "provider_not_bookable"
    assert client.get("/api/v1/providers/nope/booking-link").status_code == 404
    assert client.get("/api/v1/providers/BAD%2Fid/booking-link").status_code in (404, 422)


def test_regions_cover_all_fourteen(client):
    body = client.get("/api/v1/regions").json()
    assert [r["id"] for r in body] == [r.id for r in REGIONS]
    assert len(body) == 14
    khorezm = client.get("/api/v1/regions/khorezm").json()
    assert [a["iata"] for a in khorezm["airports"]] == ["UGC"]
    assert khorezm["names"]["ru"] == "Хорезмская область"
    assert khorezm["providers"] and all(
        p["data_status"] == "check_with_provider" for p in khorezm["providers"]
    )
    jizzakh = client.get("/api/v1/regions/jizzakh").json()
    assert jizzakh["airports"] == [] and {a["iata"] for a in jizzakh["nearby_airports"]} == {"SKD", "TAS"}
    assert client.get("/api/v1/regions/atlantis").status_code == 404


# --- search: verified offers apart from provider options ------------------------------------


def test_search_without_sources_returns_provider_options_not_journeys(no_demo_client):
    r = no_demo_client.get(
        "/api/v1/journeys/search",
        params={"origin": "tashkent", "destination": "samarkand", "date": TOMORROW.isoformat()},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["items"] == [] and body["total"] == 0
    assert body["contains_demo_data"] is False
    assert body["coverage"]["live_data"] is False and body["coverage"]["verified_sources"] == 0
    options = body["provider_options"]
    assert options, "travellers must still be sent to real providers"
    for o in options:
        assert o["data_status"] == "check_with_provider"
        assert o["coverage"] == "not_confirmed"
        assert o["url"] in REGISTRY_URLS
        assert not {"price", "currency", "departure_time", "seats"} & o.keys()  # unknown stays unknown


def test_mode_filter_limits_provider_options(no_demo_client):
    body = no_demo_client.get(
        "/api/v1/journeys/search",
        params={
            "origin": "tashkent",
            "destination": "bukhara",
            "date": TOMORROW.isoformat(),
            "modes": "train",
        },
    ).json()
    assert [o["provider_id"] for o in body["provider_options"]] == ["uzbekistan-railways"]


def test_destination_without_airport_gets_an_access_note(no_demo_client):
    body = no_demo_client.get(
        "/api/v1/journeys/search",
        params={
            "origin": "tashkent",
            "destination": "khiva",
            "date": TOMORROW.isoformat(),
            "modes": "flight",
        },
    ).json()
    assert any("Urgench (UGC)" in n for n in body["access_notes"])


def test_demo_results_stay_labelled_and_separate(client):
    body = client.get(
        "/api/v1/journeys/search",
        params={"origin": "tashkent", "destination": "samarkand", "date": TOMORROW.isoformat()},
    ).json()
    assert body["contains_demo_data"] is True and body["coverage"]["demo_data"] is True
    assert body["coverage"]["live_data"] is False
    option_urls = {o["url"] for o in body["provider_options"]}
    assert option_urls <= REGISTRY_URLS
    assert all(not j.get("booking_url") or j["booking_url"] not in option_urls for j in body["items"])


# --- AI ----------------------------------------------------------------------------------


def test_ai_without_verified_data_says_so_and_names_registry_providers(no_demo_client):
    r = no_demo_client.post(
        "/api/v1/ai/interpret", json={"text": "train from Tashkent to Samarkand tomorrow"}
    )
    assert r.status_code == 200
    body = r.json()
    assert body["explanation"].startswith(NO_VERIFIED_DATA)
    assert "Uzbekistan Railways" in body["explanation"]
    assert "UZS" not in body["explanation"] and "so'm" not in body["explanation"]
    links = [o["url"] for o in body["results"]["provider_options"]]
    assert links and set(links) <= REGISTRY_URLS  # T-AI cannot invent booking links


# --- production guard -------------------------------------------------------------------


_PROD = dict(
    environment="production",
    database_url="postgresql+psycopg://app:s3cret@db.internal/tport",
    cors_origins=["https://tport.example"],
)


def test_the_app_ships_no_simulated_data():
    """Demo timetables, the TEST booking provider and fault simulation live in tests/ only."""
    import app as app_pkg
    from app.providers.registry import CONTRACTS, adapter_factories

    assert CONTRACTS == () and adapter_factories(None, None) == {}
    root = Path(app_pkg.__file__).parent
    assert not (root / "providers" / "demo").exists()
    for name in ("synthetic_booking.py", "simulation.py"):
        assert not list(root.rglob(name)), name
    for f in root.rglob("*.py"):
        text = f.read_text(encoding="utf-8")
        assert "from tests" not in text and "import tests" not in text, f
    for key in (
        "enable_demo_provider",
        "demo_provider_mode",
        "enable_fault_simulation",
        "enable_synthetic_booking",
    ):
        assert key not in Settings.model_fields, key


def test_the_app_lists_only_verified_airports_as_stations():
    """No placeholder rail or bus stations: the app's stations are the 11 airports with IATA codes."""
    from app.data.reference import STATIONS
    from app.data.regions import AIRPORTS
    from app.domain.models import StationKind

    assert all(s.kind == StationKind.AIRPORT for s in STATIONS)
    assert {s.code for s in STATIONS} == set(AIRPORTS)
    for s in STATIONS:
        assert s.location_id == AIRPORTS[s.code].location_id and s.name == AIRPORTS[s.code].name
