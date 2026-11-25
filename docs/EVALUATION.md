# T-AI evaluation

_Milestones AI-01/02 and AI-03 · run with `cd backend && python -m app.cli eval-t-ai`_

Offline and deterministic. The gate is enforced by
`tests/test_t_ai_language.py::test_benchmark_meets_acceptance_thresholds`. Thresholds may only be
raised.

## Data

| Set | Size | Origin | Measures |
|---|---|---|---|
| `language_cases.jsonl` | 41 (40 scored, 1 known gap) | 11 from the T-AI specification (`owner-spec`), 30 written for the benchmark (`author`) | route extraction, date, language |
| Synthetic misspellings | 303 | Seeded generator (`synthetic.py`): deletion, insertion, transposition, keyboard substitution, apostrophe variants × endings -dan/-ga/none, for the 14 main cities | place correction |
| Negatives | 74 | Everyday Uzbek/English/Russian words that are not places | false positives |
| `abroad_cases.jsonl` (AI-04) | 12 | 2 from the specification, 10 written for the benchmark (incl. 2 that must NOT match) | places abroad |
| `trip_cases.jsonl` (AI-03) | 19 | 8 from the specification, 11 written for the benchmark | trip details (travellers, ages, dates, days/nights, budget, interests, stay, plan) |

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
| Trip cases fully right (AI-03) | — | **100%** (19) | ≥ 90% |
| Trip fields right (AI-03) | — | **100%** | ≥ 97% |
| Places abroad recognised (AI-04) | — | **100%** (12) | ≥ 90% |

Note on the trip set: 2 of the 11 author-written cases failed when first run (a list of child ages
"5 va 9 yosh"; "yosh" and "with my kids" wrongly read as interests). The extractor was fixed
and they now pass, so this set is no longer unseen; new, unseen phrasing is needed to measure
generalisation.

## Specification scenarios covered by tests

1. Misspelled Uzbek request — places corrected and shown; family noted; no date → T-AI asks
   "Samarqand: sayohat qachon va necha kunga?" with Bugun/Ertaga; "ertaga" completes it from memory.
4. Mixed Russian/English — Russian detected, reply language ru.
5. "Chortoq" — resolved to the only matching catalogue place (Chortoq district, Namangan); with two
   equally likely places T-AI asks.
7. No live data — answered by the Phase 4 provider fallback (no invented times or seats).

2. International family trip — travellers (2 adults, child aged 6), 6 calendar days / 5 nights,
   year assumed and said, $1,500 excluding flights, interests and stay captured; Istanbul is named
   as not covered instead of guessed; no prices or bookings invented.
3. Three-day family route — Tashkent/Bukhara, 3 days, family and plan request captured; asks the
   departure day, then compares available transport. (The day-by-day plan itself is AI-06/07.)
6. Budget change — "Oldingi rejamni saqla, lekin budjetni 500 dollarga tushir" changes only the
   budget; route, dates and travellers are unchanged.

The spec's memory example (Samarkand → three days → two adults and one child → $300) is a
permanent test (`tests/test_t_ai_conversation.py`), as are reset, bare answers to questions,
tampered context, date conflicts and replies in each language. Browser tests cover the chat flow
(trip card, quick replies, New trip).
