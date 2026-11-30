# T-AI API contract

_`POST /api/v1/ai/interpret` · additions in AI-01/02 to AI-06/07 are backward-compatible, except that
a missing date is now asked for instead of assumed (see below)._

## Request

```json
{"text": "Toshkntdan samrqandga oilam blan boraman", "context": null}
```

* `text`: 1–500 characters after trimming; rate limited.
* `context` (AI-03): the `state` object from T-AI's previous answer, or omitted/null to start
  fresh. It is **re-validated on every request**: unknown place ids and past dates are dropped,
  numbers are bounded (e.g. adults ≤ 30), vocabularies are fixed; out-of-range values → 422.
  Nothing about the conversation is stored on the server.

## Response (fields added by the AI milestones)

```json
"understanding": {
  "original": "Toshkntdan samrqandga oilam blan boraman",
  "normalized": "Toshkntdan samrqandga oilam blan boraman",
  "corrected": "Toshkentdan Samarqandga oilam blan boraman",
  "language": "uz-Latn", "language_confidence": 1.0, "mixed_languages": [], "reply_language": "uz",
  "corrections": [{"original": "Toshkntdan", "corrected": "Toshkentdan", "location_id": "tashkent",
                   "confidence": 0.909, "action": "auto", "role": "origin"}, …],
  "suggested_text": null,
  "ambiguous": []
},
"needs_clarification": true,
"clarification": "Samarqand: sayohat qachon va necha kunga?",
"quick_replies": [{"label": "Bugun", "text": "bugun"}, {"label": "Ertaga", "text": "ertaga"}],
"state": {"origin_id": "tashkent", "destination_id": "samarkand", "travel_date": null, "modes": [],
          "trip": {"family": true, …}, "pending": "trip_dates", "turns": 1},
"trip": {
  "origin": "Toshkent", "destination": "Samarqand", "start_date": null, "end_date": null,
  "days": null, "nights": null, "calendar_days": null,
  "travellers": {"adults": null, "children": null, "child_ages": [], "people": null, "family": true},
  "budget": null, "interests": [], "stay": [], "plan_requested": false,
  "notes": [], "missing": ["dates", "travellers"], "itinerary_available": false
},
"itinerary": null,
"budget": null
```

* **`state`** — send it back as `context` with the next message. A new message changes only what it
  states ("Reduce the budget to $300" keeps destination, dates and travellers). Reset words
  ("new trip", "yangi sayohat", "заново") clear it. `pending` records what T-AI just asked, so a
  bare answer ("Toshkent", "ertaga") fills that slot.
* **`trip`** — present when the conversation is about a trip (travellers, length, dates range,
  interests, stay or a plan request). Only stated values; `budget.currency` is as stated and never
  converted; `notes` are facts in the reply language ("6 calendar days and 5 nights", "No year was
  given, so I assumed 2027"); `missing` lists what is still unknown. `itinerary_available` is true
  when the answer carries an `itinerary`.
* **`itinerary`** (AI-06) — present once a trip in Uzbekistan has a destination and a length:
  `{region_id, region, basis: "owner_route"|"guide", intro, days: [{number, date, kind:
  "route"|"guide"|"outing"|"free", label, options, stops: [{slug, name, category, text, source,
  location, outing, explore_url}]}], more: [...], notes: [...]}`. Every stop is a place from T-Port's
  regional guide with the guide's source; `date` is filled from the trip's start date; there are no
  clock times. Place text is in English; labels and notes are in the reply language.
* **`budget`** (AI-07) — present when a budget or a price ("hotel $50 a night", "ovqatga kuniga
  150 ming so'm") was stated: `{lines: [{category, label, status: "counted"|"range"|"excluded"|
  "unknown", amount, currency, detail}], totals: [{amount, currency, text}], budget, remaining,
  notes}`. Only real (non-demo) fares and stated prices are counted; `remaining` is given only when
  the budget and all known costs share one currency. See TRIP_PLANNING.md.
* **Stated prices** are kept in `state.trip.rates` (`{kind: lodging|meals|daily, amount, currency,
  per: night|day, per_person}`, at most 3, re-validated); a new hotel price replaces only the hotel
  price.
* **`quick_replies`** — one-tap answers; send `text` as the next message (with `state`).
* **Missing date** — with origin and destination known but no date, T-AI asks ("Which day do you
  want to travel from Tashkent to Bukhara?") with Today/Tomorrow replies, and runs no search.
  (AI-01/02's `intent.date_assumed` was removed.)
* **Questions are chosen in this order**: confirm a correction → place not known at all (e.g. "T-AI
  covers places in Uzbekistan for now, and “Reykjavik” isn't one it knows yet"; known places abroad
  get the answer described below) → dates that contradict the
  stated days/nights → other validation problems → destination → dates/origin → date. Only one
  question per turn.
* **Trips beyond the search window** (90 days): the trip is kept and T-AI says transport can't be
  checked for that date yet (`needs_clarification: false`, no results).
* **Language** — `clarification`, `explanation`, quick replies and trip notes are in
  `understanding.reply_language` (en, uz or ru).
* **Places abroad** (AI-04) — when a message names a city in `app/data/gazetteer.py` (Istanbul,
  Almaty, Bishkek …), `state.abroad_destination_id` / `abroad_origin_id` hold it (validated
  against the gazetteer), `explanation` names the city and country and says T-Port has no transport
  data there, `provider_options` lists railway/airline/bus providers with `coverage:
  not_confirmed`, and no search is run. Naming a place in Uzbekistan clears it.
* **`/api/v1/locations`** items now include `kind` (city, district, region) and `region_id`.
* `confidence` is the place matcher's score (0..1), not a calibrated probability.
* `engine` is always `rules`; no external AI API is called.
* **`ui_language`** (request, optional: en, uz, ru) — the page's language, used for the reply only
  when the message itself shows no language. Uzbek replies are written in the 2027 alphabet
  (Ö, Ğ, Ş, Ç; see LANGUAGE_INTELLIGENCE.md); ids, links, provider names and the user's own text are
  never rewritten. Plan stops carry `language` (`uz` when the translated guide text is used).
