"""Journey assistant: interpret -> validate -> deterministic search -> grounded explanation.

The explanation is assembled from the search results by template, so every
number or name in it comes from provider data, never from a language model.
"""

from __future__ import annotations

import logging
import time as _time
from dataclasses import dataclass
from datetime import date

from app.ai import rules
from app.ai.conversation import ConversationState, merge, sanitize, wants_reset
from app.ai.intent import RawIntent, ValidatedIntent, validate_intent
from app.ai.llm import Interpreter, InterpreterError
from app.ai.messages import (
    _APPLIED,
    _CHANGES,
    _COMPARE,
    _DESC,
    _WHEN,
    _WHY,
    BASIS,
    MODE,
    PRICE_KIND,
    day,
    pick,
    place_name,
    say,
)
from app.ai.trip import TripDetails, extract_trip, without_prices
from app.ai.understanding import Understander, Understanding
from app.domain.models import Freshness, Journey, PriceType, TransportMode
from app.providers.directory import route_options
from app.services.catalog import LocationCatalog
from app.services.search import SearchQuery, SearchResult, SearchService

log = logging.getLogger("tport.ai")


@dataclass(slots=True)
class InterpretOutcome:
    raw: RawIntent
    intent: ValidatedIntent
    engine: str
    model: str | None
    outcome: str  # ok | fallback | invalid_output | provider_error | rejected
    error_code: str | None
    latency_ms: int
    input_tokens: int | None = None
    output_tokens: int | None = None
    understanding: Understanding | None = None  # original/normalised/corrected text, language
    # AI-03 conversation memory (all re-validated; nothing is stored server-side).
    own_raw: RawIntent | None = None  # what this message alone said
    prior_state: ConversationState | None = None
    state: ConversationState | None = None  # merged state to send back to the page
    trip: TripDetails | None = None
    trip_new: TripDetails | None = None  # trip details this message alone stated
    reset: bool = False


class AssistantService:
    def __init__(
        self,
        catalog: LocationCatalog,
        search: SearchService,
        *,
        llm: Interpreter | None,
        max_days_ahead: int,
        correction_auto: float = 0.84,
        correction_suggest: float = 0.72,
    ) -> None:
        self.catalog = catalog
        self.search = search
        self.llm = llm
        self.max_days_ahead = max_days_ahead
        self.understander = Understander(catalog, auto=correction_auto, suggest=correction_suggest)

    async def interpret(
        self, text: str, today: date, state: ConversationState | None = None
    ) -> InterpretOutcome:
        started = _time.perf_counter()
        engine, model, outcome, error = "rules", None, "ok", None
        tokens: tuple[int | None, int | None] = (None, None)
        raw: RawIntent | None = None
        # Language layer first: normalise, transliterate Uzbek Cyrillic, correct misspelled places.
        # The parser (or a local model) reads the corrected text; the original is kept unchanged.
        understanding = self.understander.prepare(text)
        text = understanding.corrected
        if self.llm is not None:
            try:
                result = await self.llm.interpret(text, today, self.catalog.search(None))
                raw, engine, model = result.intent, self.llm.engine, result.model
                tokens = (result.input_tokens, result.output_tokens)
            except InterpreterError as exc:
                error = exc.code
                outcome = "invalid_output" if exc.code == "invalid_output" else "provider_error"
                log.warning("LLM interpreter failed (%s); using rules", exc.code)
        if raw is None:
            raw = rules.parse(without_prices(text), self.catalog, today)
            if self.llm is not None:
                engine = "rules"
        reset = wants_reset(understanding.corrected)
        prior = ConversationState() if reset else sanitize(state, self.catalog, today)
        trip_new = extract_trip(understanding.corrected, today)
        own_raw = raw
        raw, merged_state = merge(prior, raw, trip_new, understanding.corrected)
        intent = validate_intent(raw, self.catalog, today, self.max_days_ahead)
        if self.llm is not None and engine == "rules" and outcome == "ok":
            outcome = "fallback"
        return InterpretOutcome(
            raw=raw,
            intent=intent,
            engine=engine,
            model=model,
            outcome="rejected" if intent.unsupported_reason else outcome,
            error_code=error,
            latency_ms=int((_time.perf_counter() - started) * 1000),
            input_tokens=tokens[0],
            output_tokens=tokens[1],
            understanding=understanding,
            own_raw=own_raw,
            prior_state=prior,
            state=merged_state,
            trip=merged_state.trip.details(),
            trip_new=trip_new,
            reset=reset,
        )

    async def run_search(self, intent: ValidatedIntent) -> SearchResult:
        assert intent.origin_id and intent.destination_id and intent.travel_date
        return await self.search.search(search_query_for(intent))


