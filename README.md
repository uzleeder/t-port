# T-Port

**One Destination. Every Way to Get There.**
AI-assisted multimodal journey planning for Uzbekistan: compare trains, buses, flights and taxis in one place.

> **Status: no simulated data, no live timetables yet.** T-Port ships no demo data. No transport
> company shares schedules or fares with T-Port yet, so searches show no departures and send
> travellers to the 18 real providers' official websites instead. The first provider with a data
> agreement plugs in through the registry (see [docs/no-demo-data.md](docs/no-demo-data.md)). T-Port is a
> planning tool and does not sell tickets.

## What works

| Area | Implemented |
|---|---|
| Search | City autocomplete (English/Uzbek/Russian spellings), date, mode filters, changes (direct / 1 / 2), arrive-by time, budget, sort by recommended / price / duration / departure / fewest changes, pagination |
| Results | Price and duration comparison, cheapest/fastest/earliest highlights, data source and freshness for every result, clear empty and error states |
| Journeys | Detail pages with legs, fares, timestamps, provenance. Journeys with up to two changes from a bounded journey graph, checked connection times, overnight legs |
| Compare | Pick 2–4 journeys (from results or saved journeys) and compare them side by side; best value per criterion and caveats |
| Accounts | Register, sign in, sign out, dashboard, saved journeys, recent searches, saved search preferences, account deletion |
| AI assistant | Plain-language requests (incl. arrival deadlines, changes, preferred modes, mode comparison) → validated search parameters → real results with an explanation built only from those results. Deterministic parser by default; optional LLM with fallback |
| Booking | Explained hand-off page, then a re-validated redirect to a provider-allowed HTTPS host. No provider is connected yet; a fictional TEST provider exists only in the test fixtures |

## Repository layout

```
backend/            FastAPI API (Python 3.12+), SQLAlchemy 2, Alembic, pytest
  app/api/          HTTP layer (routes, schemas, dependencies)
  app/services/     search, transfers, freshness, auth, imports (business logic)
  app/providers/    adapter interface, stored-snapshot provider, registry (empty), provider directory
  app/ai/           intent schema, deterministic parser, LLM adapter, assistant
  app/db/           ORM models, repositories, sessions
  migrations/       Alembic migrations
frontend/           Next.js 16 (App Router), TypeScript, Tailwind CSS 4, Vitest, Playwright
deploy/             Production compose example + Caddy (HTTPS)
docs/               Architecture, API, security, data sources, deployment
docker-compose.yml  Local development stack
```

## Run locally

Prerequisites: Python 3.12+, Node.js 22+, and PostgreSQL 16+ (or Docker).

```bash
cp .env.example .env
```

```bash
docker compose up -d db
```

Backend (from `backend/`):

```bash
python -m venv .venv && .venv/Scripts/activate   # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
python -m app.cli seed
uvicorn app.main:app --reload --port 8000
```

Frontend (from `frontend/`):

```bash
npm install
npm run dev
```

Open http://localhost:2028. API docs (non-production only): http://localhost:8000/docs.

After the first-time setup above, one command from the repository root runs both together, with
`[api]` / `[web]` prefixed output; Ctrl+C stops both:

```bash
node scripts/dev.mjs            # development (auto-reload)
node scripts/dev.mjs --prod     # API + the built site (run `npm --prefix frontend run build` first)
```

It first brings the database up to date (`alembic upgrade head`), then uses a local SQLite database
(`backend/.local/tport-dev.db`) and development settings unless you
set `TPORT_*` variables yourself.

Without Docker you can point `TPORT_DATABASE_URL` at a SQLite file for a quick local run
(`sqlite:///./.local/dev.db`). PostgreSQL is the supported database for anything beyond that.

Full stack in containers: `docker compose up --build`, then open http://localhost:2028.

## Tests

| Command (directory) | What it covers |
|---|---|
| `pytest` (backend) | Search filtering/sorting, date and location validation, empty results, freshness, transfer chronology and feasibility, auth, authorization, saved journeys, AI output validation and fallback, migrations, provider failures, privacy |
| `TPORT_TEST_DATABASE_URL=postgresql+psycopg://… pytest` | Same suite against PostgreSQL (CI does this) |
| `npm test` (frontend) | Formatting, URL/query handling, redirect safety |
| `npx playwright test` (frontend) | Primary user journey, assistant, error states (desktop + mobile). Run `node scripts/dev.mjs --e2e` first: the test API with fixture data on :8000 and web on :2028 |
| `npm run lint && npm run typecheck` | ESLint and TypeScript |

## Operations

```bash
python -m app.cli scheduler               # due provider imports + daily housekeeping (long-running)
```

```bash
python -m app.cli import-provider <id>    # one-off import; also: import-due, cancel-import <id>
```

```bash
python -m app.cli check-provider <id>     # provider contract conformance (exit 1 on violations)
```

```bash
python deploy/smoke_test.py https://your.domain --ops-token TOKEN   # post-deployment verification
```

```bash
python -m app.cli provider-health         # per-provider status; exit 0 ok, 1 degraded, 2 down
```

```bash
python -m app.cli purge-sessions          # remove expired/revoked sessions (run daily)
```

```bash
python -m app.cli purge-activity          # apply the activity retention period (run daily)
```

See [docs/deployment.md](docs/deployment.md) for HTTPS, managed PostgreSQL, logging, health checks and backups.

For Vercel (Next.js + FastAPI in one Services project), follow
[docs/vercel-deployment.md](docs/vercel-deployment.md). Import the repository root (`.`), configure
the managed PostgreSQL URL and HTTPS origins, and run the explicit database setup step before release.

## Documentation

- [Architecture](docs/architecture.md): modules, data flow, routing engine, AI boundaries
- [API](docs/api.md): endpoints, errors, pagination, rate limits
- [Data sources](docs/providers.md): provider contracts, adapters and the checklist for adding real data
- [Live-data readiness](docs/live-data-readiness.md): what the ingestion pipeline guarantees today
- [Pilot runbook](docs/pilot-runbook.md): staging, go-live checklist, alerts, incidents, rollback
- [Security review](docs/security-review.md), [Phase 2 audit](docs/phase2-audit.md) and [Phase 3 audit](docs/phase3-audit.md)
- [Phase 3 architecture](docs/phase3-architecture.md), [beta readiness](docs/phase3-beta-readiness.md), [performance benchmarks](docs/performance-benchmarks.md)
- [Provider integration status](docs/provider-integration-status.md): no authorized live provider yet; blockers and owners
- [Security](docs/security.md): sessions, CSRF, data handling, known limitations
- [Deployment](docs/deployment.md): production setup, HTTPS, backup and restore
