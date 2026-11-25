# T-AI roadmap

_Agreed after the AI-00 audit (2026-11-24). Each milestone ends with tests, benchmark numbers
and docs; nothing is merged or deployed without approval._

| Milestone | Scope | Status |
|---|---|---|
| AI-00 | Repository audit and plan | Done (presented in chat) |
| **AI-01/02** | Remove the external AI engine; language layer (normalisation, Uzbek Cyrillic, language ID); typo-tolerant place correction with confidence and confirmation; benchmark and gate | **Done**, branch `feat/t-ai-language` (local) |
| AI-03 | Trip details (adults, children and ages, date ranges, days/nights, trip budget with currency, interests, stay); ask for missing dates; conversation memory with partial updates and reset; replies in uz/ru/en | **Done**, branch `feat/t-ai-understanding` (local) |
| AI-04 | Places abroad recognised (16 cities, 7 countries; names only, unverified) with honest replies and provider links; country → region → city/district hierarchy for all 222 locations | **Done**, branch `feat/t-ai-geography` (local). Verified station registry and coordinates still need a data source |
| AI-06/07 (next) | (see below) | |
| AI-05 | Transport intelligence on top of the Phase 4 provider directory | Partly done in Phase 4 |
| AI-06/07 | Itinerary and budget engine (exact decimal arithmetic), transparent ranking; Uzbekistan regions first, using the 120 sourced places | Planned |
| AI-08 | `ml/` pipeline: dataset spec, reviewed Uzbek data, trained language-ID / intent / entity models with model cards, versioning and checksums; rules stay as fallback | Planned; needs native reviewers |
| AI-09 | Chat UI: itineraries, budgets, route views | Planned |
| AI-10 | Roles and admin area, monitoring, evaluation gates in CI | Planned |
| Later | UzLeeder-hosted conversational model (fine-tuned open-weight model on a GPU server UzLeeder controls) for wording only | Needs a hardware decision |

Open decisions: GPU server and budget; data sources for hotels, restaurants, exchange rates and
international places; GitHub workflow (currently local commits, no push).
