import type { ProviderOption, SearchResponse } from "./types";

/** A place from T-AI's knowledge (quoted from the place-card pack, with its sources). */
export interface PlaceAnswer {
  key: string;
  region: string;
  region_name: string;
  kind: string;
  name: string;
  area: string;
  category: string;
  history: string;
  see: string;
  tip: string;
  sources: { label: string; url: string }[];
  image: string;
  explore_url: string;
  city_id: string;
  city_name: string;
}

export interface InterpretResponse {
  assistant: string;
  language: "en" | "uz";
  engine: string;
  fallback_used: boolean;
  intent: {
    origin_id: string | null;
    destination_id: string | null;
    travel_date: string | null;
    modes: string[];
    budget_preference: string;
    max_price: string | null;
    time_preference: string;
    sort: string;
    depart_after: string | null;
    depart_before: string | null;
    arrive_before: string | null;
    max_transfers: number;
    transfer_preference: string;
    prefer_modes: string[];
    compare_modes: boolean;
  };
  needs_clarification: boolean;
  clarification: string | null;
  search_query: string | null;
  explanation: string | null;
  results: SearchResponse | null;
  answer: string | null;
  places: PlaceAnswer[];
  disclaimer: string;
  understanding?: Understanding | null;
  /** Conversation memory: send it back as `context` with the next message. */
  state?: ConversationState | null;
  trip?: TripSummary | null;
  quick_replies?: Choice[];
  /** Trips abroad: providers to check directly (no data, coverage not confirmed). */
  provider_options?: ProviderOption[];
  /** Day-by-day plan from T-Port's regional guide (sourced places only). */
  itinerary?: Itinerary | null;
  /** Known costs only; everything else is marked unknown. Currencies are never converted. */
  budget?: TripBudget | null;
}

export interface PlanStop {
  slug: string;
  name: string;
  category: "heritage" | "culture" | "outdoors";
  text: string;
  source: string;
  location: string | null;
  outing: boolean;
  explore_url: string;
}

export interface Itinerary {
  region_id: string;
  region: string;
  basis: "owner_route" | "guide";
  intro: string;
  days: { number: number; date: string | null; kind: "route" | "guide" | "outing" | "free"; label: string; options: boolean; stops: PlanStop[] }[];
  more: PlanStop[];
  notes: string[];
}

export interface Money {
  amount: string;
  currency: string;
  text: string;
}

export interface TripBudget {
  lines: { category: string; label: string; status: "counted" | "range" | "excluded" | "unknown"; amount: string | null; currency: string | null; detail: string }[];
  totals: Money[];
  budget: Money | null;
  remaining: Money | null;
  notes: string[];
}

/** Opaque to the page except for display; the server re-validates it on every message. */
export type ConversationState = Record<string, unknown> & { pending?: string | null; turns?: number };

/** What T-AI understood about the trip so far (only stated values). */
export interface TripSummary {
  origin: string | null;
  destination: string | null;
  start_date: string | null;
  end_date: string | null;
  days: number | null;
  nights: number | null;
  calendar_days: number | null;
  travellers: { adults: number | null; children: number | null; child_ages: number[]; people: number | null; family: boolean };
  budget: { amount: string; currency: string; excludes: string[] } | null;
  interests: string[];
  stay: string[];
  plan_requested: boolean;
  notes: string[];
  missing: string[];
  itinerary_available: boolean;
}

/** What T-AI read: the original is unchanged; each place correction has a confidence. */
export interface Understanding {
  original: string;
  normalized: string;
  corrected: string;
  language: string;
  language_confidence: number;
  mixed_languages: string[];
  reply_language: "en" | "uz" | "ru";
  corrections: {
    original: string;
    corrected: string;
    location_id: string;
    confidence: number;
    action: "auto" | "suggest";
    role: string | null;
  }[];
  suggested_text: string | null;
  ambiguous: { word: string; candidates: { id: string; name: string; replacement: string }[] }[];
}

export interface Choice {
  label: string;
  text: string; // sent as the next request when chosen
}

const YES = { en: "Yes", uz: "Ha", ru: "Да" } as const;

/** Buttons for a T-AI confirmation question: accept the suggestion, or pick one of the places. */
export function confirmChoices(u: Understanding | null | undefined): Choice[] {
  if (!u) return [];
  if (u.ambiguous.length) {
    const { word, candidates } = u.ambiguous[0];
    return candidates.map((c) => ({ label: c.name, text: u.corrected.replace(word, c.replacement) }));
  }
  if (u.suggested_text) return [{ label: `${YES[u.reply_language]}: ${u.suggested_text}`, text: u.suggested_text }];
  return [];
}

/** "Toshkntdan → Toshkentdan" for corrections T-AI applied on its own (shown, never hidden). */
export function appliedCorrections(u: Understanding | null | undefined): string[] {
  return (u?.corrections ?? []).filter((c) => c.action === "auto").map((c) => `${c.original} → ${c.corrected}`);
}

/** Short, factual chips describing how the request was understood (validated values only). */
export function understoodAs(intent: InterpretResponse["intent"]): string[] {
  const chips: string[] = [];
  if (intent.modes.length) chips.push(intent.modes.join(" or "));
  if (intent.prefer_modes.length) chips.push(`prefer ${intent.prefer_modes.join(" or ")}`);
  if (intent.arrive_before) chips.push(`arrive by ${intent.arrive_before}`);
  if (intent.depart_after) chips.push(`leave after ${intent.depart_after}`);
  if (intent.depart_before) chips.push(`leave before ${intent.depart_before}`);
  if (intent.max_transfers === 0) chips.push("direct only");
  else if (intent.transfer_preference === "fewest") chips.push("fewest changes");
  else if (intent.max_transfers === 2) chips.push("up to 2 changes");
  if (intent.max_price) chips.push(`max ${Number(intent.max_price).toLocaleString("en-US")} UZS`);
  if (intent.compare_modes) chips.push("compare modes");
  return chips;
}
