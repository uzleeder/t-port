import { Icon } from "./Icons";
import { PlaceCarousel, type CarouselPlace } from "./PlaceCarousel";
import { REGION_TEXT } from "@/lib/i18n";
import { placeSearchHref, type ExplorePlace } from "@/lib/explore";
import { PLACE_DESCRIPTIONS } from "@/lib/place-descriptions";
import { DETAIL_GUIDE_SLUG, REGION_GUIDE, type GuideCategory } from "@/lib/region-guide";
import { regionByKey, regionPlaces } from "@/lib/regions";

/** The detailed write-up of an Explore place, shown in its carousel card's expanded view. */
function detailOf(p: ExplorePlace, regionLabel: string): NonNullable<CarouselPlace["detail"]> {
  return {
    key: p.key,
    label: `${p.kind === "landmark" ? "Landmark" : "Destination"} · ${p.category}`,
    subtitle: `${p.nameUz !== p.name ? `${p.nameUz} · ` : ""}${p.area}`,
    history: p.history,
    see: p.see,
    tip: p.tip,
    sources: p.sources,
    journey: { href: placeSearchHref(p), city: p.cityName },
    // "Bukhara · Old City" is in Bukhara; "Tashkent Region · Bostanliq" is not in Tashkent.
    nearest: !p.area.split(" · ").includes(p.cityName),
    aura: { place: regionLabel.replace(/^Republic of /, "").replace(/ (Region|City)$/, ""), region: regionLabel },
  };
}

const KIND_CAT: Record<ExplorePlace["kind"], GuideCategory> = { landmark: "heritage", destination: "outdoors" };

/** "Places to explore" for one region: intro, suggested route, then every place as a 3D carousel. */
export function RegionGuide({ regionKey, regionName }: { regionKey: string; regionName: string }) {
  const guide = REGION_GUIDE[regionKey];
  const region = regionByKey(regionKey);
  if (!guide || !region) return null;

  // Guide places, each with its detailed Explore write-up where there is one; Explore places with
  // no guide entry are added as cards of their own so none is left out.
  const details = regionPlaces(regionKey);
  const bySlug = new Map(details.map((p) => [DETAIL_GUIDE_SLUG[p.key] ?? p.key, p]));
  const places: CarouselPlace[] = guide.places.map((g) => {
    const p = bySlug.get(g.slug);
    return p ? { ...g, detail: detailOf(p, region.region) } : { ...g };
  });
  for (const p of details) {
    if (guide.places.some((g) => g.slug === (DETAIL_GUIDE_SLUG[p.key] ?? p.key))) continue;
    places.push({
      slug: p.key,
      name: p.name,
      cat: KIND_CAT[p.kind],
      text: p.history,
      source: p.sources[0]?.url ?? "",
      image: p.image,
      detail: detailOf(p, region.region),
    });
  }
  // The owner's card descriptions: title, location line and the paragraph shown on the card.
  for (const place of places) {
    const d = PLACE_DESCRIPTIONS[`${regionKey}/${place.slug}`];
    if (!d) continue;
    place.name = d.name;
    place.location = d.location;
    place.about = d.about;
    place.aboutSource = d.source;
  }

  return (
    <section aria-labelledby="guide-h" className="space-y-6">
      <div className="rounded-3xl bg-surface p-5 shadow-soft sm:p-6">
        <h2 id="guide-h" className="text-2xl font-bold sm:text-3xl">
          Places to explore in {regionName}
        </h2>
        <p className="mt-2 max-w-3xl leading-relaxed text-muted">{guide.intro}</p>
        {guide.route && (
          <p className="mt-4 flex items-start gap-2 rounded-2xl bg-card px-4 py-3 text-sm">
            <Icon name="route" className="mt-0.5 h-4 w-4 shrink-0 text-sky" />
            <span>
              <span className="font-semibold">Suggested route. </span>
              {guide.route}
            </span>
          </p>
        )}
      </div>

      <PlaceCarousel places={places} regionKey={regionKey} regionName={regionName} label={REGION_TEXT[regionKey]} />
      <p className="px-1 text-xs text-muted">
        Pictures are illustrations by UzLeeder Studio, not photos. Opening hours, shows, workshops and road access change: confirm them
        locally before you travel.
      </p>
    </section>
  );
}
