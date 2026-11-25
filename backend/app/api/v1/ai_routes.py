"""POST /api/v1/ai/interpret — T-AI: natural-language request -> validated parameters -> real results,
plus what T-AI knows about the places mentioned (from the place-card pack, with sources)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field, field_validator

from app.ai.budget import trip_days
from app.ai.conversation import ConversationState
from app.ai.knowledge import Lang, Place, PlaceKnowledge
from app.ai.language import uz_out
from app.ai.messages import day, place_name, say
from app.ai.service import AssistantService, clarification, explain, query_string
from app.ai.trip import TripDetails, check_trip
from app.ai.understanding import Understanding
from app.api.deps import Principal, optional_principal
from app.api.v1.plan_schemas import (
    BudgetOut,
    ItineraryOut,
    budget_for,
    cheapest_real_fare,
    plan_for,
    region_name,
)
from app.api.v1.provider_schemas import ProviderOptionOut
from app.api.v1.schemas import SearchResponse
from app.core.errors import AppError, ValidationFailed
from app.data.gazetteer import COUNTRIES, get_abroad
from app.db.repositories import ActivityRepository
from app.db.session import transaction
from app.domain.models import TransportMode
from app.providers.directory import booking_target, route_options
from app.services.provider_directory import ProviderOption, region_of

router = APIRouter(prefix="/api/v1")


class InterpretRequest(BaseModel):
    text: str = Field(
        min_length=1, max_length=2000, examples=["Cheapest way from Tashkent to Samarkand tomorrow"]
    )

    @field_validator("text")
    @classmethod
    def _strip(cls, v: str) -> str:
        v = " ".join(v.split())
        if not v:
            raise ValueError("Enter a request.")
        return v

    context: ConversationState | None = Field(
        default=None, description="The `state` from T-AI's previous answer; omit to start fresh."
    )
    ui_language: Literal["en", "uz", "ru"] | None = Field(
        default=None,
        description="The page's language. Used for the reply only when the message itself shows no "
        "language (e.g. just a place name); a message in English, Uzbek or Russian is answered in kind.",
    )


class IntentOut(BaseModel):
    origin_id: str | None
    destination_id: str | None
    travel_date: date | None
    modes: list[str] = Field(description="Empty = all modes.")
    budget_preference: str
    max_price: Decimal | None
    time_preference: str
    sort: str
    depart_after: str | None
    depart_before: str | None
    arrive_before: str | None = None
    max_transfers: int = 1
    transfer_preference: str = "any"
    prefer_modes: list[str] = Field(default_factory=list, description="Ranking preference only.")
    compare_modes: bool = False


class CorrectionOut(BaseModel):
    original: str
    corrected: str
    location_id: str
    confidence: float = Field(description="0..1 from the place matcher (not a probability).")
    action: str = Field(description="auto = applied and shown; suggest = asked first.")
    role: str | None = Field(description="origin or destination, from the Uzbek ending or a preposition.")


class UnderstandingOut(BaseModel):
    """What T-AI read: the user's text is kept unchanged; corrections are listed with confidence."""

    original: str
    normalized: str
    corrected: str = Field(description="The text T-AI interpreted (automatic corrections applied).")
    language: str = Field(description="uz-Latn, uz-Cyrl, ru, en or unknown.")
    language_confidence: float
    mixed_languages: list[str] = Field(default_factory=list)
    reply_language: str = Field(description="en, uz or ru.")
    corrections: list[CorrectionOut] = Field(default_factory=list)
    suggested_text: str | None = Field(
        default=None, description="Send this back as the request if the user confirms the suggestion."
    )
    ambiguous: list[dict] = Field(
        default_factory=list, description="[{word, candidates:[{id, name, replacement}]}]"
    )

    @classmethod
    def of(cls, u: Understanding, catalog) -> UnderstandingOut:
        def name(lid: str) -> str:
            loc = catalog.get(lid)
            return f"{loc.name} ({loc.region})" if loc else lid

        return cls(
            original=u.original,
            normalized=u.normalized,
            corrected=u.corrected,
            language=u.language.code,
            language_confidence=u.language.confidence,
            mixed_languages=list(u.language.others),
            reply_language=u.language.reply_language,
            corrections=[
                CorrectionOut(
                    original=c.original,
                    corrected=c.corrected,
                    location_id=c.location_id,
                    confidence=c.confidence,
                    action=c.action,
                    role=c.role,
                )
                for c in u.corrections
            ],
            suggested_text=u.suggested_text,
            ambiguous=[
                {"word": w, "candidates": [{"id": i, "name": name(i), "replacement": r} for i, r in ids]}
                for w, ids in u.ambiguous
            ],
        )


