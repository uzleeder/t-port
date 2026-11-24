"""/api/v1 routes for the real provider directory, booking links and regions (Phase 4).

Booking links are resolved from the server's own provider directory only: the client names a
provider id, never a URL, so these endpoints cannot be used as an open redirect.
"""

from __future__ import annotations

from typing import Annotated
from urllib.parse import urlsplit

from fastapi import APIRouter, Path, Query
from fastapi.responses import RedirectResponse

from app.api.v1.provider_schemas import (
    BookingLinkOut,
    DirectoryProviderOut,
    ProviderOptionOut,
    RegionDetailOut,
    RegionOut,
)
from app.core.errors import AppError, NotFound
from app.data.regions import REGIONS, get_region
from app.domain.models import Location, TransportMode
from app.providers.directory import PROVIDERS, booking_target, get_provider
from app.services.provider_directory import ProviderOption, options_for_route

router = APIRouter(prefix="/api/v1")

_ID = Path(max_length=64, pattern=r"^[a-z0-9-]+$")


class ProviderNotBookable(AppError):
    status_code = 409
    code = "provider_not_bookable"


@router.get("/providers", response_model=list[DirectoryProviderOut], tags=["providers"])
def list_providers(
    mode: Annotated[TransportMode | None, Query(description="Only providers for this mode")] = None,
    include_disabled: Annotated[bool, Query(description="Also list disabled entries")] = False,
) -> list[DirectoryProviderOut]:
    return [
        DirectoryProviderOut.of(p)
        for p in PROVIDERS
        if (include_disabled or p.enabled) and (mode is None or mode in p.modes)
    ]


@router.get("/providers/{provider_id}", response_model=DirectoryProviderOut, tags=["providers"])
def provider_detail(provider_id: Annotated[str, _ID]) -> DirectoryProviderOut:
    p = get_provider(provider_id)
    if p is None:
        raise NotFound("Provider not found.")
    return DirectoryProviderOut.of(p)


@router.get("/providers/{provider_id}/booking-link", response_model=BookingLinkOut, tags=["providers"])
def booking_link(
    provider_id: Annotated[str, _ID],
    redirect: Annotated[bool, Query(description="Answer with a 303 redirect instead of JSON")] = False,
):
    p = get_provider(provider_id)
    if p is None:
        raise NotFound("Provider not found.")
    url = booking_target(p) if p.can_redirect else None
    if url is None:
        raise ProviderNotBookable(
            f"{p.display_name} has no booking link on T-Port right now.",
            details=[
                {"field": "provider_id", "message": "Provider disabled, unreachable or directory-only."}
            ],
        )
    host = urlsplit(url).hostname or ""
    if redirect:
        return RedirectResponse(url, status_code=303, headers={"Referrer-Policy": "no-referrer"})
    return BookingLinkOut(
        provider_id=p.id,
        provider_name=p.display_name,
        url=url,
        host=host,
        action_label=p.action_label,
        integration_level=int(p.integration_level),
        kind="app_store" if host == "play.google.com" else "public_website",
    )


@router.get("/regions", response_model=list[RegionOut], tags=["regions"])
def list_regions() -> list[RegionOut]:
    return [RegionOut.of(r) for r in REGIONS]


@router.get("/regions/{region_id}", response_model=RegionDetailOut, tags=["regions"])
def region_detail(region_id: Annotated[str, _ID]) -> RegionDetailOut:
    r = get_region(region_id)
    if r is None:
        raise NotFound("Region not found.")
    return RegionDetailOut(
        **RegionOut.of(r).model_dump(),
        providers=[ProviderOptionOut.of(o) for o in _all_mode_options()],
    )


def _all_mode_options() -> list[ProviderOption]:
    # Route coverage is unconfirmed for every provider, so the region's providers are simply the
    # redirect-capable route options for all modes (the same set a search would offer).
    anywhere = Location("_", "_", "UZ", "_", "Asia/Tashkent", None, None)
    return options_for_route(anywhere, anywhere, frozenset())