def search_query_for(intent: ValidatedIntent, page_size: int | None = None) -> SearchQuery:
    """The deterministic search an interpreted request maps to (also exposed as a query string)."""
    assert intent.origin_id and intent.destination_id and intent.travel_date
    return SearchQuery(
        origin_id=intent.origin_id,
        destination_id=intent.destination_id,
        travel_date=intent.travel_date,
        modes=intent.modes,
        sort=intent.sort,
        max_price=intent.max_price,
        depart_after=intent.depart_after,
        depart_before=intent.depart_before,
        arrive_before=intent.arrive_before,
        max_transfers=intent.max_transfers,
        prefer_modes=intent.prefer_modes,
        # Comparing modes needs more than the top five to find each mode's best option.
        page_size=page_size or (50 if intent.compare_modes else 5),
    )


def query_string(intent: ValidatedIntent) -> str:
    """Parameters for /search reproducing this request (no free text, only validated values)."""
    assert intent.origin_id and intent.destination_id and intent.travel_date
    qs = [
        f"origin={intent.origin_id}",
        f"destination={intent.destination_id}",
        f"date={intent.travel_date.isoformat()}",
    ]
    if intent.modes:
        qs.append(f"modes={','.join(sorted(m.value for m in intent.modes))}")
    if intent.sort.value != "recommended":
        qs.append(f"sort={intent.sort.value}")
    if intent.max_price is not None:
        qs.append(f"max_price={intent.max_price:f}")
    if intent.depart_after:
        qs.append(f"depart_after={intent.depart_after:%H:%M}")
    if intent.depart_before:
        qs.append(f"depart_before={intent.depart_before:%H:%M}")
    if intent.arrive_before:
        qs.append(f"arrive_before={intent.arrive_before:%H:%M}")
    if intent.max_transfers != 1:
        qs.append(f"max_transfers={intent.max_transfers}")
    if intent.prefer_modes:
        qs.append(f"prefer_modes={','.join(sorted(m.value for m in intent.prefer_modes))}")
    return "&".join(qs).replace(":", "%3A")


def clarification(intent: ValidatedIntent) -> str | None:
    if intent.unsupported_reason:
        return intent.unsupported_reason
    if intent.problems:
        return " ".join(intent.problems)
    if intent.missing == ["origin", "destination"]:
        return "Where are you travelling from, and where to? For example: “Tashkent to Bukhara on Friday”."
    if "origin" in intent.missing:
        return "Where will you be starting from?"
    if "destination" in intent.missing:
        return "Where would you like to go?"
    return None


_BASIS = {k: v["en"] for k, v in BASIS.items()}  # kept for callers that import it
_PRICE_TYPE = {PriceType(k): v["en"] for k, v in PRICE_KIND.items()}


def _money(j: Journey) -> str:
    if j.price_max and j.is_price_estimate:
        return f"{j.price:,.0f}–{j.price_max:,.0f} {j.currency}"
    return f"{j.price:,.0f} {j.currency}"


def _duration(minutes: int, lang: str = "en") -> str:
    h, m = minutes // 60, minutes % 60
    if lang == "uz":
        return f"{h} soat {m:02d} daqiqa"
    if lang == "ru":
        return f"{h} ч {m:02d} мин"
    return f"{h}h {m:02d}m"


def _local(dt, tz_name: str) -> str:
    return dt.astimezone(_tz(tz_name)).strftime("%H:%M")


def _describe(j: Journey, result: SearchResult, lang: str = "en") -> str:
    first = j.legs[0].departure
    modes = " + ".join(pick(MODE, m.value, lang) for m in j.modes)
    operators = ", ".join(dict.fromkeys(leg.departure.operator_name for leg in j.legs))
    when = (
        pick(_WHEN, "dep", lang).format(t=_local(first.departure_utc, result.origin.timezone))
        if first.departure_utc
        else pick(_WHEN, "flex", lang)
    )
    if j.arrival_utc:
        when += pick(_WHEN, "arr", lang).format(t=_local(j.arrival_utc, result.destination.timezone))
    changes = pick(_CHANGES, "direct", lang)
    if j.transfers:
        hubs = [leg.destination.name for leg in j.legs[:-1]]
        changes = pick(_CHANGES, "n", lang).format(
            n=j.transfers, s="s" if j.transfers > 1 else "", hubs=", ".join(hubs)
        )
    return _DESC.get(lang, _DESC["en"]).format(
        modes=modes,
        operators=operators,
        when=when,
        changes=changes,
        taking=_duration(j.total_minutes, lang),
        price=_money(j),
    )


NO_VERIFIED_DATA = say("no_verified", "en")


