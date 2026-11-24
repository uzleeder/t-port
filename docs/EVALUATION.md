# T-AI evaluation

_Milestone AI-01/02 · run with `cd backend && python -m app.cli eval-t-ai`_

Offline and deterministic. The gate is enforced by
`tests/test_t_ai_language.py::test_benchmark_meets_acceptance_thresholds`. Thresholds may only be
raised.

## Data

| Set | Size | Origin | Measures |
|---|---|---|---|
| `language_cases.jsonl` | 41 (40 scored, 1 known gap) | 11 from the T-AI specification (`owner-spec`), 30 written for the benchmark (`author`) | route extraction, date, language |
| Synthetic misspellings | 303 | Seeded generator (`synthetic.py`): deletion, insertion, transposition, keyboard substitution, apostrophe variants × endings -dan/-ga/none, for the 14 main cities | place correction |
| Negatives | 74 | Everyday Uzbek/English/Russian words that are not places | false positives |

These are test requests, not user data, and contain no travel facts. 41 hand-written cases is a
small set: the AI-08 dataset work (DATASET_SPECIFICATION.md, to come) must grow it with reviewed
real-world phrasing before production claims.

## Results (2026-11-24)

| Metric | Before (Phase 4 parser) | AI-01/02 | Gate |
|---|---|---|---|
| Route accuracy, hand-written | 4/13 spec examples | **100%** (40/40) | ≥ 95% |
| Language identification | — | **100%** | ≥ 95% |
| Relative dates | — | **100%** | 100% |
| Synthetic misspellings resolved | — | **100%** (303) | ≥ 95% |
| … corrected without asking | — | **82.5%** | ≥ 75% |
| … resolved to the wrong place | — | **0%** | 0% |
| Everyday words asked about | — | 2.7% (2/74) | ≤ 5% |
| Everyday words silently changed | — | **0%** | 0% |
| p95 latency (language layer) | — | ~20 ms | — |

## Specification scenarios covered by tests

1. Misspelled Uzbek request — places corrected and shown; date not given → today used **and said
   so** (asking for the date instead is AI-03).
4. Mixed Russian/English — Russian detected, reply language ru.
5. "Chortoq" — resolved to the only matching catalogue place (Chortoq district, Namangan); with two
   equally likely places T-AI asks.
7. No live data — answered by the Phase 4 provider fallback (no invented times or seats).

Scenarios 2, 3 and 6 (international family itinerary, 3-day family route, budget change) need
traveller extraction, conversation memory and the planner (AI-03, AI-06, AI-07).
