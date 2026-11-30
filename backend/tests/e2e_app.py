"""API for the browser (Playwright) tests only: the real app, plus test fixture data sources.

T-Port itself ships no simulated data. The browser tests still need journeys to click through,
so this module starts the same ``create_app`` with two labelled fixtures from ``tests/support``:
the demo timetable (every journey marked as demo data, never bookable) and a fictional bookable
TEST provider (booking.synthrail.test). Refuses to run in production.

    node scripts/dev.mjs --e2e        # website + this API, for `npx playwright test`
"""

from __future__ import annotations

from app.core.clock import SystemClock
from app.core.config import get_settings
from app.data.reference import LOCATIONS
from app.main import create_app
from app.providers.feed import FeedAdapter
from app.services.catalog import LocationCatalog
from tests.support.demo_adapter import DEMO_CONTRACT, DemoAdapter
from tests.support.fixture_stations import FIXTURE_STATIONS
from tests.support.synthetic_booking import (
    SYNTHETIC_BOOKING_CONTRACT,
    SYNTHETIC_BOOKING_FEED,
    SYNTHETIC_BOOKING_INFO,
)


def create_e2e_app():
    settings = get_settings()
    if settings.is_production:
        raise RuntimeError("tests.e2e_app is for browser tests only and never runs in production")
    clock = SystemClock()
    catalog = LocationCatalog(LOCATIONS, FIXTURE_STATIONS)
    return create_app(
        settings,
        clock=clock,
        providers=[
            DemoAdapter(catalog, clock),
            FeedAdapter(SYNTHETIC_BOOKING_INFO, SYNTHETIC_BOOKING_FEED, catalog, clock),
        ],
        contracts=[DEMO_CONTRACT, SYNTHETIC_BOOKING_CONTRACT],
        stations=FIXTURE_STATIONS,
    )


app = create_e2e_app()