_CONFIRM = {
    "en": "Did you mean “{text}”?",
    "uz": "«{text}» demoqchimisiz?",
    "ru": "Вы имели в виду «{text}»?",
}
_WHICH = {
    "en": "By “{word}”, do you mean {options}?",
    "uz": "«{word}» deganda qaysi joyni nazarda tutyapsiz: {options}?",
    "ru": "«{word}» — это {options}?",
}
_OR = {"en": " or ", "uz": " yoki ", "ru": " или "}


def confirmation_question(u: Understanding, catalog) -> str:
    lang = u.language.reply_language
    if u.ambiguous:
        word, ids = u.ambiguous[0]
        names = [f"{loc.name} ({loc.region})" for i, _ in ids if (loc := catalog.get(i))]
        return _WHICH[lang].format(word=word, options=_OR[lang].join(names))
    return _CONFIRM[lang].format(text=u.suggested_text)


def abroad_ids(state) -> tuple[str | None, str | None]:
    return (state.abroad_origin_id, state.abroad_destination_id) if state else (None, None)


def _abroad_name(place_id: str | None, lang: str) -> str | None:
    place = get_abroad(place_id)
    if place is None:
        return None
    country = COUNTRIES[place.country].names
    return f"{place.name(lang)} ({country.get(lang) or country['en']})"


def abroad_options(lang: str = "en") -> list[ProviderOptionOut]:
    """Flight, rail and bus providers to check for a trip abroad (coverage never confirmed)."""
    modes = frozenset({TransportMode.FLIGHT, TransportMode.TRAIN, TransportMode.BUS})
    out = []
    for p in route_options(modes):
        url = booking_target(p)
        if url:
            served = tuple(m for m in TransportMode if m in p.modes and m in modes)
            out.append(ProviderOptionOut.of(ProviderOption(p, url, served, "not_confirmed"), lang))
    return out


# Never rewritten: the user's own words, ids, codes, links, search data and provider names.
_KEEP = {
    "understanding", "intent", "state", "search_query", "results", "engine", "assistant", "language",
    "disclaimer", "url", "source", "explore_url", "image", "sources", "website_domain", "provider_id",
    "provider_name", "provider_type", "data_status", "coverage", "slug", "key", "region_id", "city_id",
    "category", "kind", "status", "basis", "currency", "missing", "interests", "stay", "excludes",
}  # fmt: skip


def _letters(node, keep_places: bool):
    if isinstance(node, str):
        return uz_out(node)
    if isinstance(node, list):
        return [_letters(v, keep_places) for v in node]
    if isinstance(node, dict):
        return {
            k: v if k in _KEEP or (k == "places" and keep_places) else _letters(v, keep_places)
            for k, v in node.items()
        }
    return node


def in_uzbek_letters(out: InterpretResponse, reply: str) -> InterpretResponse:
    """Uzbek answers in the configured official alphabet (2027: Ö, Ğ, Ş, Ç). Place cards follow
    their own language (``out.language``); everything listed in ``_KEEP`` is left exactly as is."""
    if reply != "uz" and out.language != "uz":
        return out
    data = out.model_dump(mode="json")
    if reply == "uz":
        data = _letters(data, keep_places=out.language != "uz")
    else:
        data["places"] = _letters(data["places"], keep_places=False)
    return InterpretResponse.model_validate(data)


