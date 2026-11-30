"use client";

import Link from "next/link";
import { useSyncExternalStore } from "react";
import { Icon } from "./Icons";
import { ModeIcon } from "./ModeIcon";
import { T } from "./T";
import {
  addToBasket,
  getServerSnapshot,
  getSnapshot,
  subscribe,
  type BasketLeg,
} from "@/lib/basket-store";
import { MODE_LABEL } from "@/lib/format";
import type { Key } from "@/lib/i18n";
import type { ProviderOption } from "@/lib/types";

/** Consistent data-status pill. Green is reserved for "Live data" from an authorised source. */
export function DataStatus({ k, tone = "neutral" }: { k: Key; tone?: "neutral" | "warn" | "live" }) {
  const cls =
    tone === "live"
      ? "bg-success/10 text-success ring-success/30"
      : tone === "warn"
        ? "bg-gold/10 text-gold ring-gold/30"
        : "bg-surface-2 text-muted ring-line";
  return (
    <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-semibold ring-1 ${cls}`}>
      <T k={k} />
    </span>
  );
}

export function BasketButton({ leg, small = false }: { leg: BasketLeg; small?: boolean }) {
  const legs = useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
  const added = legs.some((l) => l.id === leg.id);
  return (
    <button
      type="button"
      onClick={() => addToBasket(leg)}
      disabled={added}
      aria-pressed={added}
      className={`inline-flex items-center gap-1.5 rounded-full font-medium ring-1 ring-line hover:bg-surface-2 disabled:opacity-70 ${
        small ? "px-2 py-0.5 text-xs" : "px-3 py-2 text-sm"
      }`}
    >
      <Icon name={added ? "check" : "bookmark"} className={small ? "h-3 w-3" : "h-4 w-4"} />
      <T k={added ? "basket.added" : "basket.add"} />
    </button>
  );
}

/**
 * Category B of the search results: official provider websites and apps for the route. These
 * carry no price, time or availability and are listed in a fixed order, never ranked by anything
 * T-Port doesn't know.
 */
export function ProviderOptions({
  options,
  from,
  to,
  date,
  headingLevel = 2,
  basket = true,
}: {
  options: ProviderOption[];
  from: string;
  to: string;
  date: string | null;
  headingLevel?: 2 | 3;
  /** Offer "Add to basket" (needs a real from/to, so not on region pages). */
  basket?: boolean;
}) {
  if (!options.length) return null;
  const H = headingLevel === 2 ? "h2" : "h3";
  return (
    <section aria-labelledby="provider-options-h" className="space-y-3">
      <div className="px-1">
        <H id="provider-options-h" className="text-xl font-semibold">
          <T k="providers.title" />
        </H>
        <p className="mt-1 max-w-3xl text-sm text-muted">
          <T k="providers.sub" />
        </p>
      </div>
      <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {options.map((o) => (
          <li key={o.provider_id} className="flex flex-col gap-3 rounded-3xl bg-surface p-4 shadow-soft">
            <div className="flex items-start gap-3">
              <span className="grid h-11 w-11 shrink-0 place-items-center rounded-2xl bg-surface-2 text-sky" aria-hidden="true">
                <ModeIcon mode={o.transport_modes[0] ?? "train"} className="h-6 w-6" />
              </span>
              <div className="min-w-0">
                <h4 className="font-semibold leading-tight">{o.provider_name}</h4>
                <p className="text-xs text-muted">
                  {o.transport_modes.map((m) => MODE_LABEL[m]).join(" · ")} · {o.website_domain}
                </p>
              </div>
            </div>
            {o.description && <p className="text-sm text-muted">{o.description}</p>}
            <div className="flex flex-wrap gap-1.5">
              <DataStatus k="status.check" />
              <DataStatus k="status.noPrice" />
              {o.coverage !== "confirmed" && <DataStatus k="status.coverage" tone="warn" />}
            </div>
            <div className="mt-auto flex flex-wrap items-center gap-2 pt-1">
              <a
                href={o.url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 rounded-full bg-blue px-4 py-2 text-sm font-medium text-white hover:bg-blue-hover"
              >
                {o.action_label} <Icon name="arrowUpRight" className="h-4 w-4" />
                <span className="sr-only">(opens {o.website_domain} in a new tab)</span>
              </a>
              {basket && (
              <BasketButton
                leg={{
                  id: `provider:${o.provider_id}:${from}:${to}:${date ?? ""}`,
                  from,
                  to,
                  date,
                  mode: o.transport_modes[0] ?? null,
                  provider: o.provider_name,
                  url: o.url,
                  price: null,
                  currency: null,
                  priceType: null,
                }}
              />
              )}
            </div>
          </li>
        ))}
      </ul>
      <p className="px-1 text-xs text-muted">
        <T k="providers.noPartner" />{" "}
        <Link href="/providers" className="text-sky underline">
          <T k="providers.directory" />
        </Link>
      </p>
    </section>
  );
}
