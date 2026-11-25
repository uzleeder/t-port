"""Conversation memory for T-AI (milestone AI-03).

The state lives in the browser, not on the server: T-AI returns it with every answer and the page
sends it back with the next message. Nothing about a trip is stored server-side, so one user's
plans can never reach another user, and clearing the chat clears the trip. Because the state comes
from the client, every value is re-validated on the way in (known place ids only, dates not in the
past, bounded numbers, fixed vocabularies).

A new message only changes what it states: "For three days" sets the trip length and keeps the
destination; "Reduce the budget to $300" changes only the budget.
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

from app.ai.intent import ModeName, RawIntent
from app.ai.trip import Rate, TripDetails
from app.data.gazetteer import get_abroad
from app.services.catalog import LocationCatalog

Interest = Literal["history", "kids", "food", "nature", "museums", "shopping"]
Stay = Literal["hotel", "central", "near_metro", "family_room"]
Pending = Literal["date", "origin", "destination", "trip_dates"]
Currency = Literal["UZS", "USD", "EUR", "RUB"]


class RateState(BaseModel):
    """A price the user stated (hotel per night, food per day ...), kept as stated."""

    kind: Literal["lodging", "meals", "daily"]
    amount: Decimal = Field(ge=0, le=Decimal("1e12"), max_digits=16, decimal_places=2)
    currency: Currency
    per: Literal["night", "day"]
    per_person: bool = False


_RESET = re.compile(
    r"\b(?:new trip|start over|start again|reset|forget (?:it|that|everything)|yangi (?:reja|sayohat|safar)|"
    r"boshidan|qaytadan boshla|новая поездка|заново|сначала|сбрось)\b",
    re.IGNORECASE,
)


class TripState(BaseModel):
    adults: int | None = Field(default=None, ge=0, le=30)
    people: int | None = Field(default=None, ge=1, le=60)
    children: int | None = Field(default=None, ge=0, le=30)
    child_ages: list[int] = Field(default_factory=list, max_length=15)
    family: bool = False
    days: int | None = Field(default=None, ge=1, le=90)
    nights: int | None = Field(default=None, ge=0, le=90)
    start_date: date | None = None
    end_date: date | None = None
    year_assumed: bool = False
    budget_amount: Decimal | None = Field(
        default=None, ge=0, le=Decimal("1e12"), max_digits=16, decimal_places=2
    )
    budget_currency: Currency | None = None
    budget_excludes: list[Literal["flights"]] = Field(default_factory=list, max_length=1)
    interests: list[Interest] = Field(default_factory=list, max_length=6)
    stay: list[Stay] = Field(default_factory=list, max_length=4)
    plan_requested: bool = False
    rates: list[RateState] = Field(default_factory=list, max_length=3)

    @classmethod
    def of(cls, t: TripDetails) -> TripState:
        return cls(
            adults=t.adults,
            people=t.people,
            children=t.children,
            child_ages=[a for a in t.child_ages if 0 <= a < 18],
            family=t.family,
            days=t.days if t.days and t.days <= 90 else None,
            nights=t.nights if t.nights is not None and t.nights <= 90 else None,
            start_date=t.start_date,
            end_date=t.end_date,
            year_assumed=t.year_assumed,
            budget_amount=t.budget_amount,
            budget_currency=t.budget_currency,
            budget_excludes=list(t.budget_excludes),
            interests=list(t.interests),
            stay=list(t.stay),
            plan_requested=t.plan_requested,
            rates=[
                RateState(
                    kind=r.kind, amount=r.amount, currency=r.currency, per=r.per, per_person=r.per_person
                )
                for r in t.rates
                if r.amount <= Decimal("1e12")
            ],
        )

    def details(self) -> TripDetails:
        return TripDetails(
            adults=self.adults,
            people=self.people,
            children=self.children,
            child_ages=tuple(self.child_ages),
            family=self.family,
            days=self.days,
            nights=self.nights,
            start_date=self.start_date,
            end_date=self.end_date,
            year_assumed=self.year_assumed,
            budget_amount=self.budget_amount,
            budget_currency=self.budget_currency,
            budget_excludes=tuple(self.budget_excludes),
            interests=tuple(self.interests),
            stay=tuple(self.stay),
            plan_requested=self.plan_requested,
            rates=tuple(Rate(r.kind, r.amount, r.currency, r.per, r.per_person) for r in self.rates),
        )


class ConversationState(BaseModel):
    """Sent back by the page with each message; re-validated by ``sanitize`` before use."""

    origin_id: str | None = Field(default=None, max_length=64)
    destination_id: str | None = Field(default=None, max_length=64)
    travel_date: date | None = None
    modes: list[ModeName] = Field(default_factory=list, max_length=4)
    trip: TripState = Field(default_factory=TripState)
    pending: Pending | None = Field(default=None, description="What T-AI asked last, if anything.")
    turns: int = Field(default=0, ge=0, le=1000)
    # Places outside Uzbekistan (app/data/gazetteer.py ids): recognised, not searchable.
    abroad_origin_id: str | None = Field(default=None, max_length=64)
    abroad_destination_id: str | None = Field(default=None, max_length=64)


def sanitize(state: ConversationState | None, catalog: LocationCatalog, today: date) -> ConversationState:
    """Drop anything the server would not have produced itself (unknown places, past dates)."""
    if state is None:
        return ConversationState()
    s = state.model_copy(deep=True)
    if s.origin_id and catalog.get(s.origin_id) is None:
        s.origin_id = None
    if s.destination_id and catalog.get(s.destination_id) is None:
        s.destination_id = None
    if s.travel_date and s.travel_date < today:
        s.travel_date = None
    if s.abroad_origin_id and get_abroad(s.abroad_origin_id) is None:
        s.abroad_origin_id = None
    if s.abroad_destination_id and get_abroad(s.abroad_destination_id) is None:
        s.abroad_destination_id = None
    if s.trip.start_date and s.trip.start_date < today:
        s.trip.start_date = s.trip.end_date = None
    if s.trip.end_date and s.trip.start_date and s.trip.end_date < s.trip.start_date:
        s.trip.end_date = None
    return s


def wants_reset(text: str) -> bool:
    return bool(_RESET.search(text))


_FROM_MARKER = re.compile(r"\b(?:from|из|от)\b|\w+(?:dan|tan)\b", re.IGNORECASE)


def merge(
    state: ConversationState, raw: RawIntent, trip_new: TripDetails, text: str = ""
) -> tuple[RawIntent, ConversationState]:
    """Combine what is known with what the new message says. Returns (raw for validation, state)."""
    origin, destination = raw.origin_id, raw.destination_id
    if origin and not destination and state.pending != "origin" and not _FROM_MARKER.search(text):
        origin, destination = None, origin  # "I want to visit Samarkand": a lone place is where you go
    # An answer to "Where will you be starting from?" naming one place fills that slot.
    if state.pending == "origin" and origin is None and destination and state.destination_id:
        origin, destination = destination, None
    origin = origin or state.origin_id
    destination = destination or state.destination_id

    trip = state.trip.details().merged_with(trip_new)
    # A stated date range wins over the parser's single-date reading of the same words.
    travel_date = trip_new.start_date.isoformat() if trip_new.start_date else raw.travel_date
    if travel_date is None and state.travel_date:
        travel_date = state.travel_date.isoformat()
    if travel_date is None and trip.start_date:
        travel_date = trip.start_date.isoformat()

    raw_modes = list(raw.modes)
    if "flights" in trip_new.budget_excludes and raw_modes == ["flight"]:
        raw_modes = []  # "budget excluding flights" names flights; it doesn't ask to fly
    modes = raw_modes if (raw_modes or raw.excluded_modes) else list(state.modes)
    updates: dict = {
        "origin_id": origin,
        "destination_id": destination,
        "travel_date": travel_date,
        "modes": modes,
    }
    if trip.is_trip and destination:
        # Hotel wishes in a trip are recorded in the trip summary, not refused as off-topic.
        updates["unsupported_reason"] = None
    if trip.is_trip:
        # A trip budget (often in dollars, often excluding flights) is not a fare limit for the
        # transport search, and T-Port never converts currencies: keep it in the trip only.
        updates.update(budget_amount=None, budget_currency=None, max_price_uzs=None)
    merged = raw.model_copy(update=updates)

    new_state = ConversationState(
        origin_id=origin,
        destination_id=destination,
        travel_date=date.fromisoformat(travel_date) if travel_date else None,
        modes=[m for m in modes],
        trip=TripState.of(trip),
        pending=None,
        turns=state.turns + 1,
        # Naming a place in Uzbekistan replaces a remembered place abroad in the same slot.
        abroad_origin_id=None if raw.origin_id else state.abroad_origin_id,
        abroad_destination_id=None if raw.destination_id else state.abroad_destination_id,
    )
    return merged, new_state
