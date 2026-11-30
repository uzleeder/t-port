# Real provider directory

_Links checked 2026-11-24 and again 2026-11-30 · source of truth: `backend/app/providers/directory.py`_

T-Port lists the real transport services travellers can use in Uzbekistan and sends people to the
providers' **own** websites or apps. **T-Port links to sites; it does not use provider APIs.** Every
entry is at **integration level 0 or 1**: T-Port knows where to send you, not the current price, time
or seats. (Level 2, route-specific links, is used only where a provider documents its link format.)

How each URL was verified: opened from this machine on 2026-11-24 and 2026-11-30 with a normal browser,
following redirects; the page had to load (HTTP 200) and its title had to name the service. Nothing
was scraped and no protection (CAPTCHA, bot checks) was bypassed.

## Booking and travel providers

| Provider (id) | Mode | Level | Status | Link T-Port opens | Notes |
|---|---|---|---|---|---|
| Uzbekistan Railways (`uzbekistan-railways`) | Train | 1 | Enabled | https://eticket.uzrailpass.uz/en/home | The railway's ticket site (title *O'zbekiston temir yo'llari*, call centre 1005). On 2026-11-30 eticket.railway.uz timed out (HTTP 504) and its pages forward here; railway.uz's own "Online purchase" link (chipta.railway.uz) returns 404. |
| Uzbekistan Airways (`uzbekistan-airways`) | Flight | 1 | Enabled | https://booking.uzairways.com/ | Title: *Chipta sotib olish "Uzbekistan airways"*. |
| Silk Avia (`silk-avia`) | Flight | 1 | Enabled | https://pss.silk-avia.com/ibe/reservation?lang=en | Title: *Home — Silk Avia* (website). |
| Centrum Air (`centrum-air`) | Flight | 1 | Enabled | https://centrum-air.com/en | NDC agency programme exists (ndc.centrum-air.com); access not requested. |
| Qanot Sharq (`qanot-sharq`) | Flight | 1 | Enabled | https://qanotsharq.com/en | Regular flights only; charters may not be bookable online. |
| Air Samarkand (`air-samarkand`) | Flight | 0 | **Disabled** | — | airsamarkand.com and booking.airsamarkand.com did not respond. |
| Skyscanner (`skyscanner`) | Flight (metasearch) | 0 | **Disabled** | — | Public site answers automated checks with a CAPTCHA. Kept disabled: T-Port does not use provider APIs, and the site blocks automated link checks. |
| AvtoTicket (`avtoticket`) | Bus | 1 | Enabled | https://avtoticket.uz/ | Title: *Продажа билетов Автовокзала*. |
| UzBUS (`uzbus`) | Bus | 1 | Enabled | Google Play listing `uz.dtc.autoTicketClientMobile` | Store listing only; no custom app URL schemes. |
| Tashkent Bus Station (`tashkent-bus-station`) | Bus | 0 | **Disabled** | — | avtovokzal.uz loads (*Toshkent Avtovokzali*); ownership and booking not yet verified. |
| ATTO (`atto`) | Bus, train | 1 | Enabled, **not a route option** | https://atto.uz/en | Same rail/bus inventory as the operators, so it is not shown per route (no duplicates). |
| Yandex Go (`yandex-go`) | Taxi | 1 | Enabled | https://go.yandex/ru_uz/ | Route deep links need partner terms (tracking id); not used. Intercity coverage and fares not assumed. |
| inDrive City to City (`indrive`) | Taxi / shared | 1 | Enabled | https://indrive.com/intercity-rides | intercity.indrive.com forwards here. A request is not a confirmed ride. |
| RideUz (`rideuz`) | Taxi / shared | 1 | Enabled | https://rideuz.app/en/ | A request is not a confirmed booking. |

## Information and data resources (level 0, no booking action)

| Resource (id) | Status | Website |
|---|---|---|
| UZTRANS (`uztrans`) | Listed | https://uztrans.uz/en |
| Ministry of Transport (`mintrans`) | Listed | https://gov.uz/en/mintrans |
| Digital Transport Center (`dtransport`) | **Disabled** (did not respond) | https://www.dtransport.uz/ |
| Uzbekistan Open Data Portal (`data-egov`) | Listed | https://data.egov.uz/ |

## What T-Port shows

* **Search results** keep two categories apart: *journeys* (only from data sources, labelled; today
  only the demo dataset in development) and *Search directly with providers* (these cards). The
  cards always show **Check with provider**, **Price unavailable** and **Coverage not confirmed**.
  They are listed in a fixed order (train, flight, bus, taxi), never ranked by price or time.
* **Region pages** show the same cards under *Getting to …*.
* **/providers** lists every entry, including disabled ones (without links).
* **T-AI** names providers from this directory only. When no source covers a route it says:
  *"I cannot verify current prices or availability for this route yet. You can check the following
  transport providers: …"*

T-Port has no partnership with any of these companies, and the site says so next to the links.

## Changing an entry

Edit `directory.py`, re-check the URL by hand, update `LAST_CHECKED` and the table above. The test
suite (`tests/test_phase4_providers.py`) fails if an enabled link leaves its allowed hosts, if any
provider claims live prices/schedules/availability, or if a level rises above 1 without a data
agreement. See `provider-access-requirements.md` for raising a level.
