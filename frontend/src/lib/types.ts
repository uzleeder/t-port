// Mirrors the FastAPI response schemas (see /docs on the API).

export type Mode = "train" | "bus" | "flight" | "taxi";
export const ALL_MODES: Mode[] = ["train", "bus", "flight", "taxi"];
export type SortKey = "recommended" | "price" | "duration" | "departure" | "transfers";
export type FreshnessLevel = "fresh" | "stale" | "unknown" | "expired";
export type PriceType = "confirmed" | "indicative" | "estimated" | "demo";

export interface Location {
  id: string;
  name: string;
  country_code: string;
  region: string;
  timezone: string;
  latitude: number | null;
  longitude: number | null;
  aliases: string[];
}

export interface Station {
  id: string;
  name: string;
  kind: string;
  code: string | null;
}

export interface Page<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}

export interface Fare {
  name: string;
  price: string;
  price_max: string | null;
  currency: string;
  is_estimate: boolean;
}

export interface Leg {
  mode: Mode;
  operator: string;
  service_code: string;
  schedule_type: "scheduled" | "on_demand";
  origin: Station;
  destination: Station;
  departure_utc: string | null;
  arrival_utc: string | null;
  departure_local: string | null;
  arrival_local: string | null;
  duration_minutes: number;
  fares: Fare[];
  freshness: FreshnessLevel;
  timetable_freshness: FreshnessLevel;
  price_freshness: FreshnessLevel;
  price_type: PriceType;
  provider: Provider | null;
  retrieved_at: string;
  source_updated_at: string | null;
}

export interface Journey {
  id: string;
  modes: Mode[];
  transfers: number;
  price: string;
  price_max: string | null;
  currency: string;
  is_price_estimate: boolean;
  travel_minutes: number;
  total_minutes: number;
  departure_utc: string | null;
  arrival_utc: string | null;
  freshness: FreshnessLevel;
  is_demo: boolean;
  booking_url: string | null;
  notes: string[];
  legs: Leg[];
  transfer_checks?: TransferCheck[];
  price_type: PriceType;
  booking_note: string | null;
}

export interface TransferCheck {
  at_location_id: string;
  from_station: string;
  to_station: string;
  station_change: boolean;
  connection_minutes: number;
  minimum_minutes: number;
  guaranteed: boolean;
}

export interface Provider {
  id: string;
  name: string;
  is_demo: boolean;
  attribution: string;
}

export interface Source {
  provider: Provider;
  ok: boolean;
  retrieved_at: string | null;
  freshness: FreshnessLevel | null;
  error: string | null;
}

export interface SearchResponse {
  query: {
    origin: Location;
    destination: Location;
    date: string;
    modes: Mode[];
    sort: SortKey;
    max_price: string | null;
  };
  items: Journey[];
  total: number;
  page: number;
  page_size: number;
  summary: {
    cheapest_id: string | null;
    fastest_id: string | null;
    earliest_id: string | null;
    min_price: string | null;
    max_price: string | null;
    count_by_mode: Record<string, number>;
  };
  sources: Source[];
  excluded: {
    missing_offers: number;
    expired_data: number;
    already_departed: number;
    over_budget: number;
    outside_time_window: number;
  };
  warnings: string[];
  contains_demo_data: boolean;
  /** Phase 4: "search directly with providers" cards. Never journeys: no price, time or seats. */
  provider_options?: ProviderOption[];
  coverage?: SearchCoverage | null;
  access_notes?: string[];
}

export interface ProviderOption {
  provider_id: string;
  provider_name: string;
  provider_type: string;
  transport_modes: Mode[];
  description: string;
  action_label: string;
  url: string;
  website_domain: string;
  integration_level: number;
  data_status: "check_with_provider" | string;
  coverage: "confirmed" | "not_confirmed";
  coverage_note: string;
}

export interface SearchCoverage {
  verified_sources: number;
  live_data: boolean;
  demo_data: boolean;
  note: string;
}

export interface DirectoryProvider {
  id: string;
  display_name: string;
  transport_modes: Mode[];
  provider_type: string;
  official_website: string;
  website_domain: string;
  booking_url: string | null;
  application_url: string | null;
  action_label: string | null;
  description: string;
  integration_level: number;
  integration_level_name: string;
  enabled: boolean;
  operational_status: string;
  authorization_status: string;
  coverage_note: string;
  attribution_text: string;
  last_verified_at: string;
  supports_live_prices: boolean;
  notes: string[];
}

export interface Airport {
  iata: string;
  name: string;
  city: string;
  location_id: string;
}

export interface RegionDetail {
  id: string;
  name: string;
  names: { en: string; uz: string; ru: string };
  search_location_id: string;
  airports: Airport[];
  nearby_airports: Airport[];
  access_note: string;
  providers: ProviderOption[];
  rail_note: string;
}

export interface JourneyDetail {
  journey: Journey;
  origin: Location;
  destination: Location;
}

export interface ApiErrorBody {
  error: { code: string; message: string; details: { field?: string; message: string }[] };
}

export interface CompareItem {
  id: string;
  available: boolean;
  reason: string | null;
  journey: Journey | null;
  origin: Location | null;
  destination: Location | null;
}

export interface CompareResponse {
  items: CompareItem[];
  best: {
    cheapest: string[];
    fastest: string[];
    fewest_transfers: string[];
    earliest_departure: string[];
    earliest_arrival: string[];
  };
  caveats: string[];
}

export interface BookingInfo {
  journey_id: string;
  bookable: boolean;
  reason: string | null;
  provider: Provider | null;
  booking_host: string | null;
  price: string;
  price_max: string | null;
  currency: string;
  price_type: PriceType;
  price_retrieved_at: string | null;
  leg_journey_ids: string[];
}