_PROBLEM_KEYS = {
    "The starting point isn't a city T-Port covers yet.": "p_origin_unknown",
    "The destination isn't a city T-Port covers yet.": "p_destination_unknown",
    "Origin and destination are the same place.": "p_same",
    "The travel date could not be understood.": "p_bad_date",
    "That date is in the past.": "p_past",
    "Every transport mode was excluded.": "p_all_excluded",
    "The latest departure time is before the earliest one.": "p_times",
}


def localized_problems(intent, lang: str, max_days: int) -> str:
    """The validation problems in the reply language (English text is the key)."""
    if intent.unsupported_reason:
        return intent.unsupported_reason
    out = []
    for p in intent.problems:
        if p in _PROBLEM_KEYS:
            out.append(say(_PROBLEM_KEYS[p], lang))
        elif p.startswith("Dates more than"):
            out.append(say("p_far", lang, days=max_days))
        elif p.startswith("Fares are listed in UZS"):
            cur = p.rsplit(" ", 1)[-1].rstrip(".")
            out.append(say("p_currency", lang, cur=cur))
        else:
            out.append(p)
    return " ".join(out)


class PlaceSourceOut(BaseModel):
    label: str
    url: str


class PlaceOut(BaseModel):
    """A place from T-AI's knowledge, in the language of the request. Text is quoted, not generated."""

    key: str
    region: str
    region_name: str
    kind: str
    name: str
    area: str
    category: str
    history: str
    see: str
    tip: str
    sources: list[PlaceSourceOut]
    image: str = Field(description="An artistic illustration, not a photo.")
    explore_url: str
    city_id: str = Field(description="Nearest city T-Port finds journeys to.")
    city_name: str

    @classmethod
    def of(cls, p: Place, lang: Lang, knowledge: PlaceKnowledge) -> PlaceOut:
        t = p.text[lang]
        return cls(
            key=p.key,
            region=p.region,
            region_name=knowledge.region_name(p.region, lang),
            kind=p.kind,
            name=t.name,
            area=t.area,
            category=t.category,
            history=t.history,
            see=t.see,
            tip=t.tip,
            sources=[PlaceSourceOut(label=label, url=url) for label, url in p.sources],
            image=p.image,
            explore_url=p.explore_url,
            city_id=p.city_id,
            city_name=p.city_name,
        )


class QuickReply(BaseModel):
    label: str
    text: str = Field(description="Send this as the next message (with the returned state).")


class TravellersOut(BaseModel):
    adults: int | None
    children: int | None
    child_ages: list[int]
    people: int | None = Field(description="Travellers given without the adult/child split.")
    family: bool


class TripBudgetOut(BaseModel):
    amount: Decimal
    currency: str = Field(description="As stated; T-Port never converts currencies.")
    excludes: list[str]


