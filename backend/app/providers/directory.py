"""Real transport provider directory (Phase 4).

This is the list of genuine Uzbek and international transport services T-Port can point
travellers to. It is separate from the *data* provider registry (``registry.py``): a directory
entry only says where a traveller can search or buy on the provider's own website or app. It
never carries prices, schedules or availability.

Integration levels (never raised without evidence; see docs/provider-access-requirements.md):

* 0 DIRECTORY_ONLY      listed for information; no booking action is offered
* 1 PUBLIC_REDIRECT     a verified public booking website or official app link
* 2 DEEP_LINK           a documented or authorised route-specific search link
* 3 TIMETABLE           authorised timetable data (prices may be unknown)
* 4 LIVE_OFFERS         authorised live offers with prices and availability

Every URL below was opened on ``LAST_CHECKED`` and confirmed to load and to be the service it
names (page title). Hosts in ``booking_hosts`` are the only places a booking redirect may go.
No provider has granted T-Port data access yet, so none is above level 1; capability flags for
live prices, schedules, availability and deep links are all off.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import IntEnum, StrEnum

from app.domain.models import TransportMode
from app.providers.base import validate_booking_url

LAST_CHECKED = date(2026, 11, 30)


class IntegrationLevel(IntEnum):
    DIRECTORY_ONLY = 0
    PUBLIC_REDIRECT = 1
    DEEP_LINK = 2
    TIMETABLE = 3
    LIVE_OFFERS = 4


class ProviderType(StrEnum):
    RAIL_OPERATOR = "railway_operator"
    AIRLINE = "airline"
    METASEARCH = "metasearch"
    BUS_TICKETING = "bus_ticketing"
    BUS_STATION = "bus_station"
    MULTIMODAL_APP = "multimodal_app"
    TAXI = "taxi"
    SHARED_RIDE = "shared_ride"
    GOVERNMENT = "government_resource"
    OPEN_DATA = "open_data"


class AuthorizationStatus(StrEnum):
    NOT_REQUESTED = "not_requested"  # public website only; no data access asked for yet
    TO_REQUEST = "to_request"  # an access route is known (partner programme, agency desk)
    REQUESTED = "requested"
    GRANTED = "granted"


class OperationalStatus(StrEnum):
    REACHABLE = "reachable"  # the public website loaded when last checked
    UNREACHABLE = "unreachable"  # it did not load when last checked
    BLOCKED_AUTOMATED_CHECKS = "blocked_automated_checks"  # loads for people; refuses automated checks
    UNVERIFIED = "unverified"


@dataclass(frozen=True, slots=True)
class DirectoryProvider:
    id: str
    display_name: str
    modes: frozenset[TransportMode]
    provider_type: ProviderType
    official_website: str
    integration_level: IntegrationLevel
    enabled: bool
    operational_status: OperationalStatus
    attribution_text: str
    source_reference: str  # where the URLs come from / how they were verified
    booking_url: str | None = None  # public booking page or official app link (level >= 1)
    application_url: str | None = None
    booking_hosts: frozenset[str] = frozenset()
    action_label: str = "Visit Provider Website"
    description: str = ""
    coverage_note: str = "Coverage not confirmed: check your route on the provider's website."
    supported_countries: frozenset[str] = frozenset({"UZ"})
    # Canonical T-Port location IDs the provider is *confirmed* to serve. None = not confirmed.
    supported_location_ids: frozenset[str] | None = None
    authorization_status: AuthorizationStatus = AuthorizationStatus.NOT_REQUESTED
    authorization_reference: str | None = None
    access_contact: str | None = None  # where to ask for data access (public contact)
    terms_url: str | None = None
    last_verified_at: date = LAST_CHECKED
    supports_live_prices: bool = False
    supports_schedules: bool = False
    supports_availability: bool = False
    supports_deep_links: bool = False
    # Shown as a "search directly" option for routes. Off for apps whose inventory duplicates
    # other providers (ATTO) and for information-only resources.
    route_option: bool = True
    notes: tuple[str, ...] = field(default_factory=tuple)

    @property
    def can_redirect(self) -> bool:
        return (
            self.enabled
            and self.integration_level >= IntegrationLevel.PUBLIC_REDIRECT
            and self.operational_status != OperationalStatus.UNREACHABLE
            and booking_target(self) is not None
        )


_TRAIN = frozenset({TransportMode.TRAIN})
_FLIGHT = frozenset({TransportMode.FLIGHT})
_BUS = frozenset({TransportMode.BUS})
_TAXI = frozenset({TransportMode.TAXI})

PROVIDERS: tuple[DirectoryProvider, ...] = (
    # --- Rail ------------------------------------------------------------------------------
    DirectoryProvider(
        id="uzbekistan-railways",
        display_name="Uzbekistan Railways",
        modes=_TRAIN,
        provider_type=ProviderType.RAIL_OPERATOR,
        official_website="https://railway.uz/en/",
        # The railway's ticket site is eticket.uzrailpass.uz: eticket.railway.uz pages forward there and
        # its home page timed out (HTTP 504) on 2026-11-30; railway.uz's own ticket link is broken.
        booking_url="https://eticket.uzrailpass.uz/en/home",
        booking_hosts=frozenset({"eticket.railway.uz", "eticket.uzrailpass.uz", "railway.uz"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Search Tickets",
        description=(
            "Check train schedules, current fares and available seats on the official railway website."
        ),
        attribution_text="JSC Oʻzbekiston temir yoʻllari (Uzbekistan Railways)",
        source_reference=(
            "railway.uz, eticket.uzrailpass.uz (title: O'zbekiston temir yo'llari, call centre 1005) and "
            "eticket.railway.uz/en/pages/schedule (forwards there), opened 2026-11-30."
        ),
        authorization_status=AuthorizationStatus.TO_REQUEST,
        access_contact="https://railway.uz/en/",
        notes=("eticket.uzrailpass.uz is the same operator's ticketing portal, not a separate provider.",),
    ),
    # --- Airlines --------------------------------------------------------------------------
    DirectoryProvider(
        id="uzbekistan-airways",
        display_name="Uzbekistan Airways",
        modes=_FLIGHT,
        provider_type=ProviderType.AIRLINE,
        official_website="https://www.uzairways.com/en",
        booking_url="https://booking.uzairways.com/",
        booking_hosts=frozenset({"booking.uzairways.com", "www.uzairways.com"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Search Flights",
        description="Domestic and international flights, booked on the airline's own website.",
        attribution_text="Uzbekistan Airways",
        source_reference="uzairways.com and booking.uzairways.com, opened 2026-11-30.",
        authorization_status=AuthorizationStatus.TO_REQUEST,
    ),
    DirectoryProvider(
        id="silk-avia",
        display_name="Silk Avia",
        modes=_FLIGHT,
        provider_type=ProviderType.AIRLINE,
        official_website="https://silk-avia.com/en/",
        booking_url="https://pss.silk-avia.com/ibe/reservation?lang=en",
        booking_hosts=frozenset({"pss.silk-avia.com", "silk-avia.com"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Search Flights",
        description="Regional airline focused on domestic routes, booked on its own reservation site.",
        attribution_text="Silk Avia",
        source_reference="silk-avia.com and pss.silk-avia.com, opened 2026-11-30.",
        authorization_status=AuthorizationStatus.TO_REQUEST,
    ),
    DirectoryProvider(
        id="centrum-air",
        display_name="Centrum Air",
        modes=_FLIGHT,
        provider_type=ProviderType.AIRLINE,
        official_website="https://centrum-air.com/en",
        booking_url="https://centrum-air.com/en",
        booking_hosts=frozenset({"centrum-air.com"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Search Flights",
        description="Airline based in Tashkent; tickets are sold on its own website.",
        attribution_text="Centrum Air",
        source_reference="centrum-air.com, /en/for-agencies and ndc.centrum-air.com, opened 2026-11-30.",
        authorization_status=AuthorizationStatus.TO_REQUEST,
        access_contact=(
            "https://centrum-air.com/en/for-agencies (NDC agency programme; agent@centrum-air.com)"
        ),
        notes=(
            "Ask for metasearch (NDC shopping) access only: T-Port must not issue tickets or take payment.",
        ),
    ),
    DirectoryProvider(
        id="qanot-sharq",
        display_name="Qanot Sharq",
        modes=_FLIGHT,
        provider_type=ProviderType.AIRLINE,
        official_website="https://qanotsharq.com/en",
        booking_url="https://qanotsharq.com/en",
        booking_hosts=frozenset({"qanotsharq.com", "www.qanotsharq.com"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Search Flights",
        description=(
            "Regular scheduled flights on the airline's website. Charter flights may not be bookable there."
        ),
        attribution_text="Qanot Sharq",
        source_reference="qanotsharq.com and qanotsharq.com/en/faq, opened 2026-11-30.",
        authorization_status=AuthorizationStatus.TO_REQUEST,
    ),
    DirectoryProvider(
        id="air-samarkand",
        display_name="Air Samarkand",
        modes=_FLIGHT,
        provider_type=ProviderType.AIRLINE,
        official_website="https://airsamarkand.com/",
        booking_url=None,
        integration_level=IntegrationLevel.DIRECTORY_ONLY,
        enabled=False,
        operational_status=OperationalStatus.UNREACHABLE,
        attribution_text="Air Samarkand",
        source_reference="airsamarkand.com and booking.airsamarkand.com: no response on 2026-11-24 or 11-30.",
        notes=("Kept disabled until the website, booking portal and operating status are verified.",),
    ),
    DirectoryProvider(
        id="skyscanner",
        display_name="Skyscanner",
        modes=_FLIGHT,
        provider_type=ProviderType.METASEARCH,
        official_website="https://www.skyscanner.net/",
        booking_url=None,
        integration_level=IntegrationLevel.DIRECTORY_ONLY,
        enabled=False,
        operational_status=OperationalStatus.BLOCKED_AUTOMATED_CHECKS,
        attribution_text="Powered by Skyscanner",
        source_reference=(
            "partners.skyscanner.net/product/travel-api and developers.skyscanner.net, opened 2026-11-30; "
            "the public site shows automated checks a CAPTCHA, which T-Port does not bypass."
        ),
        authorization_status=AuthorizationStatus.TO_REQUEST,
        access_contact="https://www.partners.skyscanner.net/product/travel-api",
        route_option=False,
        notes=(
            (
                "Integrate only after approved partner access, "
                "with Skyscanner's attribution and its booking links."
            ),
            "Results from agents are not airline-direct offers unless the agent is the airline.",
        ),
    ),
    # --- Buses -----------------------------------------------------------------------------
    DirectoryProvider(
        id="avtoticket",
        display_name="AvtoTicket",
        modes=_BUS,
        provider_type=ProviderType.BUS_TICKETING,
        official_website="https://avtoticket.uz/",
        booking_url="https://avtoticket.uz/",
        booking_hosts=frozenset({"avtoticket.uz"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Check Bus Tickets",
        description="Intercity bus tickets sold online for Uzbek bus stations.",
        attribution_text="AvtoTicket",
        source_reference="avtoticket.uz (page title: bus station ticket sales), opened 2026-11-30.",
        authorization_status=AuthorizationStatus.TO_REQUEST,
        access_contact="Digital Transport Center (info.dtransport@mintrans.uz)",
    ),
    DirectoryProvider(
        id="uzbus",
        display_name="UzBUS",
        modes=_BUS,
        provider_type=ProviderType.BUS_TICKETING,
        official_website="https://play.google.com/store/apps/details?id=uz.dtc.autoTicketClientMobile",
        booking_url="https://play.google.com/store/apps/details?id=uz.dtc.autoTicketClientMobile",
        application_url="https://play.google.com/store/apps/details?id=uz.dtc.autoTicketClientMobile",
        booking_hosts=frozenset({"play.google.com"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Get the UzBUS app",
        description="The Digital Transport Center's bus ticket app (Android).",
        attribution_text="UzBUS (Digital Transport Center)",
        source_reference="Google Play listing uz.dtc.autoTicketClientMobile, opened 2026-11-30.",
        access_contact="info.dtransport@mintrans.uz",
        notes=("Opens the store listing only: no custom app URL schemes are used.",),
    ),
    DirectoryProvider(
        id="tashkent-bus-station",
        display_name="Tashkent Bus Station",
        modes=_BUS,
        provider_type=ProviderType.BUS_STATION,
        official_website="https://avtovokzal.uz/",
        integration_level=IntegrationLevel.DIRECTORY_ONLY,
        enabled=False,
        operational_status=OperationalStatus.REACHABLE,
        attribution_text="Toshkent Avtovokzali",
        source_reference="avtovokzal.uz (page title: Toshkent Avtovokzali), opened 2026-11-30.",
        notes=("Ownership and booking functionality not yet verified; kept as information only.",),
    ),
    DirectoryProvider(
        id="atto",
        display_name="ATTO",
        modes=frozenset({TransportMode.BUS, TransportMode.TRAIN}),
        provider_type=ProviderType.MULTIMODAL_APP,
        official_website="https://atto.uz/en",
        booking_url="https://atto.uz/en",
        booking_hosts=frozenset({"atto.uz"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        description="Transport card and app for paying several kinds of transport.",
        attribution_text="ATTO",
        source_reference="atto.uz/en, opened 2026-11-30.",
        route_option=False,  # its rail and bus tickets are the same inventory as the operators'
        notes=("Not shown as a separate route option, so rail and bus inventory is not duplicated.",),
    ),
    # --- Taxis and shared rides -------------------------------------------------------------
    DirectoryProvider(
        id="yandex-go",
        display_name="Yandex Go",
        modes=_TAXI,
        provider_type=ProviderType.TAXI,
        official_website="https://go.yandex/ru_uz/",
        booking_url="https://go.yandex/ru_uz/",
        booking_hosts=frozenset({"go.yandex"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Open Taxi Service",
        description=(
            "Taxi ordering in Uzbek cities. Intercity trips and fares are shown only in the Yandex Go app."
        ),
        attribution_text="Yandex Go",
        source_reference=(
            "go.yandex/ru_uz and yandex.com/support/taxi-distr (deep-link docs), opened 2026-11-30."
        ),
        authorization_status=AuthorizationStatus.TO_REQUEST,
        access_contact="https://yandex.com/support/taxi-distr/en/",
        notes=("Route deep links need partner terms (tracking id); not enabled until agreed.",),
    ),
    DirectoryProvider(
        id="indrive",
        display_name="inDrive City to City",
        modes=_TAXI,
        provider_type=ProviderType.SHARED_RIDE,
        official_website="https://indrive.com/",
        booking_url="https://indrive.com/intercity-rides",  # intercity.indrive.com forwards here
        booking_hosts=frozenset({"intercity.indrive.com", "indrive.com"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Open Taxi Service",
        description=(
            "Intercity rides where drivers respond to your request. A request is not a confirmed ride."
        ),
        attribution_text="inDrive",
        source_reference="indrive.com/intercity-rides (intercity.indrive.com forwards), opened 2026-11-30.",
    ),
    DirectoryProvider(
        id="rideuz",
        display_name="RideUz",
        modes=_TAXI,
        provider_type=ProviderType.SHARED_RIDE,
        official_website="https://rideuz.app/en/",
        booking_url="https://rideuz.app/en/",
        booking_hosts=frozenset({"rideuz.app"}),
        integration_level=IntegrationLevel.PUBLIC_REDIRECT,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        action_label="Continue to Provider",
        description="Intercity rides app in Uzbekistan. A requested ride is not a confirmed booking.",
        attribution_text="RideUz",
        source_reference="rideuz.app/en (intercity rides and parcel delivery app), opened 2026-11-30.",
        access_contact="info@rideuz.app",
    ),
    # --- Government and open data (information only) ----------------------------------------
    DirectoryProvider(
        id="uztrans",
        display_name="UZTRANS",
        modes=frozenset(TransportMode),
        provider_type=ProviderType.GOVERNMENT,
        official_website="https://uztrans.uz/en",
        integration_level=IntegrationLevel.DIRECTORY_ONLY,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        attribution_text="UZTRANS",
        source_reference="uztrans.uz/en, opened 2026-11-30.",
        description="Official transport information and service discovery. Not a ticketing service.",
        route_option=False,
    ),
    DirectoryProvider(
        id="mintrans",
        display_name="Ministry of Transport of Uzbekistan",
        modes=frozenset(TransportMode),
        provider_type=ProviderType.GOVERNMENT,
        official_website="https://gov.uz/en/mintrans",
        integration_level=IntegrationLevel.DIRECTORY_ONLY,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        attribution_text="Ministry of Transport of the Republic of Uzbekistan",
        source_reference="gov.uz/en/mintrans, opened 2026-11-30.",
        access_contact="https://gov.uz/en/mintrans/contacts (info@mintrans.uz)",
        route_option=False,
    ),
    DirectoryProvider(
        id="dtransport",
        display_name="Digital Transport Center",
        modes=_BUS,
        provider_type=ProviderType.GOVERNMENT,
        official_website="https://www.dtransport.uz/",
        integration_level=IntegrationLevel.DIRECTORY_ONLY,
        enabled=False,
        operational_status=OperationalStatus.UNREACHABLE,
        attribution_text="Digital Transport Center",
        source_reference="dtransport.uz did not respond on 2026-11-24 or 2026-11-30.",
        access_contact="info.dtransport@mintrans.uz",
        route_option=False,
        notes=("Candidate source of authorised intercity bus data.",),
    ),
    DirectoryProvider(
        id="data-egov",
        display_name="Uzbekistan Open Data Portal",
        modes=frozenset(TransportMode),
        provider_type=ProviderType.OPEN_DATA,
        official_website="https://data.egov.uz/",
        integration_level=IntegrationLevel.DIRECTORY_ONLY,
        enabled=True,
        operational_status=OperationalStatus.REACHABLE,
        attribution_text="data.egov.uz",
        source_reference="data.egov.uz, opened 2026-11-30.",
        description=(
            "Licensed datasets (stations, infrastructure, regions); each dataset's licence must be checked."
        ),
        route_option=False,
    ),
)

_BY_ID = {p.id: p for p in PROVIDERS}


def get_provider(provider_id: str) -> DirectoryProvider | None:
    return _BY_ID.get(provider_id)


def booking_target(p: DirectoryProvider) -> str | None:
    """The provider's public booking URL, only if it passes the redirect allow-list."""
    return validate_booking_url(p.booking_url, p.booking_hosts)


def route_options(modes: frozenset[TransportMode]) -> list[DirectoryProvider]:
    """Providers to show as "search directly" options for a route, in mode order.

    Empty ``modes`` means every mode. Only enabled, redirect-capable providers marked as route
    options are returned. Their route coverage is not confirmed, so callers must say so.
    """
    wanted = modes or frozenset(TransportMode)
    order = [TransportMode.TRAIN, TransportMode.FLIGHT, TransportMode.BUS, TransportMode.TAXI]
    picked = [p for p in PROVIDERS if p.route_option and p.can_redirect and p.modes & wanted]
    return sorted(picked, key=lambda p: min(order.index(m) for m in p.modes & wanted))
