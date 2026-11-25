"""T-AI's day-by-day plan and cost breakdown in API form (AI-06/07).

Built by ``app.ai.itinerary`` and ``app.ai.budget``; this module only localizes labels (en, uz, ru)
and picks the fare the budget may use (real fares only, never demo).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from app.ai.budget import Budget, Fare, build_budget
from app.ai.itinerary import Itinerary, Stop, build_itinerary, intro_in, translated
from app.ai.messages import (
    BUDGET_LINE,
    BUDGET_REASON,
    BUDGET_UNIT,
    DAY_KIND,
    INTEREST,
    UNIT_WORD,
    money,
    pick,
    say,
)
from app.ai.trip import TripDetails
from app.data.regions import Region
from app.domain.models import PriceType, TransportMode


class StopOut(BaseModel):
    slug: str
    name: str
    category: str = Field(description="heritage, culture or outdoors (the guide's categories).")
    text: str = Field(description="The guide's text, in Uzbek when replying in Uzbek (translated).")
    source: str = Field(description="Where the guide's text comes from.")
    location: str | None
    outing: bool = Field(description="The guide describes it as a separate excursion.")
    explore_url: str
    language: str = Field(description="Language of name, text and location: en, or uz (translated).")

    @classmethod
    def of(cls, s: Stop, region_id: str, lang: str = "en") -> StopOut:
        uz = translated(region_id, s.slug, lang)
        return cls(
            slug=s.slug,
            name=uz["name"] if uz else s.name,
            category=s.category,
            text=uz["text"] if uz and s.text else s.text,
            source=s.source,
            location=(uz.get("location") if uz else None) or s.location,
            outing=s.outing,
            explore_url=f"/explore/{region_id}",
            language="uz" if uz else "en",
        )


class PlanDayOut(BaseModel):
    number: int
    date: date | None
    kind: str = Field(description="route (the guide's own route), guide, outing or free.")
    label: str
    options: bool = Field(description="True: the stops are alternatives; pick one.")
    stops: list[StopOut]


class ItineraryOut(BaseModel):
    region_id: str
    region: str
    basis: str = Field(description="owner_route or guide. Never generated text.")
    intro: str
    days: list[PlanDayOut]
    more: list[StopOut] = Field(description="Guide places that did not fit into the days.")
    notes: list[str]

    @classmethod
    def of(cls, it: Itinerary, region: Region, lang: str) -> ItineraryOut:
        name = region_name(region, lang)
        notes = []
        for key in it.notes:
            notes.append(say(f"n_{key}", lang, region=name))
        if it.interests_unmatched:
            words = ", ".join(pick(INTEREST, i, lang) for i in it.interests_unmatched)
            notes.append(say("n_interests_unmatched", lang, interests=words))
        if lang != "en":
            notes.append(say("n_text_en", lang))
        return cls(
            region_id=it.region_id,
            region=name,
            basis=it.basis,
            intro=intro_in(it.region_id, lang) or it.intro,
            days=[
                PlanDayOut(
                    number=d.number,
                    date=d.date,
                    kind=d.kind,
                    label=pick(DAY_KIND, "options" if d.options else d.kind, lang),
                    options=d.options,
                    stops=[StopOut.of(s, it.region_id, lang) for s in d.stops],
                )
                for d in it.days
            ],
            more=[StopOut.of(s, it.region_id, lang) for s in it.more],
            notes=notes,
        )


class BudgetLineOut(BaseModel):
    category: str
    label: str
    status: str = Field(description="counted, range (shown, not added), excluded or unknown.")
    amount: Decimal | None
    currency: str | None
    detail: str = Field(description="How the amount is made up, or why it is unknown.")


class MoneyOut(BaseModel):
    amount: Decimal
    currency: str
    text: str

    @classmethod
    def of(cls, amount: Decimal, currency: str) -> MoneyOut:
        return cls(amount=amount, currency=currency, text=money(amount, currency))


class BudgetOut(BaseModel):
    """Known costs only; currencies are never converted."""

    lines: list[BudgetLineOut]
    totals: list[MoneyOut] = Field(description="Known costs, one entry per currency.")
    budget: MoneyOut | None
    remaining: MoneyOut | None = Field(description="Budget minus known costs (same currency only).")
    notes: list[str]

    @classmethod
    def of(cls, b: Budget, lang: str) -> BudgetOut:
        lines = []
        for line in b.lines:
            if line.status == "counted":
                unit = line.unit or "ticket"
                detail = BUDGET_UNIT[unit].get(lang) or BUDGET_UNIT[unit]["en"]
                detail = detail.format(price=money(line.unit_price, line.currency), count=line.count)
            elif line.status == "range":
                detail = (BUDGET_UNIT["range"].get(lang) or BUDGET_UNIT["range"]["en"]).format(
                    low=money(line.unit_price, line.currency),
                    high=money(line.unit_max, line.currency) if line.unit_max is not None else "?",
                )
                detail += " · " + pick(BUDGET_REASON, "estimate", lang)
            else:
                detail = pick(BUDGET_REASON, line.reason or "not_in_data", lang)
                if line.unit_price is not None and line.currency:
                    rate = (BUDGET_UNIT["rate"].get(lang) or BUDGET_UNIT["rate"]["en"]).format(
                        price=money(line.unit_price, line.currency),
                        unit=pick(UNIT_WORD, (line.unit or "ticket").split("_")[0], lang),
                    )
                    detail = f"{rate} · {detail}"
            lines.append(
                BudgetLineOut(
                    category=line.category,
                    label=pick(BUDGET_LINE, line.category, lang),
                    status=line.status,
                    amount=line.amount,
                    currency=line.currency,
                    detail=detail,
                )
            )
        notes = [say(f"b_{n}", lang) for n in b.notes]
        remaining = None
        if b.remaining is not None and b.budget_currency:
            remaining = MoneyOut.of(b.remaining, b.budget_currency)
        return cls(
            lines=lines,
            totals=[MoneyOut.of(v, c) for c, v in b.totals.items()],
            budget=MoneyOut.of(b.budget_amount, b.budget_currency)
            if b.budget_amount is not None and b.budget_currency
            else None,
            remaining=remaining,
            notes=notes,
        )


def region_name(region: Region, lang: str) -> str:
    return {"uz": region.name_uz, "ru": region.name_ru}.get(lang, region.name_en)


def cheapest_real_fare(search_result) -> Fare | None:
    """The cheapest non-demo fare in the results (in the top result's currency; never converted)."""
    real = [
        j
        for j in (search_result.journeys if search_result else [])
        if not j.is_demo and j.price_type != PriceType.DEMO and j.price is not None
    ]
    if not real:
        return None
    currency = real[0].currency
    j = min((j for j in real if j.currency == currency), key=lambda j: j.price)
    return Fare(
        price=j.price,
        price_max=j.price_max,
        currency=j.currency,
        estimate=j.is_price_estimate or j.price_type == PriceType.ESTIMATED,
        flight=TransportMode.FLIGHT in j.modes,
        price_type=j.price_type.value,
    )


def plan_for(
    trip: TripDetails,
    region: Region | None,
    days: int | None,
    lang: str,
    with_travel: bool,
    start: date | None = None,
) -> ItineraryOut | None:
    if region is None or not days:
        return None
    it = build_itinerary(region.id, days, trip.interests, trip.start_date or start, with_travel=with_travel)
    return ItineraryOut.of(it, region, lang) if it else None


def budget_for(trip: TripDetails, fare: Fare | None, lang: str) -> BudgetOut | None:
    """Only when the user gave a budget or a price to count with; otherwise nothing to add up."""
    if trip.budget_amount is None and not trip.rates:
        return None
    return BudgetOut.of(build_budget(trip, fare), lang)
