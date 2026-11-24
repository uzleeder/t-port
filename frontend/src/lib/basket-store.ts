/**
 * Journey Basket: a planning list of transport legs (e.g. Tashkent → Samarkand by train, then
 * Samarkand → Bukhara by bus). It is not a reservation: every leg is booked separately with its
 * provider, and T-Port never takes payment or issues tickets. Kept in localStorage on this
 * device only, read through useSyncExternalStore.
 *
 * A leg's price is stored only when the search showed one (from a data source); provider links
 * have no price, so their legs stay "price unknown". Totals add up only known, same-currency
 * prices, and say so when the total is partial.
 */
import type { Mode } from "./types";

export const MAX_LEGS = 12;
const KEY = "tport.basket";

export interface BasketLeg {
  id: string;
  from: string; // place names as shown in the search
  to: string;
  date: string | null; // YYYY-MM-DD, when chosen
  mode: Mode | null;
  provider: string; // display name
  /** Provider page or journey booking hand-off. Always a URL T-Port itself produced. */
  url: string;
  price: string | null; // decimal string; null when unknown
  currency: string | null;
  priceType: string | null; // confirmed | indicative | estimated | demo
}

export type BasketTotal =
  | { kind: "empty" }
  | { kind: "none" } // no leg has a known price
  | { kind: "full"; amount: number; currency: string }
  | { kind: "partial"; amount: number; currency: string; unknown: number }
  | { kind: "mixed" }; // known prices in different currencies cannot be added

/** Adds a leg unless an identical one (same id) is already there or the basket is full. */
export function addLeg(legs: BasketLeg[], leg: BasketLeg, max = MAX_LEGS): BasketLeg[] {
  if (legs.some((l) => l.id === leg.id) || legs.length >= max) return legs;
  return [...legs, leg];
}

export function removeLeg(legs: BasketLeg[], id: string): BasketLeg[] {
  return legs.filter((l) => l.id !== id);
}

/** Total of known prices. Demo prices are never added to a total. */
export function basketTotal(legs: BasketLeg[]): BasketTotal {
  if (!legs.length) return { kind: "empty" };
  const priced = legs.filter((l) => l.price !== null && l.currency && l.priceType !== "demo");
  if (!priced.length) return { kind: "none" };
  const currencies = new Set(priced.map((l) => l.currency));
  if (currencies.size > 1) return { kind: "mixed" };
  const amount = priced.reduce((sum, l) => sum + Number(l.price), 0);
  const currency = priced[0].currency as string;
  const unknown = legs.length - priced.length;
  return unknown ? { kind: "partial", amount, currency, unknown } : { kind: "full", amount, currency };
}

/** Only keep well-formed legs whose link is https or a T-Port journey page (others are dropped). */
export function sanitize(raw: unknown): BasketLeg[] {
  if (!Array.isArray(raw)) return [];
  const ok = (v: unknown, n = 200) => typeof v === "string" && v.length <= n;
  return raw
    .filter(
      (l): l is BasketLeg =>
        !!l &&
        typeof l === "object" &&
        ok(l.id, 300) &&
        ok(l.from) &&
        ok(l.to) &&
        ok(l.provider) &&
        ok(l.url, 600) &&
        (l.url.startsWith("https://") || l.url.startsWith("/api/v1/journeys/") || l.url.startsWith("/journeys/")) &&
        (l.price === null || /^\d+(\.\d+)?$/.test(String(l.price))),
    )
    .slice(0, MAX_LEGS);
}

let cache: BasketLeg[] | null = null;
const listeners = new Set<() => void>();
const EMPTY: BasketLeg[] = [];

function read(): BasketLeg[] {
  if (cache) return cache;
  try {
    cache = sanitize(JSON.parse(localStorage.getItem(KEY) ?? "[]"));
  } catch {
    cache = [];
  }
  return cache;
}

function write(legs: BasketLeg[]): void {
  cache = legs;
  try {
    localStorage.setItem(KEY, JSON.stringify(legs));
  } catch {
    // Storage unavailable (private mode): the basket still works for this page view.
  }
  listeners.forEach((l) => l());
}

export function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export const getSnapshot = read;
export const getServerSnapshot = (): BasketLeg[] => EMPTY;

export const addToBasket = (leg: BasketLeg) => write(addLeg(read(), leg));
export const removeFromBasket = (id: string) => write(removeLeg(read(), id));
export const clearBasket = () => write([]);