def _provider_list(modes: frozenset[TransportMode], *, also: bool = False, lang: str = "en") -> str:
    """Provider names from the trusted directory (never from a language model)."""
    names = [p.display_name for p in route_options(modes)]
    if not names:
        return "." if not also else ""
    if also:
        return say("also_check", lang, names=", ".join(names))
    return f": {', '.join(names)}."


def _route_text(result: SearchResult, lang: str) -> str:
    if lang == "en":
        return f"{result.origin.name} to {result.destination.name} on {result.query.travel_date:%A %d %B}"
    o, d = place_name(result.origin, lang), place_name(result.destination, lang)
    return f"{o} → {d}, {day(result.query.travel_date, lang)}"


def explain(intent: ValidatedIntent, result: SearchResult, lang: str = "en") -> str:
    """Plain-language summary built only from the returned search data, in en, uz or ru.

    Every name, time and price below is read from ``result``; nothing comes from a language model,
    and no provider text is ever sent to one, so text inside provider data cannot steer it.
    """
    route = _route_text(result, lang)
    q = result.query
    if result.total == 0 and not result.sources:
        # No authorised source covers this route: never guess, point to the real providers. Names
        # come from T-Port's provider directory; the links travel in results.provider_options.
        return say("no_verified", lang) + _provider_list(q.modes, lang=lang)
    if result.total == 0:
        ex = result.excluded
        reasons = []
        if ex.over_budget:
            reasons.append(pick(_WHY, "over_budget", lang).format(n=ex.over_budget))
        if ex.outside_time_window:
            key = "window_arrival" if q.arrive_before else "window"
            reasons.append(pick(_WHY, key, lang).format(n=ex.outside_time_window))
        if ex.already_departed:
            reasons.append(pick(_WHY, "departed", lang).format(n=ex.already_departed))
        if ex.expired_data:
            reasons.append(pick(_WHY, "expired", lang).format(n=ex.expired_data))
        failed = [s.provider.name for s in result.sources if not s.ok]
        if failed:
            reasons.append(pick(_WHY, "failed", lang).format(names=", ".join(failed)))
        why = f" ({'; '.join(reasons)})" if reasons else ""
        hint = say("hint_direct" if q.max_transfers == 0 else "hint", lang)
        return say("no_match", lang, route=route, why=why, hint=hint) + _provider_list(
            q.modes, also=True, lang=lang
        )

    best = result.journeys[0]
    parts = [
        say("found", lang, n=result.total, route=route),
        say("top", lang, basis=pick(BASIS, q.sort.value, lang), desc=_describe(best, result, lang)),
        say("price_is", lang, kind=pick(PRICE_KIND, best.price_type.value, lang)),
    ]
    if best.freshness in (Freshness.STALE, Freshness.UNKNOWN):
        parts.append(say("stale", lang))
    sources = sorted({leg.provider.name for leg in best.legs if leg.provider})
    if sources:
        parts.append(say("source", lang, names=", ".join(sources)))

    applied = []
    if q.arrive_before:
        applied.append(pick(_APPLIED, "arrive", lang).format(t=f"{q.arrive_before:%H:%M}"))
    if q.depart_after or q.depart_before:
        lo = f"{q.depart_after:%H:%M}" if q.depart_after else pick(_APPLIED, "any_time", lang)
        hi = f"{q.depart_before:%H:%M}" if q.depart_before else pick(_APPLIED, "midnight", lang)
        applied.append(pick(_APPLIED, "window", lang).format(lo=lo, hi=hi))
    if q.max_price is not None:
        applied.append(pick(_APPLIED, "price", lang).format(p=f"{q.max_price:,.0f}"))
    if q.max_transfers == 0:
        applied.append(pick(_APPLIED, "direct", lang))
    if q.prefer_modes:
        modes = pick(_APPLIED, "or", lang).join(pick(MODE, m.value, lang) for m in sorted(q.prefer_modes))
        applied.append(pick(_APPLIED, "prefer", lang).format(m=modes))
    if applied:
        parts.append(say("applied", lang, items="; ".join(applied)))

    if intent.compare_modes:
        per_mode: dict[TransportMode, Journey] = {}
        for j in result.journeys:  # already ranked: first seen is best for its mode
            if len(j.modes) == 1:
                per_mode.setdefault(j.modes[0], j)
        if len(per_mode) >= 2:
            lines = [
                f"{pick(MODE, mode.value, lang)} {_money(j)}, {_duration(j.total_minutes, lang)}"
                for mode, j in sorted(per_mode.items(), key=lambda kv: kv[0].value)
            ]
            parts.append(pick(_COMPARE, "best", lang).format(lines="; ".join(lines)))
        else:
            parts.append(pick(_COMPARE, "one", lang))
    if best.is_demo:
        parts.append(say("demo", lang))
    return " ".join(parts)


def _tz(name: str):
    from zoneinfo import ZoneInfo

    return ZoneInfo(name)
