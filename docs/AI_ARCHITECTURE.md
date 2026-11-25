# T-AI architecture

_Status after milestone AI-03 (2026-11-25). Describes what exists, not plans; see AI_ROADMAP.md._

T-AI is T-Port's travel assistant. It runs entirely on T-Port's own backend: **no external AI
inference API is used** (the former optional Anthropic engine was removed; `TPORT_AI_ENGINE` now
accepts only `rules`, and a test fails if any external AI client is imported).

## Request flow (`POST /api/v1/ai/interpret`)

```
user text (kept unchanged)
  -> language layer        app/ai/language.py     normalise apostrophes/spaces, detect language,
                                                   Uzbek Cyrillic -> Latin
  -> place correction      app/ai/places.py       typo-tolerant place matching with confidence
  -> [confirm?]            app/api/v1/ai_routes   medium confidence or two equal places: ask first
  -> parser                app/ai/rules.py        route, date, modes, budget, times, changes
  -> trip details         app/ai/trip.py         travellers, ages, days/nights, date range, trip budget,
                                                   interests, stay, plan request (AI-03)
  -> conversation memory  app/ai/conversation.py merge with the state the page sent back (re-validated)
     (or a local model)    app/ai/llm.py          Interpreter interface, none configured
  -> validation            app/ai/intent.py       only catalogue ids, sane dates/prices/times
  -> deterministic search  app/services/search.py journeys from data sources only
  -> next question / reply app/api/v1/ai_routes   one most useful question, or search
  -> grounded explanation  app/ai/service.py      every name/time/price read from results;
                                                   provider names only from the directory;
                                                   wording from app/ai/messages.py (en/uz/ru)
  -> day-by-day plan       app/ai/itinerary.py    guide places only (AI-06), see TRIP_PLANNING.md
  -> known costs           app/ai/budget.py       Decimal; real fares + stated prices (AI-07)
```

Stated prices ("hotel $50 a night") are removed from the text before the transport parser sees it
(`trip.without_prices`), so a hotel price never becomes a fare limit or a night-departure filter.

`app/ai/understanding.py` ties the first steps together and returns an `Understanding`
(original, normalised, corrected text, language, corrections with confidence, a suggested text to
confirm, ambiguous words). The API returns it as `understanding`.

## Components

| Component | Module | Kind | Notes |
|---|---|---|---|
| Normalisation | `language.normalize` | rules | NFC, one apostrophe for oʻ/gʻ/tutuq variants, spacing |
| Transliteration | `language.transliterate_uz_cyrillic` | rules | Official Uzbek Cyrillic -> Latin, ye/e rule, case kept |
| Language ID | `language.detect_language` | heuristic | Scripts + marker words; mixed detection; baseline for a trained model (AI-08) |
| Place correction | `places.PlaceMatcher` | hybrid, deterministic | See TYPO_CORRECTION.md |
| Parsing | `rules.parse` | rules | Existing Phase 3 parser, now fed corrected text |
| Interpreter slot | `llm.Interpreter` | interface | For a future UzLeeder-hosted model; output re-validated |
| Trip details | `trip.TripDetails`, `extract_trip`, `check_trip` | rules | Stated values only; dates checked (6 calendar days = 5 nights) |
| Conversation memory | `conversation.ConversationState`, `merge`, `sanitize` | rules | Held by the page, re-validated each turn; partial updates; reset words |
| Replies | `messages.say` | templates | English, Uzbek, Russian; values only from data |
| Places abroad | `app/data/gazetteer.py` + `places.PlaceMatcher` | data + rules | Recognised, named with country, never searched; see TRAVEL_KNOWLEDGE_BASE.md |
| Itinerary | `itinerary.build_itinerary` | rules + guide data | `app/data/region_guide.json`, generated from the website's guide |
| Budget | `budget.build_budget` | Decimal arithmetic | Known figures only; per-currency totals; never converts |
| Benchmark | `app/ai/benchmarks/` | data + code | `python -m app.cli eval-t-ai`; see EVALUATION.md |

## What T-AI does not do yet

No trained ML models, datasets, hotel or restaurant data, opening hours, exchange rates, transport
data abroad or admin area. Those are later milestones (AI_ROADMAP.md). Language
detection and correction are deterministic today and are the baselines trained models must beat.
