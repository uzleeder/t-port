# Trip planning: day-by-day plans and known costs

_Milestones AI-06/07 (2026-11-25). How T-AI builds a plan and a cost breakdown, and what it will
not make up._

## Day-by-day plan (`app/ai/itinerary.py`)

**Data.** Only the regional guide the website already shows: 14 regions, 120 places, each with the
owner's text and a source link (`frontend/src/lib/region-guide.ts` plus the owner's card
descriptions in `place-descriptions.ts`). `node scripts/export_region_guide.mjs` writes them to
`backend/app/data/region_guide.json`; a backend test fails if that copy drifts from the website.

**When.** A trip in Uzbekistan with a destination and a length (days, nights, or a date range).
The destination's region picks the guide. Places abroad get no plan.

**How a plan is built**

1. Where the owner wrote a day-by-day route (Samarkand today), it is followed as written. "Add
   Konigil or Urgut on day 3" becomes a day of alternatives marked "Choose one".
2. Other days take the guide's places in the guide's order, up to 3 a day.
3. Places the guide itself calls an excursion or a separate outing (e.g. "A remote excursion with
   its own access point", "A separate outing") come after the main places, one day each, marked
   "Trip out", with a note to check how to get there. A place the guide places next to it ("A
   historic garden setting near Urgut") goes on the same day.
4. Stated interests decide which places are kept when there are more places than days (history →
   landmarks; museums → museums; nature, shopping, food → matching words in the guide's own text).
   They never reorder a day. An interest the guide has nothing for is said plainly ("The guide has
   nothing specific for: children's activities").
5. If the guide runs out, the remaining days are "Free day", with a note. Places that didn't fit
   are listed under "Also in the guide".
6. Dates come from the trip's start date (or the travel date); there are no clock times.

**Always stated.** T-Port has no opening hours or travel times between places; Day 1 includes the
journey (when there is an origin); outings need their own transport; in Uzbek and Russian, place
descriptions are still in English.

## Known costs (`app/ai/budget.py`)

`Decimal` throughout. A line has an amount only when every number behind it is known.

| Line | Counted when | Otherwise |
|---|---|---|
| Transport there | The cheapest **real** fare in the results (never demo), per ticket as listed, × stated adults (or people) | "no real fare found"; a price range (taxi) is shown, not added; flights are left out when the budget excludes them |
| Children's tickets | never (child fares aren't in T-Port's data) | unknown |
| Return journey | never (not searched) | unknown |
| Accommodation | A stated price per night × nights (× people if per person) | "no price given" / "number of nights unknown" |
| Food, other daily spending | A stated price per day × days (× people if per person) | "no price given" / "number of days unknown" |
| Entrance tickets, local transport | never (not in T-Port's data) | unknown |

Totals are per currency. **Currencies are never converted**: "remaining budget" is shown only when
the budget and every counted cost share one currency; otherwise T-AI says why there is no single
total. Nights: stated nights, else the date range, else days − 1. Days: stated days, else the date
range, else nights + 1.

**Stated prices** are read in English, Uzbek and Russian ("hotel $50 a night", "mehmonxona
kechasiga 400 ming so'm", "гостиница 3000 руб в сутки", "еда 30$ в день на человека"). A price is not
the trip budget, not the trip length ("$50 a night" is not a one-night trip) and not an interest
("food $20 a day" is not an interest in food), and it is removed before the transport parser reads
the message, so it never becomes a fare limit or a night-departure filter.

## Limits

* Fares come from the results page T-AI searched (the cheapest real fare among them).
* Only Samarkand has an owner-written route; other regions use the guide's order, which is not a
  verified walking order.
* No hotels, restaurants, opening hours, entrance prices or exchange rates: each needs a licensed
  source before T-AI can use it.

## Tests

`backend/tests/test_t_ai_planner.py` (guide sync, all 14 regions × 5 lengths, routes, outings,
free days, interests, stated prices in three languages, exact decimals, demo fares never used, no
currency mixing, API answers in en/uz/ru) and the e2e test "T-AI plans days from the guide and
counts only known costs" in `frontend/e2e/t-ai.spec.ts`.
