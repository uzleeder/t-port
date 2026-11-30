"""Trip cost breakdown from known figures only (AI-07).

Exact ``Decimal`` arithmetic. A line has an amount only when every number behind it is known:

* transport there: the cheapest **real** fare in the search results (demo fares are never used),
  per ticket as the source lists it, times the stated number of adults (or people). A price range
  (e.g. taxi) is shown but not added; children's fares are not in T-Port's data, so they are
  listed as unknown rather than guessed;
* accommodation, food, other daily spending: only a rate the user stated ("hotel $50 a night"),
  times the stated nights or days (times travellers when the rate was per person);
* everything else (the return journey, entrance tickets, local transport) is listed as unknown.

Currencies are never converted. Totals are kept per currency, and "remaining budget" is given
only when the budget and every known cost are in the same currency.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from app.ai.trip import Rate, TripDetails


@dataclass(frozen=True, slots=True)
class Fare:
    """The cheapest real (non-demo) fare found for the outbound journey."""

    price: Decimal
    price_max: Decimal | None
    currency: str
    estimate: bool  # a range or estimate (e.g. taxi): shown, never added
    flight: bool
    price_type: str  # confirmed | indicative | estimated


@dataclass(frozen=True, slots=True)
class Line:
    # transport_out | children_tickets | transport_back | lodging | meals | daily | sights | local_transport
    category: str
    status: str  # "counted" | "range" | "excluded" | "unknown"
    amount: Decimal | None = None
    currency: str | None = None
    # What the amount is made of, for the explanation: unit price, unit, count, per_person, reason.
    unit_price: Decimal | None = None
    unit_max: Decimal | None = None
    unit: str | None = None  # "ticket", "night", "day"
    count: int | None = None
    reason: str | None = None  # why unknown/excluded: no_fare, no_rate, no_nights, no_days, not_in_data ...


@dataclass(frozen=True, slots=True)
class Budget:
    lines: tuple[Line, ...]
    totals: dict[str, Decimal]  # known costs per currency
    budget_amount: Decimal | None
    budget_currency: str | None
    remaining: Decimal | None  # budget - known costs, same currency only
    notes: tuple[str, ...] = field(default=())  # "mixed_currency", "per_traveller", "budget_excludes_flights"

    @property
    def unknown(self) -> tuple[str, ...]:
        return tuple(line.category for line in self.lines if line.status == "unknown")


def trip_nights(t: TripDetails) -> int | None:
    if t.nights is not None:
        return t.nights
    if t.start_date and t.end_date and t.end_date >= t.start_date:
        return (t.end_date - t.start_date).days
    if t.days:
        return max(t.days - 1, 0)
    return None


def trip_days(t: TripDetails) -> int | None:
    if t.days:
        return t.days
    if t.start_date and t.end_date and t.end_date >= t.start_date:
        return (t.end_date - t.start_date).days + 1
    if t.nights is not None:
        return t.nights + 1
    return None


def _rate_line(category: str, rate: Rate | None, units: int | None, travellers: int | None) -> Line:
    if rate is None:
        return Line(category, "unknown", reason="no_rate")
    unit = rate.per
    if units is None:
        return Line(category, "unknown", currency=rate.currency, unit_price=rate.amount, unit=unit,
                    reason="no_nights" if unit == "night" else "no_days")  # fmt: skip
    count = units
    if rate.per_person:
        if not travellers:
            return Line(category, "unknown", currency=rate.currency, unit_price=rate.amount, unit=unit,
                        reason="no_travellers")  # fmt: skip
        count = units * travellers
    return Line(
        category,
        "counted",
        amount=rate.amount * count,
        currency=rate.currency,
        unit_price=rate.amount,
        unit=f"{unit}_person" if rate.per_person else unit,
        count=count,
    )


def build_budget(t: TripDetails, fare: Fare | None) -> Budget:
    lines: list[Line] = []
    notes: list[str] = []
    # Tickets counted at the listed fare: stated adults, or stated people when there's no split.
    adults = t.adults or (t.people if t.adults is None and t.children is None else None)

    # Transport there.
    if fare is None:
        lines.append(Line("transport_out", "unknown", reason="no_fare"))
    elif fare.flight and "flights" in t.budget_excludes:
        lines.append(Line("transport_out", "excluded", currency=fare.currency, unit_price=fare.price,
                          unit="ticket", reason="budget_excludes_flights"))  # fmt: skip
    elif fare.estimate:
        lines.append(Line("transport_out", "range", currency=fare.currency, unit_price=fare.price,
                          unit_max=fare.price_max, unit="ticket", reason="estimate"))  # fmt: skip
    else:
        count = adults or 1
        if not adults:
            notes.append("per_traveller")
        lines.append(
            Line("transport_out", "counted", amount=fare.price * count, currency=fare.currency,
                 unit_price=fare.price, unit="ticket", count=count)
        )  # fmt: skip
    if t.children:
        lines.append(Line("children_tickets", "unknown", count=t.children, reason="not_in_data"))
    lines.append(Line("transport_back", "unknown", reason="not_searched"))

    rates = {r.kind: r for r in t.rates}
    travellers = t.travellers
    lines.append(_rate_line("lodging", rates.get("lodging"), trip_nights(t), travellers))
    lines.append(_rate_line("meals", rates.get("meals"), trip_days(t), travellers))
    if "daily" in rates:
        lines.append(_rate_line("daily", rates["daily"], trip_days(t), travellers))
    lines.append(Line("sights", "unknown", reason="not_in_data"))
    lines.append(Line("local_transport", "unknown", reason="not_in_data"))

    totals: dict[str, Decimal] = {}
    for line in lines:
        if line.status == "counted" and line.amount is not None and line.currency:
            totals[line.currency] = totals.get(line.currency, Decimal(0)) + line.amount

    remaining = None
    if t.budget_amount is not None and t.budget_currency:
        if "flights" in t.budget_excludes:
            notes.append("budget_excludes_flights")
        if set(totals) - {t.budget_currency}:
            notes.append("mixed_currency")
        else:
            remaining = t.budget_amount - totals.get(t.budget_currency, Decimal(0))
    elif len(totals) > 1:
        notes.append("mixed_currency")
    return Budget(
        lines=tuple(lines),
        totals=totals,
        budget_amount=t.budget_amount,
        budget_currency=t.budget_currency,
        remaining=remaining,
        notes=tuple(notes),
    )
