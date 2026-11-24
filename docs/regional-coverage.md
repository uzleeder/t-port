# Regional coverage

_Phase 4 · `backend/app/data/regions.py`, `GET /api/v1/regions`, `GET /api/v1/regions/{id}`_

**Destination coverage is not ticket coverage.** All 14 first-level regions have a discovery page
(artwork, places, descriptions, sources, how to get there, provider links). None has live ticket
data on T-Port yet.

Hierarchy: country → region (`regions.py`) → city or district (`reference.py`,
`administrative.py`, with Uzbek, Russian and alternate spellings such as Toshkent/Ташкент) →
airport. Airports are listed by IATA code. Rail and bus stations are **not** claimed: the station
list in `reference.py` is a set of generic demo anchors, not a verified registry, so region pages
send travellers to Uzbekistan Railways and the bus providers to check stations.

| Region (id) | Search target | Airports | When there is no airport / onward travel |
|---|---|---|---|
| Tashkent City (`tashkent-city`) | tashkent | TAS | — |
| Tashkent Region (`tashkent-region`) | tashkent | — | Nearest TAS; mountain areas by road |
| Samarkand (`samarkand`) | samarkand | SKD | — |
| Bukhara (`bukhara`) | bukhara | BHK | — |
| Khorezm (`khorezm`) | urgench | UGC | Khiva ~35 km from UGC by road |
| Fergana (`fergana`) | fergana | FEG | — |
| Andijan (`andijan`) | andijan | AZN | — |
| Namangan (`namangan`) | namangan | NMA | — |
| Kashkadarya (`kashkadarya`) | karshi | KSQ | Shahrisabz by road from Karshi or Samarkand |
| Surkhandarya (`surkhandarya`) | termez | TMJ | — |
| Jizzakh (`jizzakh`) | jizzakh | — | Nearest SKD, TAS |
| Syrdarya (`syrdarya`) | city-guliston | — | Nearest TAS |
| Navoiy (`navoi`) | navoi | NVI | — |
| Karakalpakstan (`karakalpakstan`) | nukus | NCU | Also UGC; Moynaq is a long road trip |

Search adds the same facts as `access_notes` (e.g. *"Khiva has no airport. The nearest: Urgench
(UGC); continue by road or rail."*) when a flight search ends somewhere without an airport.

Open items: a verified rail and bus station registry (from the operators or data.egov.uz, with a
checked licence) and confirmed per-route provider coverage. Until then every provider card says
*Coverage not confirmed*.
