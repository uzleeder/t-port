# Booking redirect architecture

_Phase 4_

T-Port sends travellers to providers in two ways. In both, **the server decides the destination**;
the browser only names a provider or a journey, never a URL, so T-Port cannot be used as an open
redirect.

## 1. Provider links (level 1, public websites)

```
GET /api/v1/providers                       directory (enabled; ?include_disabled=true for all)
GET /api/v1/providers/{provider_id}         one entry
GET /api/v1/providers/{provider_id}/booking-link            -> JSON {url, host, action_label, kind}
GET /api/v1/providers/{provider_id}/booking-link?redirect=1 -> 303 to the same URL
```

The URL comes from `directory.py` and must pass `validate_booking_url()`:

* `https` only; no user name or password in the URL; port 443 only;
* host exactly in the provider's `booking_hosts` (subdomains only when listed as `.example.com`),
  so `eticket.railway.uz.evil.example` and `evil-railway.uz` are rejected;
* provider enabled, level ≥ 1, not marked unreachable.

Unknown provider → 404. Disabled, directory-only or unreachable provider → **409
`provider_not_bookable`**. Query parameters such as `?url=` or `?next=` are ignored. The 303 sends
`Referrer-Policy: no-referrer`. No session token, passport, payment or personal data is ever added
to a provider URL.

Search responses and region pages embed the same validated URLs (`provider_options[].url`), and the
website renders them as ordinary external links (`target=_blank`, `rel=noopener noreferrer`).

## 2. Journey hand-off (existing, for data-source journeys)

`GET /api/v1/journeys/{id}/booking` and `/journeys/{id}/book` (unchanged from Phase 3) re-fetch the
journey from its source, refuse demo or expired data, check the offer's booking URL against that
source's allowed hosts, log the hand-off and answer 303. Multi-leg journeys are booked per leg.

## Journey basket

A planning list stored in the browser (`localStorage`, this device only). Each leg keeps:
places, date, mode, provider name, the link T-Port produced (provider URL, journey hand-off or
journey page), and a price only if a data source reported one. Stored legs are re-validated on
load: only `https://` links or T-Port's own `/journeys/` and `/api/v1/journeys/` paths survive.

Totals are shown only for known, same-currency, non-demo prices; otherwise the basket says *partial
total* or *no total*. It always shows: *"Tickets are purchased separately through the transport
providers. Connections are not guaranteed unless explicitly confirmed by the provider."* The basket
reserves nothing, takes no payment and issues no tickets.

## Tests

`backend/tests/test_phase4_providers.py` (allow-list, 404/409, ignored `?url=`, 303 target) and
`frontend/e2e/phase4.spec.ts` (links, `rel`, basket, 409 from the API).
