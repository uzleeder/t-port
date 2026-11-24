# T-AI architecture

_Status after milestone AI-01/02 (2026-11-24). Describes what exists, not plans; see AI_ROADMAP.md._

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
     (or a local model)    app/ai/llm.py          Interpreter interface, none configured
  -> validation            app/ai/intent.py       only catalogue ids, sane dates/prices/times
  -> deterministic search  app/services/search.py journeys from data sources only
  -> grounded explanation  app/ai/service.py      every name/time/price read from results;
                                                   provider names only from the directory
```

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
| Benchmark | `app/ai/benchmarks/` | data + code | `python -m app.cli eval-t-ai`; see EVALUATION.md |

## What T-AI does not do yet

No trained ML models, datasets, conversation memory, traveller counts, itineraries, budgets,
hotels, international places or admin area. Those are later milestones (AI_ROADMAP.md). Language
detection and correction are deterministic today and are the baselines trained models must beat.
