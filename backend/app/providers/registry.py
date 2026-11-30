"""Provider registry: every data source T-Port may use, declared as a ProviderContract.

A provider can be enabled only when ``contract_problems`` returns nothing: real sources
need a named, verified, unexpired authorization that permits showing prices, plus a
documented data mapping. No live provider is registered because T-Port has no confirmed
data agreements yet (see docs/provider-integration-status.md). New REST sources start from
``app/providers/template``; its contract is intentionally rejected by the gate.
"""

from __future__ import annotations

from datetime import date

from app.providers.contracts import (
    ProviderContract,
    contract_problems,
)

# No provider has given T-Port timetable or fare data yet, so nothing is registered.
CONTRACTS: tuple[ProviderContract, ...] = ()


def adapter_factories(catalog, clock) -> dict:
    """Provider id -> zero-argument adapter constructor (used by imports, checks and the scheduler).

    Empty until a provider with a verified data agreement is connected."""
    return {}


def contract_for(provider_id: str) -> ProviderContract | None:
    return next((c for c in CONTRACTS if c.info.id == provider_id), None)


def enabled_contracts(today: date) -> list[ProviderContract]:
    return [c for c in CONTRACTS if not contract_problems(c, today)]
