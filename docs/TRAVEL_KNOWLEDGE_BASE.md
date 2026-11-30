# Travel knowledge base (geography)

_Milestone AI-04 (2026-11-25). What T-AI knows about places, where it comes from, and what is
deliberately not stored._

## Hierarchy

```
country ─┬─ Uzbekistan
         │    └─ 14 regions          backend/app/data/regions.py      (/api/v1/regions)
         │         └─ cities, districts   backend/app/data/reference.py + administrative.py
         │              └─ airports (IATA)     regions.py
         └─ abroad (KZ, KG, TJ, TM, TR, RU, AE)
              └─ cities              backend/app/data/gazetteer.py    (recognised, not searchable)
```

* Every one of the 222 Uzbek locations belongs to one of the 14 regions (a test checks this).
  `/api/v1/locations` now returns `kind` (city, district or region) and `region_id`.
* Names: English, Uzbek Latin and Russian where the catalogue has them; Uzbek Cyrillic is matched
  through transliteration (language layer); misspellings through the place matcher.

## Provenance

| Data | Source | Status |
|---|---|---|
| Uzbek cities, districts, regions | Administrative list supplied for the catalogue; city coordinates are approximate public values | In use since Phase 1–3 |
| Airports by IATA code | Public IATA codes (Phase 4) | In use; rail and bus stations are **not** claimed |
| Stations in `reference.py` | The 11 airports only (IATA codes as in `regions.py`) | In use. The generic rail/bus points of the demo days were moved to test fixtures (2026-11-30) |
| Places abroad (16 cities, 7 countries) | Names and countries entered by hand | `unverified` until checked against a licensed gazetteer (e.g. GeoNames, CC BY 4.0) |
| Place descriptions and sources | Owner's descriptions and the place-card pack | Sources shown with each place |
| Regional guide (120 places, used for day-by-day plans) | Owner's guide text with its sources, exported from the website by `scripts/export_region_guide.mjs` | In use (AI-06); a test keeps the copy in sync |

## Places abroad: what T-AI does

T-AI recognises them in any of the three languages, misspelled or declined ("Istambulga",
"в Алматы", "Olmaotaga", "Bishkekka"), names the city and country in the user's language, keeps the
destination in the conversation, and says plainly that T-Port has no transport data there. It
shows the railway, airline and bus providers' own websites with **Coverage not confirmed**, and
tells the traveller to check entry and visa rules with official sources. It never shows prices,
times, routes, distances, visa rules or coordinates for places abroad.

## Deliberately missing (needs a data source)

* A verified rail and bus station registry (T-Port lists none; the providers' sites show their stations).
* Coordinates and distances for districts and places abroad.
* Hotels, restaurants, opening hours, exchange rates, entry rules.
* Short or ambiguous names abroad: "Osh" (3 letters, and also the Uzbek word for plov) is not
  matched on purpose.