class TripOut(BaseModel):
    """What T-AI understood about the trip so far. Only stated values; nothing is filled in."""

    origin: str | None
    destination: str | None
    start_date: date | None
    end_date: date | None
    days: int | None
    nights: int | None
    calendar_days: int | None = Field(description="Counted from the dates, when both are given.")
    travellers: TravellersOut
    budget: TripBudgetOut | None
    interests: list[str]
    stay: list[str]
    plan_requested: bool
    notes: list[str] = Field(description="Facts worth stating, in the reply language.")
    missing: list[str] = Field(description="Still unknown: destination, origin, dates, travellers.")
    itinerary_available: bool = Field(
        default=False, description="True when the answer includes a day-by-day plan (`itinerary`)."
    )

    @classmethod
    def of(
        cls, t: TripDetails, intent, catalog, lang: str, today: date, abroad: tuple = (None, None)
    ) -> TripOut:
        notes = []
        for n in check_trip(t, today).notes:
            kind, *v = n.split(":")
            if kind == "span":
                notes.append(say("span", lang, span=v[0], nights=v[1]))
            elif kind == "year":
                notes.append(say("year", lang, year=v[0]))
            elif kind == "ages_partial":
                notes.append(say("ages_partial", lang))
        calendar = (t.end_date - t.start_date).days + 1 if t.start_date and t.end_date else None
        missing = [
            k
            for k, known in (
                ("destination", intent.destination_id or abroad[1]),
                ("origin", intent.origin_id or abroad[0]),
                ("dates", intent.travel_date or t.start_date or t.days),
                ("travellers", t.travellers or t.family is False),
            )
            if not known
        ]
        return cls(
            origin=place_name(catalog.get(intent.origin_id), lang)
            if intent.origin_id
            else _abroad_name(abroad[0], lang),
            destination=place_name(catalog.get(intent.destination_id), lang)
            if intent.destination_id
            else _abroad_name(abroad[1], lang),
            start_date=t.start_date or intent.travel_date,
            end_date=t.end_date,
            days=t.days,
            nights=t.nights if t.nights is not None else (calendar - 1 if calendar else None),
            calendar_days=calendar,
            travellers=TravellersOut(
                adults=t.adults,
                children=t.children,
                child_ages=list(t.child_ages),
                people=t.people,
                family=t.family,
            ),
            budget=TripBudgetOut(
                amount=t.budget_amount, currency=t.budget_currency, excludes=list(t.budget_excludes)
            )
            if t.budget_amount is not None and t.budget_currency
            else None,
            interests=list(t.interests),
            stay=list(t.stay),
            plan_requested=t.plan_requested,
            notes=notes,
            missing=missing,
        )


class InterpretResponse(BaseModel):
    assistant: str = "T-AI"
    language: str = Field(default="en", description="Language T-AI answered place questions in: en or uz.")
    engine: str = Field(description="'rules' (deterministic) or the LLM engine used.")
    fallback_used: bool
    intent: IntentOut
    needs_clarification: bool
    clarification: str | None
    search_query: str | None = Field(description="Query string for /search reproducing this request.")
    explanation: str | None = Field(description="Generated from returned data only.")
    results: SearchResponse | None
    answer: str | None = Field(default=None, description="T-AI's lead-in to the places below.")
    understanding: UnderstandingOut | None = None
    state: ConversationState | None = Field(
        default=None, description="Send back as `context` with the next message (conversation memory)."
    )
    trip: TripOut | None = None
    provider_options: list[ProviderOptionOut] = Field(
        default_factory=list,
        description="Providers to check directly (trips abroad). Not offers: no prices, times or seats.",
    )
    quick_replies: list[QuickReply] = Field(default_factory=list)
    itinerary: ItineraryOut | None = Field(
        default=None, description="Day-by-day plan from T-Port's regional guide (sourced places only)."
    )
    budget: BudgetOut | None = Field(
        default=None, description="Known costs only (real fares, stated prices); the rest is marked unknown."
    )
    places: list[PlaceOut] = Field(default_factory=list)
    disclaimer: str = (
        "T-AI only interprets your request. Prices, times and operators come from the listed data "
        "sources; place information comes from the sources listed with each place."
    )


