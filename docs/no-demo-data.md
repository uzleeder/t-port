# No demo data (2026-11-25)

T-Port no longer ships simulated data. This page says what was removed, what users see now, where
test data lives, and how real departures get in.

## What was removed from the app

| Removed | Was |
|---|---|
| `backend/app/providers/demo/` (adapter + dataset) | Generated timetables and fares for every route |
| `backend/app/providers/synthetic_booking.py` | Fictional bookable TEST provider |
| `backend/app/services/simulation.py` and the search `simulate=` parameter | Fake outages and stale data |
| Settings `TPORT_ENABLE_DEMO_PROVIDER`, `TPORT_DEMO_PROVIDER_MODE`, `TPORT_ENABLE_FAULT_SIMULATION`, `TPORT_ENABLE_SYNTHETIC_BOOKING` | Switches for the above (now ignored if still set; remove them from Vercel) |
| CLI `import-demo` | Imported demo snapshots |
| The always-on "Demonstration data" banner (home page, T-AI page) | Replaced by "No live timetables yet" |

The provider registry (`app/providers/registry.py`) is empty and `adapter_factories` returns
nothing. A test (`test_the_app_ships_no_simulated_data`) checks that the app contains no demo
module, imports nothing from `tests/`, and has none of the old settings.

## What users see now

* **Search**: no departures, "No verified journeys for this route yet", and the real providers
  for the route (Uzbekistan Railways, Uzbekistan Airways, AvtoTicket, …) linking to their own
  websites, marked "Price unavailable" and "Coverage not confirmed".
* **T-AI**: plans, place knowledge and stated-price budgets work as before; for transport it says
  it can't confirm fares or seats and names the providers to check. The budget's "Transport there"
  line is "unknown".
* **Home page**: the AI showcase says no company shares live timetables yet.

The labels for demo data (badges, `is_demo`, `contains_demo_data`) are kept as a safety net: any
data marked as demo is still labelled and never bookable. Nothing in the app produces it.

Your local development database may still hold demo rows from earlier imports or saved journeys;
the app no longer reads timetable rows from a demo provider. Delete `backend/.local/tport-dev.db`
for a clean start.

## Where test data lives

`backend/tests/support/` (never imported by the app): the old demo timetable as a labelled fixture
(`demo_adapter.py`, `demo_dataset.py`) and the TEST booking provider. Backend tests inject them;
the browser tests use `backend/tests/e2e_app.py`:

```
node scripts/dev.mjs --e2e      # then, in frontend/: npx playwright test
```

## How real departures get in

A provider needs a `ProviderContract` with a verified, unexpired authorization that permits
showing prices (`app/providers/contracts.py`), an adapter (start from `app/providers/template`),
and an entry in `CONTRACTS` and `adapter_factories`. The contract gate refuses anything else.
What is needed from each provider is listed in `docs/provider-access-requirements.md`: an API or
licensed feed, written permission to show fares and times, and booking-redirect terms.
