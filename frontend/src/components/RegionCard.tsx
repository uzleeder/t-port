import Image from "next/image";
import Link from "next/link";
import { Icon } from "./Icons";
import { T } from "./T";
import { REGION_TEXT } from "@/lib/i18n";
import { regionHref, regionPlaces, type UzRegion } from "@/lib/regions";

/** Full-bleed regional illustration with a floating frosted glass tag. */
export function RegionCard({ region: r, sizes, wide = false }: { region: UzRegion; sizes: string; wide?: boolean }) {
  const places = regionPlaces(r.key);
  const text = REGION_TEXT[r.key];
  return (
    <Link
      href={regionHref(r.key)}
      className={`region-tile group relative isolate block aspect-[16/10] min-h-[210px] overflow-hidden rounded-[20px] focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-sky sm:aspect-video ${wide ? "xl:aspect-[32/9]" : ""}`}
    >
      <Image src={`/images/regions/${r.key}.webp`} alt="" fill sizes={sizes}
        className="object-cover transition-transform duration-700 motion-safe:group-hover:scale-[1.04]" />
      <span className="art-badge absolute left-3 top-3 rounded-full bg-[#001b48]/65 px-2.5 py-1 text-[10px] font-medium text-white ring-1 ring-white/20 backdrop-blur-md">
        <T k="explore.illus" />
      </span>
      {/* Floating glass tag, inset from the card edges. */}
      <span className="region-tag absolute inset-x-2.5 bottom-2.5 flex items-center gap-3 rounded-2xl py-2 pl-2 pr-2.5 text-white">
        <span className="region-tag-icon grid h-11 w-11 shrink-0 place-items-center rounded-full">
          <Icon name={r.icon} className="h-6 w-6" strokeWidth={1.4} />
        </span>
        <span className="min-w-0 flex-1">
          <span className="block truncate text-[1.05rem] font-bold leading-tight tracking-tight"><T tr={text.name} /></span>
          <span className="region-description mt-0.5 block truncate text-[13px] leading-snug text-white/90"><T tr={text.desc} /></span>
          <span className="sr-only">{places.map(p => p.name).join(" · ")}</span>
        </span>
        <span aria-hidden="true" className="region-tag-arrow grid h-8 w-8 shrink-0 place-items-center rounded-full border-[1.5px] border-white/80 bg-white/10 transition-colors group-hover:bg-white/30">
          <Icon name="arrowRight" className="h-4 w-4" />
        </span>
      </span>
    </Link>
  );
}
