import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Icon } from "@/components/Icons";
import { PageBanner } from "@/components/PageBanner";
import { RegionGuide } from "@/components/RegionGuide";
import { RegionTransport } from "@/components/RegionTransport";
import { UZ_REGIONS, regionByKey, regionHref } from "@/lib/regions";

export function generateStaticParams() {
  return UZ_REGIONS.map((r) => ({ region: r.key }));
}

export async function generateMetadata({ params }: PageProps<"/explore/[region]">): Promise<Metadata> {
  const r = regionByKey((await params).region);
  return { title: r ? `${r.name} · Explore` : "Explore" };
}

export default async function RegionPage({ params }: PageProps<"/explore/[region]">) {
  const { region: key } = await params;
  const r = regionByKey(key);
  if (!r) notFound();
  const i = UZ_REGIONS.findIndex((x) => x.key === r.key);
  const prev = UZ_REGIONS[(i - 1 + UZ_REGIONS.length) % UZ_REGIONS.length];
  const next = UZ_REGIONS[(i + 1) % UZ_REGIONS.length];

  return (
    <div className="mx-auto max-w-[80rem] space-y-6 px-3 py-4 sm:px-6 lg:px-0 lg:py-0">
      <PageBanner
        title={r.name}
        subtitle={r.nameUz}
        icon={r.icon}
        back={{ href: "/explore", label: "Back to Explore" }}
      />

      <RegionGuide regionKey={r.key} regionName={r.name} />

      <RegionTransport regionKey={r.key} regionName={r.name} />

      <nav aria-label="Other regions" className="flex flex-wrap justify-between gap-3">
        <Link href={regionHref(prev.key)} className="inline-flex items-center gap-2 rounded-full bg-surface px-4 py-2 text-sm shadow-soft hover:text-sky">
          <Icon name="chevronLeft" className="h-4 w-4" /> {prev.name}
        </Link>
        <Link href="/explore" className="inline-flex items-center rounded-full bg-surface px-4 py-2 text-sm shadow-soft hover:text-sky">
          All regions
        </Link>
        <Link href={regionHref(next.key)} className="inline-flex items-center gap-2 rounded-full bg-surface px-4 py-2 text-sm shadow-soft hover:text-sky">
          {next.name} <Icon name="arrowRight" className="h-4 w-4" />
        </Link>
      </nav>
    </div>
  );
}
