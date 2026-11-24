"use client";

import { useSyncExternalStore } from "react";
import { Icon } from "./Icons";
import { ModeIcon } from "./ModeIcon";
import { T } from "./T";
import {
  basketTotal,
  clearBasket,
  getServerSnapshot,
  getSnapshot,
  removeFromBasket,
  subscribe,
} from "@/lib/basket-store";
import { formatDateLong, formatMoney } from "@/lib/format";

/**
 * The Journey Basket on My Trips: a planning list, not a reservation. Each leg has its own
 * provider action; a total appears only for known, same-currency prices.
 */
export function JourneyBasket() {
  const legs = useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
  const total = basketTotal(legs);
  return (
    <section id="basket" aria-labelledby="basket-h" className="scroll-mt-24 space-y-3 rounded-3xl bg-surface p-4 shadow-soft sm:p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 id="basket-h" className="text-xl font-semibold">
          <T k="basket.title" /> {legs.length > 0 && <span className="text-muted">({legs.length})</span>}
        </h2>
        {legs.length > 0 && (
          <button type="button" onClick={clearBasket} className="text-sm text-muted underline hover:text-ink">
            <T k="basket.clear" />
          </button>
        )}
      </div>
      {legs.length === 0 ? (
        <p className="text-sm text-muted">
          <T k="basket.empty" />
        </p>
      ) : (
        <ol className="space-y-2">
          {legs.map((l, i) => (
            <li key={l.id} className="flex flex-wrap items-center gap-3 rounded-2xl bg-card px-3 py-3">
              <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-surface-2 text-sky" aria-hidden="true">
                {l.mode ? <ModeIcon mode={l.mode} className="h-5 w-5" /> : i + 1}
              </span>
              <span className="min-w-0 flex-1">
                <span className="block font-medium">
                  {l.from} → {l.to}
                </span>
                <span className="block text-xs text-muted">
                  {l.provider}
                  {l.date ? ` · ${formatDateLong(l.date)}` : ""}
                  {" · "}
                  {l.price !== null && l.currency ? (
                    <>
                      {formatMoney(l.price, l.currency)}
                      {l.priceType === "demo" ? " (demo)" : l.priceType === "indicative" ? " (indicative)" : ""}
                    </>
                  ) : (
                    <T k="status.noPrice" />
                  )}
                </span>
              </span>
              <a
                href={l.url}
                target={l.url.startsWith("/journeys/") ? undefined : "_blank"}
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1 rounded-full bg-blue px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-hover"
              >
                {l.url.startsWith("/journeys/") ? "View details" : <T k="basket.open" />}{" "}
                <Icon name="arrowUpRight" className="h-3.5 w-3.5" />
              </a>
              <button
                type="button"
                onClick={() => removeFromBasket(l.id)}
                className="rounded-full px-2 py-1 text-sm text-muted hover:text-danger"
              >
                <T k="basket.remove" />
              </button>
            </li>
          ))}
        </ol>
      )}
      {legs.length > 0 && (
        <p className="text-sm font-medium" role="status">
          {total.kind === "full" && (
            <>
              <T k="basket.total" />: {formatMoney(total.amount, total.currency)}
            </>
          )}
          {total.kind === "partial" && (
            <>
              <T k="basket.partial" /> ({formatMoney(total.amount, total.currency)})
            </>
          )}
          {total.kind === "none" && <T k="basket.noTotal" />}
          {total.kind === "mixed" && <T k="basket.mixed" />}
        </p>
      )}
      <p className="text-xs text-muted">
        <T k="basket.disclaimer" />
      </p>
    </section>
  );
}
