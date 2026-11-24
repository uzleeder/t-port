import type { Metadata } from "next";
import { Suspense } from "react";
import { Icon } from "@/components/Icons";
import { ModeIcon } from "@/components/ModeIcon";
import { StateMessage } from "@/components/Notices";
import { PageBanner } from "@/components/PageBanner";
import { DataStatus } from "@/components/ProviderOptions";
import { T } from "@/components/T";
import { MODE_LABEL } from "@/lib/format";
import { serverApi } from "@/lib/server-api";
import type { DirectoryProvider } from "@/lib/types";

export const metadata: Metadata = { title: "Transport providers" };

const GROUPS: { title: string; types: string[] }[] = [
  { title: "Rail", types: ["railway_operator"] },
  { title: "Airlines and flight search", types: ["airline", "metasearch"] },
  { title: "Intercity buses", types: ["bus_ticketing", "bus_station"] },
  { title: "Taxis and shared rides", types: ["taxi", "shared_ride"] },
  { title: "Transport apps", types: ["multimodal_app"] },
  { title: "Official information and open data", types: ["government_resource", "open_data"] },
];

export default function ProvidersPage() {
  return (
    <div className="mx-auto max-w-[80rem] space-y-6 px-3 py-4 sm:px-6 lg:px-0 lg:py-0">
      <PageBanner
        icon="route"
        title="Transport"
        accent="providers"
        subtitle="Official websites and apps for trains, flights, buses and taxis in Uzbekistan."
      />
      <p className="rounded-2xl bg-surface p-4 text-sm text-muted shadow-soft">
        <T k="providers.noPartner" /> No provider shares live prices or timetables with T-Port yet, so every
        link opens the provider&apos;s own site, where you check times, fares and seats.
      </p>
      <Suspense fallback={<div className="h-64 animate-pulse rounded-3xl bg-surface" />}>
        <Directory />
      </Suspense>
    </div>
  );
}

async function Directory() {
  let providers: DirectoryProvider[];
  try {
    providers = await serverApi<DirectoryProvider[]>("/api/v1/providers?include_disabled=true");
  } catch {
    return (
      <StateMessage title="The provider list is unavailable right now" tone="error">
        <p>Try again shortly.</p>
      </StateMessage>
    );
  }
  return (
    <div className="space-y-8">
      {GROUPS.map((g) => {
        const list = providers.filter((p) => g.types.includes(p.provider_type));
        if (!list.length) return null;
        return (
          <section key={g.title} aria-labelledby={`g-${g.types[0]}`} className="space-y-3">
            <h2 id={`g-${g.types[0]}`} className="px-1 text-xl font-semibold">
              {g.title}
            </h2>
            <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
              {list.map((p) => (
                <ProviderCard key={p.id} p={p} />
              ))}
            </ul>
          </section>
        );
      })}
      <p className="px-1 text-xs text-muted">
        Links were checked on {providers[0]?.last_verified_at ?? "—"}. Integration level: 0 directory only, 1 public
        website or app, 2 route links, 3 authorised timetables, 4 authorised live offers.
      </p>
    </div>
  );
}

function ProviderCard({ p }: { p: DirectoryProvider }) {
  const link = p.booking_url ?? (p.enabled && p.operational_status !== "unreachable" ? p.official_website : null);
  return (
    <li className={`flex flex-col gap-3 rounded-3xl bg-surface p-4 shadow-soft ${p.enabled ? "" : "opacity-75"}`}>
      <div className="flex items-start gap-3">
        <span className="grid h-11 w-11 shrink-0 place-items-center rounded-2xl bg-surface-2 text-sky" aria-hidden="true">
          {p.transport_modes.length === 1 ? (
            <ModeIcon mode={p.transport_modes[0]} className="h-6 w-6" />
          ) : (
            <Icon name="route" className="h-6 w-6" />
          )}
        </span>
        <div className="min-w-0">
          <h3 className="font-semibold leading-tight">{p.display_name}</h3>
          <p className="text-xs text-muted">
            {p.transport_modes.length === 1 ? MODE_LABEL[p.transport_modes[0]] : "Several modes"} · {p.website_domain}
          </p>
        </div>
      </div>
      {p.description && <p className="text-sm text-muted">{p.description}</p>}
      <div className="flex flex-wrap gap-1.5">
        <DataStatus k="status.check" />
        <span className="inline-flex items-center rounded-full bg-surface-2 px-2 py-0.5 text-[11px] font-semibold text-muted ring-1 ring-line">
          Level {p.integration_level}
        </span>
        {!p.enabled && (
          <span className="inline-flex items-center rounded-full bg-gold/10 px-2 py-0.5 text-[11px] font-semibold text-gold ring-1 ring-gold/30">
            {p.operational_status === "unreachable" ? "Not reachable when checked" : "Not yet verified"}
          </span>
        )}
      </div>
      {p.notes.length > 0 && <p className="text-xs text-muted">{p.notes[0]}</p>}
      <div className="mt-auto pt-1">
        {link ? (
          <a
            href={link}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-full bg-blue px-4 py-2 text-sm font-medium text-white hover:bg-blue-hover"
          >
            {p.action_label ?? <T k="providers.website" />} <Icon name="arrowUpRight" className="h-4 w-4" />
          </a>
        ) : (
          <p className="text-sm text-muted">No link until the service is verified.</p>
        )}
      </div>
    </li>
  );
}
