# Production launch checklist

_Phase 4. Engineering items are checked; the rest needs people outside the codebase._

## Must change before the next production deploy

- [ ] **Vercel / production environment: remove `TPORT_ENABLE_DEMO_PROVIDER=true`** (or set it to
      `false`). With Phase 4 the API refuses to start in production with the demo provider on.
      `deploy/vercel.env.example` is updated; the live project's variables are not.
- [ ] Expect search in production to show **no journeys** (no authorised source exists) and the
      *Search directly with providers* cards instead. Product copy and marketing must not promise
      live prices.

## Engineering (done in Phase 4)

- [x] Provider directory with explicit integration levels; all links checked 2026-11-24.
- [x] Server-resolved booking links with an allow-list; disabled providers refused (409).
- [x] Provider options returned apart from journeys; no prices, times or seats; fixed order.
- [x] Production guard: demo provider off by default in production and refused if turned on;
      synthetic booking and fault simulation already refused.
- [x] T-AI: explanations from search data only; provider names from the directory; the exact
      "cannot verify current prices" message when nothing covers the route.
- [x] 14 regions with airports and onward-travel notes; region pages link to search and providers.
- [x] Journey basket with separate provider actions, honest totals and the required disclaimer.
- [x] EN/UZ/RU for data-status labels, provider cards and basket.
- [x] Tests: backend 410, frontend unit 29, Playwright suite incl. `phase4.spec.ts`.

## Before public launch (not engineering)

- [ ] Data agreements (see `provider-access-requirements.md`); until then T-Port is a directory and
      planning tool, and must say so.
- [ ] Legal review for Uzbekistan: personal data law (localisation of citizens' data), consumer
      information rules, use of provider names and trademarks (no implied partnership; logos only
      with permission; neutral icons are used now).
- [ ] Privacy notice: provider links open third-party sites with their own privacy terms; T-Port
      adds no personal data to those links. The basket stays on the device.
- [ ] Re-check every directory URL and update `LAST_CHECKED` (monthly, and before launch).
- [ ] Monitoring: public-site reachability is separate from live-data health and from booking
      eligibility. Only the existing data-source health (`/health/providers`) is automated; a
      scheduled link check for the directory is still to build.
- [ ] Premium features (AI planning, price alerts) stay separate from transport payments; no
      ads, commissions or markups without product-owner approval.
