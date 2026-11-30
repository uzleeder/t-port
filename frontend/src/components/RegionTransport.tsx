"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Icon } from "./Icons";
import { ProviderOptions } from "./ProviderOptions";
import { clientApi } from "@/lib/api";
import type { RegionDetail } from "@/lib/types";

/**
 * "Getting there" on a region page: airports by IATA code, a note on onward travel, a journey
 * search, and the providers to check, all from the API's trusted region and provider data.
 * Destination coverage (this page) is not live ticket coverage, and the section says so.
 */
export function RegionTransport({ regionKey, regionName }: { regionKey: string; regionName: string }) {
  const [data, setData] = useState<RegionDetail | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let live = true;
    clientApi<RegionDetail>(`/api/v1/regions/${encodeURIComponent(regionKey)}`)
      .then((d) => live && setData(d))
      .catch(() => live && setFailed(true));
    return () => {
      live = false;
    };
  }, [regionKey]);

  return (
    <section aria-labelledby="getting-there-h" className="space-y-4">
      <div className="rounded-3xl bg-surface p-5 shadow-soft sm:p-6">
        <h2 id="getting-there-h" className="text-2xl font-bold sm:text-3xl">
          Getting to {regionName}
        </h2>
        {failed && <p className="mt-2 text-sm text-muted">Transport information is unavailable right now.</p>}
        {!data && !failed && <div className="mt-3 h-16 animate-pulse rounded-2xl bg-surface-2" />}
        {data && (
          <div className="mt-3 grid gap-4 md:grid-cols-[minmax(0,1fr)_auto] md:items-end">
            <div className="space-y-2 text-sm">
              <p className="flex flex-wrap items-center gap-x-2 gap-y-1">
                <Icon name="plane" className="h-4 w-4 text-sky" />
                {data.airports.length ? (
                  <span>
                    Airport{data.airports.length > 1 ? "s" : ""}:{" "}
                    {data.airports.map((a) => `${a.name} (${a.iata})`).join(", ")}
                  </span>
                ) : (
                  <span>No airport in the region.</span>
                )}
                {data.nearby_airports.length > 0 && (
                  <span className="text-muted">
                    {data.airports.length ? "Also nearby" : "Nearest"}:{" "}
                    {data.nearby_airports.map((a) => `${a.city} (${a.iata})`).join(", ")}
                  </span>
                )}
              </p>
              {data.access_note && <p className="text-muted">{data.access_note}</p>}
              <p className="text-muted">{data.rail_note}</p>
              <p className="text-xs text-muted">
                This page describes the destination. It does not mean live tickets are available on T-Port.
              </p>
            </div>
            <Link
              href={`/search?destination=${encodeURIComponent(data.search_location_id)}`}
              className="inline-flex items-center justify-center gap-1.5 rounded-full bg-blue px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-hover"
            >
              Search journeys <Icon name="arrowRight" className="h-4 w-4" />
            </Link>
          </div>
        )}
      </div>
      {data && <ProviderOptions options={data.providers} from="" to={regionName} date={null} headingLevel={3} basket={false} />}
    </section>
  );
}
