"""Response models for the real provider directory, booking links and regions (Phase 4)."""

from __future__ import annotations

from datetime import date
from urllib.parse import urlsplit

from pydantic import BaseModel, Field

from app.data.regions import AIRPORTS, Airport, Region
from app.providers.directory import DirectoryProvider, booking_target
from app.services.provider_directory import ProviderOption


class DirectoryProviderOut(BaseModel):
    id: str
    display_name: str
    transport_modes: list[str]
    provider_type: str
    official_website: str
    website_domain: str
    booking_url: str | None = Field(description="Validated public booking page or app link; null when none.")
    application_url: str | None
    action_label: str | None = Field(description="Button text; null when no booking action is offered.")
    description: str
    integration_level: int = Field(description="0 directory only … 4 authorised live offers.")
    integration_level_name: str
    enabled: bool
    operational_status: str
    authorization_status: str
    supported_countries: list[str]
    coverage_note: str
    attribution_text: str
    source_reference: str
    last_verified_at: date
    supports_live_prices: bool
    supports_schedules: bool
    supports_availability: bool
    supports_deep_links: bool
    notes: list[str]

    @classmethod
    def of(cls, p: DirectoryProvider) -> DirectoryProviderOut:
        url = booking_target(p) if p.can_redirect else None
        return cls(
            id=p.id,
            display_name=p.display_name,
            transport_modes=sorted(m.value for m in p.modes),
            provider_type=p.provider_type.value,
            official_website=p.official_website,
            website_domain=(urlsplit(p.official_website).hostname or "").removeprefix("www."),
            booking_url=url,
            application_url=p.application_url,
            action_label=p.action_label if url else None,
            description=p.description,
            integration_level=int(p.integration_level),
            integration_level_name=p.integration_level.name.lower(),
            enabled=p.enabled,
            operational_status=p.operational_status.value,
            authorization_status=p.authorization_status.value,
            supported_countries=sorted(p.supported_countries),
            coverage_note=p.coverage_note,
            attribution_text=p.attribution_text,
            source_reference=p.source_reference,
            last_verified_at=p.last_verified_at,
            supports_live_prices=p.supports_live_prices,
            supports_schedules=p.supports_schedules,
            supports_availability=p.supports_availability,
            supports_deep_links=p.supports_deep_links,
            notes=list(p.notes),
        )


class BookingLinkOut(BaseModel):
    provider_id: str
    provider_name: str
    url: str
    host: str
    action_label: str
    integration_level: int
    kind: str = Field(description="public_website or app_store: never a journey-specific booking.")
    note: str = "Prices, times and seats are shown on the provider's website. T-Port does not sell tickets."


class ProviderOptionOut(BaseModel):
    """A "search directly with the provider" card. Not a journey offer: no price, time or seats."""

    provider_id: str
    provider_name: str
    provider_type: str
    transport_modes: list[str]
    description: str
    action_label: str
    url: str
    website_domain: str
    integration_level: int
    data_status: str = Field(description="Always check_with_provider until live data is authorised.")
    coverage: str = Field(description="confirmed or not_confirmed for this route.")
    coverage_note: str

    @classmethod
    def of(cls, o: ProviderOption, lang: str = "en") -> ProviderOptionOut:
        """``lang``: uz or ru gives T-AI's translated texts (directory_i18n); names stay as they are."""
        from app.providers import directory_i18n as tr

        p = o.provider
        return cls(
            provider_id=p.id,
            provider_name=p.display_name,
            provider_type=p.provider_type.value,
            transport_modes=[m.value for m in o.modes],
            description=tr.description(p.id, p.description, lang),
            action_label=tr.action_label(p.action_label, lang),
            url=o.url,
            website_domain=(urlsplit(o.url).hostname or "").removeprefix("www."),
            integration_level=int(p.integration_level),
            data_status=o.data_status,
            coverage=o.coverage,
            coverage_note=tr.coverage_note(p.coverage_note, lang) if o.coverage != "confirmed" else "",
        )


class CoverageOut(BaseModel):
    verified_sources: int = Field(description="Authorised data sources that answered this search.")
    live_data: bool = Field(description="True only when an authorised live source returned fresh data.")
    demo_data: bool
    note: str


class AirportOut(BaseModel):
    iata: str
    name: str
    city: str
    location_id: str

    @classmethod
    def of(cls, a: Airport) -> AirportOut:
        return cls(iata=a.iata, name=a.name, city=a.city, location_id=a.location_id)


class RegionOut(BaseModel):
    id: str
    name: str
    names: dict[str, str]
    search_location_id: str
    airports: list[AirportOut]
    nearby_airports: list[AirportOut]
    access_note: str

    @classmethod
    def of(cls, r: Region) -> RegionOut:
        return cls(
            id=r.id,
            name=r.name_en,
            names={"en": r.name_en, "uz": r.name_uz, "ru": r.name_ru},
            search_location_id=r.search_location_id,
            airports=[AirportOut.of(a) for a in r.airports],
            nearby_airports=[AirportOut.of(AIRPORTS[c]) for c in r.nearest_airports],
            access_note=r.access_note,
        )


class RegionDetailOut(RegionOut):
    providers: list[ProviderOptionOut] = Field(
        description="Providers to check for journeys to this region. Coverage is not confirmed."
    )
    rail_note: str = "Check stations and timetables on the Uzbekistan Railways website."