@router.post("/ai/interpret", response_model=InterpretResponse, tags=["ai"])
async def interpret(
    body: InterpretRequest,
    request: Request,
    principal: Annotated[Principal | None, Depends(optional_principal)],
) -> InterpretResponse:
    settings = request.app.state.settings
    if len(body.text) > settings.ai_max_input_chars:
        raise ValidationFailed(
            f"Please keep requests under {settings.ai_max_input_chars} characters.",
            details=[{"field": "text", "message": "Too long."}],
        )
    assistant: AssistantService = request.app.state.assistant
    today = assistant.search.today()
    result = await assistant.interpret(body.text, today, body.context)
    await _record(request, principal, result, len(body.text))
    _record_metrics(request, result)

    intent = result.intent
    modes = sorted(m.value for m in intent.modes)
    intent_out = IntentOut(
        origin_id=intent.origin_id,
        destination_id=intent.destination_id,
        travel_date=intent.travel_date,
        modes=modes,
        budget_preference=intent.budget_preference,
        max_price=intent.max_price,
        time_preference=intent.time_preference,
        sort=intent.sort.value,
        depart_after=intent.depart_after.strftime("%H:%M") if intent.depart_after else None,
        depart_before=intent.depart_before.strftime("%H:%M") if intent.depart_before else None,
        arrive_before=intent.arrive_before.strftime("%H:%M") if intent.arrive_before else None,
        max_transfers=intent.max_transfers,
        transfer_preference=intent.transfer_preference,
        prefer_modes=sorted(m.value for m in intent.prefer_modes),
        compare_modes=intent.compare_modes,
    )
    knowledge = PlaceKnowledge.load()
    catalog = request.app.state.catalog
    understood = result.understanding
    text = understood.corrected if understood else body.text  # place names already corrected
    lang = knowledge.language(text)
    guess = understood.language if understood else None
    if (
        guess
        and body.ui_language in ("uz", "ru")
        and guess.code in ("en", "unknown")
        and guess.confidence <= 0.2
    ):
        # No language markers at all ("Samarqand", "3 kun?"): answer in the page's language.
        understood.language = replace(guess, code="uz-Latn" if body.ui_language == "uz" else "ru")
        if body.ui_language == "uz":
            lang = "uz"
    reply = understood.language.reply_language if understood else "en"
    mentioned = knowledge.find(text, catalog)
    trip = result.trip
    state = result.state

    plan: dict = {}  # itinerary / budget, once the trip is known well enough

    def respond(**kw) -> InterpretResponse:
        st = kw.pop("state", state)
        out = InterpretResponse(
            language=lang,
            engine=result.engine,
            fallback_used=result.outcome in ("fallback", "provider_error", "invalid_output"),
            intent=intent_out,
            understanding=UnderstandingOut.of(understood, catalog) if understood else None,
            state=st,
            trip=TripOut.of(trip, intent, catalog, reply, today, abroad_ids(st))
            if trip and (trip.is_trip or abroad_ids(st) != (None, None))
            else None,
            **{"search_query": None, "explanation": None, "results": None, **plan, **kw},
        )
        if out.itinerary and out.trip:
            out.trip.itinerary_available = True
        return in_uzbek_letters(out, reply)

    def ask(question: str, pending: str | None, replies: list[QuickReply] | None = None) -> InterpretResponse:
        st = state.model_copy(update={"pending": pending}) if state else state
        return respond(
            needs_clarification=True, clarification=question, state=st, quick_replies=replies or []
        )

    if result.reset:
        return ask(say("reset", reply), "destination")
    if understood and understood.needs_confirmation:
        # A medium-confidence correction or two equally likely places: ask before acting on it.
        return respond(
            needs_clarification=True,
            clarification=confirmation_question(understood, catalog),
            state=result.prior_state,
        )

    own = result.own_raw
    asks = knowledge.asks_about_places(text) or knowledge.names_place(text)
    trip_talk = bool(result.trip_new and result.trip_new.has_plan_details) or bool(
        understood and understood.unresolved
    )
    if (
        mentioned
        and asks
        and not trip_talk
        and not (own and own.origin_id and own.destination_id)
        and not intent.complete
    ):
        # A question about places: answer from the knowledge base; the trip in memory is unchanged.
        issue = intent.unsupported_reason or intent.problems
        return respond(
            needs_clarification=True,
            clarification=clarification(intent) if issue else knowledge.follow_up(lang),
            answer=knowledge.intro(mentioned, lang),
            places=[PlaceOut.of(p, lang, knowledge) for p in mentioned],
        )
    if understood and understood.abroad:
        dest = next((pid for pid, role in understood.abroad if role != "origin"), None)
        orig = next((pid for pid, role in understood.abroad if role == "origin"), None)
        state = state.model_copy(
            update={
                "abroad_destination_id": dest or state.abroad_destination_id,
                "abroad_origin_id": orig or state.abroad_origin_id,
                "destination_id": None if dest else state.destination_id,
                "origin_id": None if orig else state.origin_id,
            }
        )
    if understood and understood.unresolved and intent.destination_id is None:
        return ask(say("unknown_place", reply, place=understood.unresolved[0]), "destination")
    far_origin, far_dest = abroad_ids(state)
    if far_dest or far_origin:
        # A trip abroad: name it, say plainly there is no data, point to providers. Never invent.
        place = get_abroad(far_dest or far_origin)
        country = COUNTRIES[place.country].names.get(reply) or COUNTRIES[place.country].names["en"]
        return respond(
            needs_clarification=False,
            clarification=None,
            explanation=say("abroad", reply, place=place.name(reply), country=country),
            provider_options=abroad_options(reply),
        )

    check = check_trip(trip, today) if trip else None
    if check and check.conflict:
        kind, *nums = check.conflict.split(":")
        start = day(trip.start_date, reply, weekday=False) if trip.start_date else ""
        end = day(trip.end_date, reply, weekday=False) if trip.end_date else ""
        if kind == "days_vs_dates":
            return ask(
                say(kind, reply, start=start, end=end, days=nums[0], span=nums[1], nights=nums[2]),
                "trip_dates",
            )
        if kind == "nights_vs_dates":
            return ask(say(kind, reply, start=start, end=end, nights=nums[0], span=nums[1]), "trip_dates")
        return ask(say("end_before_start", reply), "trip_dates")

    # A day-by-day plan (sourced guide places) and known costs, shown with every answer from here on.
    destination = catalog.get(intent.destination_id) if intent.destination_id else None
    region = region_of(destination) if destination else None
    if trip and trip.is_trip:
        plan["itinerary"] = plan_for(
            trip, region, trip_days(trip), reply, with_travel=bool(intent.origin_id), start=intent.travel_date
        )
        plan["budget"] = budget_for(trip, None, reply)
    plan_lead = ""
    if plan.get("itinerary"):
        it = plan["itinerary"]
        key = "plan_lead_route" if it.basis == "owner_route" else "plan_lead"
        plan_lead = say(key, reply, days=len(it.days), region=region_name(region, reply)) + " "
    if plan.get("budget"):
        plan_lead += say("budget_lead", reply) + " "

    max_days = request.app.state.settings.search_max_days_ahead
    beyond = (
        trip
        and trip.is_trip
        and intent.problems
        and all(p.startswith("Dates more than") for p in intent.problems)
    )
    if beyond and intent.travel_date:
        # A trip months ahead: keep it, say plainly that transport can't be checked yet.
        when = day(intent.travel_date, reply, weekday=False)
        return respond(
            needs_clarification=False,
            clarification=None,
            explanation=plan_lead + say("trip_beyond_window", reply, days=max_days, date=when),
        )
    if intent.unsupported_reason or intent.problems:
        return ask(localized_problems(intent, reply, max_days), None)
    names = {
        "origin": place_name(catalog.get(intent.origin_id), reply) if intent.origin_id else "",
        "destination": place_name(catalog.get(intent.destination_id), reply) if intent.destination_id else "",
    }
    is_trip = bool(trip and trip.is_trip)
    if "destination" in intent.missing and "origin" in intent.missing and not is_trip:
        return ask(say("ask_route", reply), "destination")
    if "destination" in intent.missing:
        return ask(say("ask_destination", reply), "destination")
    has_dates = bool(intent.travel_date or (trip and (trip.start_date or trip.days)))
    if "origin" in intent.missing:
        if is_trip and not has_dates:
            return ask(say("ask_trip_dates", reply, **names), "trip_dates")
        return ask(say("ask_origin", reply), "origin")
    if "date" in intent.missing:
        replies = [
            QuickReply(label=say("today", reply), text=say("today_text", reply)),
            QuickReply(label=say("tomorrow", reply), text=say("tomorrow_text", reply)),
        ]
        if is_trip and not (trip and trip.days):
            return ask(say("ask_trip_dates", reply, **names), "trip_dates", replies)
        key = "ask_start" if is_trip else "ask_date"
        return ask(say(key, reply, **names), "date", replies)

    # Everything needed for the transport search is known.
    region = knowledge.region_of_location(intent.destination_id, catalog)
    trip_places = knowledge.in_region(region) if region else []
    extras = dict(
        answer=knowledge.intro(trip_places, lang, for_trip=True) if trip_places else None,
        places=[PlaceOut.of(p, lang, knowledge) for p in trip_places],
    )
    try:
        search_result = await assistant.run_search(intent)
    except AppError as exc:  # e.g. providers unavailable: say so plainly
        return respond(needs_clarification=False, clarification=None, explanation=exc.message, **extras)
    if is_trip and trip:
        plan["budget"] = budget_for(trip, cheapest_real_fare(search_result), reply)
    needs_days = is_trip and not (trip and trip_days(trip))
    lead = plan_lead or (say("plan_need_days", reply) + " " if needs_days else "")
    return respond(
        needs_clarification=False,
        clarification=None,
        search_query=query_string(intent),
        explanation=lead + explain(intent, search_result, reply),
        results=SearchResponse.of(search_result),
        **extras,
    )


