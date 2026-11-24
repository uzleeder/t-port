import Link from "next/link";
import { Icon } from "../Icons";
import { T } from "../T";
import { RegionCard } from "../RegionCard";
import { UZ_REGIONS } from "@/lib/regions";

/** Fourteen linked regional panorama cards with frosted captions. */
export function ExploreUzbekistan() {
  return (
    <section id="explore" aria-labelledby="explore-h" className="scroll-mt-28">
      <div className="reveal mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 id="explore-h" className="text-3xl font-extrabold tracking-tight sm:text-5xl">
            <T k="explore.title" />
          </h2>
          <p className="mt-3 max-w-xl text-base text-muted sm:text-lg">
            <T k="explore.sub" />
          </p>
        </div>
        <Link href="/explore" className="inline-flex items-center gap-1.5 text-sm font-semibold text-gold hover:underline">
          <T k="explore.all" /> <Icon name="arrowRight" className="h-4 w-4" />
        </Link>
      </div>
      <div className="region-panel">
      <ul className="relative grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {UZ_REGIONS.map((r, i) => (
          <li key={r.key} className={`reveal ${i >= 12 ? "xl:col-span-2" : ""}`}>
            <RegionCard region={r} wide={i >= 12}
              sizes={i >= 12
                ? "(min-width: 1280px) 46rem, (min-width: 1024px) 30vw, (min-width: 640px) 46vw, 92vw"
                : "(min-width: 1280px) 22rem, (min-width: 1024px) 30vw, (min-width: 640px) 46vw, 92vw"} />
          </li>
        ))}
      </ul>
      </div>
    </section>
  );
}
