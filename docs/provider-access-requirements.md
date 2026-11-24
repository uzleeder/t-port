# Provider access requirements

_Phase 4 · what each provider must grant before T-Port shows more than a link_

No provider has granted T-Port data access. Every level above 1 needs **written** permission and a
working, tested integration; a website that responds is not permission. Nothing below has been sent
on UzLeeder's behalf: these are the requests the product owner needs to make.

## Levels

| Level | Meaning | Evidence needed before raising |
|---|---|---|
| 0 Directory only | Listed, no booking action | — |
| 1 Public redirect | Official booking website or app link | URL opened and identified (done 2026-11-24) |
| 2 Documented deep link | Route-specific search link | Provider documentation or written OK for each parameter; partner id if required |
| 3 Authorised timetable | Schedules from an approved feed/API | Licence or agreement permitting display; data mapping; refresh frequency |
| 4 Authorised live offers | Prices, availability, booking links | Agreement permitting price display and redirects; sandbox tested; monitoring |

In code a level is raised by adding a `ProviderContract` (data sources, `registry.py`), which must
pass `contract_problems()` (named, verified, unexpired authorization that permits price display),
plus a directory entry update. Credentials go in environment variables or a secret manager, never
in provider records.

## Per provider

| Provider | Next level | Ask for | Contact / route |
|---|---|---|---|
| Uzbekistan Railways | 3–4 | Timetable and fare data (API or licensed feed) and permission to link to eticket with route parameters | railway.uz (JSC O'zbekiston temir yo'llari) |
| Uzbekistan Airways | 2–4 | Deep-link parameters for booking.uzairways.com; schedule/fare feed or NDC access | uzairways.com |
| Silk Avia | 2–4 | IBE deep-link parameters; schedule feed | silk-avia.com |
| Centrum Air | 4 | NDC **shopping** access for metasearch only (no ticketing, no payment in T-Port) | centrum-air.com/en/for-agencies · agent@centrum-air.com |
| Qanot Sharq | 2–3 | Deep links; regular-flight schedule | qanotsharq.com |
| Air Samarkand | 1 | First confirm the website, booking portal and operating status | — |
| Skyscanner | 4 | Partner Travel API approval (Flights Live Prices); keep attribution and their booking links; deduplicate | partners.skyscanner.net/product/travel-api |
| AvtoTicket / UzBUS | 3–4 | Intercity bus timetable/fare data via the Digital Transport Center | info.dtransport@mintrans.uz |
| Tashkent Bus Station | 1 | Confirm ownership and online booking | avtovokzal.uz |
| Yandex Go | 2 | Distribution/partner terms and tracking id for route deep links (yandex.com/support/taxi-distr) | yandex.com/support/taxi-distr/en/ |
| inDrive, RideUz | 2 | Deep-link or referral terms; confirm intercity coverage and safety requirements | indrive.com · info@rideuz.app |
| Ministry of Transport / DTC | — | Authorised access to intercity bus information | info@mintrans.uz · info.dtransport@mintrans.uz |
| data.egov.uz | 3 (reference data) | Check each dataset's licence and update frequency before import | data.egov.uz |

## Rules that do not change

* No undocumented private endpoints found in browser developer tools; no scraping of ticketing
  systems; no CAPTCHA or bot-protection bypass.
* T-Port never issues tickets, takes transport payments, or adds fees or markups. Affiliate
  commissions or advertising need explicit product-owner approval first.
* If credentials are missing, the integration stays at level 1 and the blocker is recorded here.