def _record_metrics(request: Request, result) -> None:
    """Counters only (engine, outcome, tokens, latency); never the request text."""
    metrics = getattr(request.app.state, "metrics", None)
    if metrics is None:
        return
    metrics.inc("tport_ai_requests_total", engine=result.engine, outcome=result.outcome)
    metrics.inc("tport_ai_latency_seconds_sum", result.latency_ms / 1000, engine=result.engine)
    metrics.inc("tport_ai_latency_seconds_count", engine=result.engine)
    if result.error_code:
        metrics.inc("tport_ai_errors_total", code=result.error_code)
    if not result.intent.complete:
        metrics.inc("tport_ai_clarifications_total")
    for direction, tokens in (("input", result.input_tokens), ("output", result.output_tokens)):
        if tokens:
            metrics.inc("tport_ai_tokens_total", tokens, direction=direction, model=result.model or "")
    # Cost is only reported when the operator configures their contracted per-token prices.
    settings = request.app.state.settings
    in_price, out_price = settings.ai_input_usd_per_mtok, settings.ai_output_usd_per_mtok
    if in_price is not None and out_price is not None and (result.input_tokens or result.output_tokens):
        cost = ((result.input_tokens or 0) * in_price + (result.output_tokens or 0) * out_price) / 1_000_000
        metrics.inc("tport_ai_estimated_cost_usd_total", float(cost), model=result.model or "")


async def _record(request: Request, principal: Principal | None, result, input_chars: int) -> None:
    """AI request metadata (no prompt text). Failures never break the response."""

    def write() -> None:
        with transaction(request.app.state.session_factory) as db:
            ActivityRepository(db).record_ai_request(
                user_id=principal.user.id if principal else None,
                engine=result.engine,
                model=result.model,
                outcome=result.outcome,
                input_chars=input_chars,
                latency_ms=result.latency_ms,
                input_tokens=result.input_tokens,
                output_tokens=result.output_tokens,
                error_code=result.error_code,
                created_at=request.app.state.clock.now(),
            )

    try:
        await run_in_threadpool(write)
    except Exception:  # noqa: BLE001
        import logging

        logging.getLogger("tport.ai").warning("could not record AI request metadata")
