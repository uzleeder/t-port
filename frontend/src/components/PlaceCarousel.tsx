"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from "react";
import { AuraLink } from "./AuraLink";
import { Icon } from "./Icons";
import { T } from "./T";
import type { Tr } from "@/lib/i18n";
import type { GuideCategory, GuidePlace } from "@/lib/region-guide";

/** A guide place, with the detailed Explore write-up when the place has one. */
export interface CarouselPlace extends GuidePlace {
  /** From the owner's card descriptions (lib/place-descriptions.ts). */
  location?: string;
  about?: string;
  aboutSource?: string;
  detail?: {
    /** Explore place key; links to /explore/<region>#<key> open this card. */
    key: string;
    label: string;
    subtitle: string;
    history: string;
    see: string;
    tip: string;
    sources: { label: string; url: string }[];
    journey: { href: string; city: string };
    /** The journey city is only the nearest one T-Port routes to. */
    nearest: boolean;
    aura: { place: string; region: string };
  };
}

const CAT_LABEL: Record<GuideCategory, string> = {
  heritage: "Heritage",
  culture: "Museums & crafts",
  outdoors: "Bazaars, parks & nature",
};
const CAT_DOT: Record<GuideCategory, string> = { heritage: "#d6a23a", culture: "#8b6cf0", outdoors: "#2fae6a" };

const host = (url: string) => {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return url;
  }
};

/** Every source behind a place's text, once each: the description's, the write-up's, the guide's. */
function sourcesOf(p: CarouselPlace): { label: string; url: string }[] {
  const all = [
    ...(p.aboutSource ? [{ label: host(p.aboutSource), url: p.aboutSource }] : []),
    ...(p.detail?.sources ?? []),
    ...(p.source ? [{ label: host(p.source), url: p.source }] : []),
  ];
  return all.filter((s, i) => all.findIndex((x) => x.url === s.url) === i);
}

function PinIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-3.5 w-3.5 shrink-0" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M12 21s-7-5.6-7-11a7 7 0 1 1 14 0c0 5.4-7 11-7 11Z" />
      <circle cx="12" cy="10" r="2.5" />
    </svg>
  );
}

/** The expanded view: the owner's description, the full write-up when there is one, the guide tip. */
function PlaceDetails({ place: p, regionName }: { place: CarouselPlace; regionName: string }) {
  const d = p.detail;
  const ask = `/planner?ask=${encodeURIComponent(`Tell me about ${p.name}`)}`;
  return (
    <div className="space-y-4 p-5 sm:p-6">
      <div>
        <p className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-muted">
          <span className="h-2 w-2 rounded-full" style={{ background: CAT_DOT[p.cat] }} aria-hidden="true" />
          {d ? d.label : `${CAT_LABEL[p.cat]} · ${regionName}`}
        </p>
        <h3 id="place-dialog-h" className="mt-1 text-2xl font-bold sm:text-3xl">
          {p.name}
        </h3>
        {(d || p.location) && (
          <p className="mt-0.5 flex items-center gap-1.5 text-sm text-muted">
            {p.location && <PinIcon />}
            {p.location ?? d?.subtitle}
          </p>
        )}
      </div>
      {p.about && <p className="leading-relaxed">{p.about}</p>}
      {d && (
        <>
          <Para title="History & significance">{d.history}</Para>
          <Para title="What to see">{d.see}</Para>
          <Para title="Plan your visit">{d.tip}</Para>
        </>
      )}
      {p.text &&
        (p.about || d ? <Para title="T-Port travel tip">{p.text}</Para> : <p className="leading-relaxed text-muted">{p.text}</p>)}
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 pt-1">
        {d && (
          <Link
            href={d.journey.href}
            className="inline-flex items-center gap-1.5 rounded-full bg-blue px-4 py-2 text-sm font-medium text-white hover:bg-blue-hover"
          >
            Journeys to {d.journey.city} <Icon name="arrowRight" className="h-4 w-4" />
          </Link>
        )}
        <Link
          href={ask}
          className={
            d
              ? "inline-flex items-center gap-1.5 rounded-full px-4 py-2 text-sm font-medium ring-1 ring-violet/50 hover:bg-violet/10"
              : "inline-flex items-center gap-1.5 rounded-full bg-blue px-4 py-2 text-sm font-medium text-white hover:bg-blue-hover"
          }
        >
          <Icon name="sparkle" className="h-4 w-4" /> Ask T-AI about it
        </Link>
        {d && <AuraLink place={d.aura.place} region={d.aura.region} />}
      </div>
      {d?.nearest && (
        <p className="text-xs text-muted">
          {d.journey.city} is the nearest city T-Port finds journeys to; plan the last part of the trip separately.
        </p>
      )}
      <div className="border-t border-line pt-3">
        <h4 className="text-xs font-semibold uppercase tracking-wide text-muted">Sources</h4>
        <ul className="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-sm">
          {sourcesOf(p).map((s) => (
            <li key={s.url}>
              <a href={s.url} target="_blank" rel="noopener noreferrer" className="text-sky underline">
                {s.label}
              </a>
            </li>
          ))}
        </ul>
      </div>
      <p className="text-xs text-muted">
        {p.image ? "The picture is an illustration by UzLeeder Studio, not a photo. " : ""}Confirm opening hours and access locally before you go.
      </p>
    </div>
  );
}

function Para({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section>
      <h4 className="text-sm font-semibold">{title}</h4>
      <p className="mt-0.5 text-sm leading-relaxed text-muted">{children}</p>
    </section>
  );
}

// Position of a card by its distance from the active one: horizontal shift (% of card width),
// depth, turn toward the centre, and scale. Cards further than two away are hidden.
const X = [0, 64, 112];
const Z = [0, -140, -260];
const TURN = [0, 26, 34];
const SCALE = [1, 0.86, 0.74];

/**
 * Places in one region as a 3D card carousel: the active place in the centre (picture, text and
 * source), its neighbours turned toward it on both sides. Navigate with the side cards, the
 * arrows, the dots, arrow keys or a swipe; filter by the guide's three categories.
 */
export function PlaceCarousel({
  places,
  regionKey,
  regionName,
  label,
}: {
  places: CarouselPlace[];
  regionKey: string;
  regionName: string;
  /** Region name and tagline in all three languages, for the bar under the cards. */
  label: { name: Tr; desc: Tr };
}) {
  const [cat, setCat] = useState<GuideCategory | "all">("all");
  const [active, setActive] = useState(0);
  const dialog = useRef<HTMLDialogElement>(null);
  const stage = useRef<HTMLElement>(null);
  const swipe = useRef<number | null>(null);

  // A link to /explore/<region>#<place> (Explore cards, search results) opens that place's card.
  useEffect(() => {
    const open = () => {
      const hash = decodeURIComponent(window.location.hash.slice(1));
      const i = places.findIndex((p) => p.slug === hash || p.detail?.key === hash);
      if (i < 0) return;
      setCat("all");
      setActive(i);
      stage.current?.scrollIntoView({ block: "center" });
    };
    open();
    window.addEventListener("hashchange", open);
    return () => window.removeEventListener("hashchange", open);
  }, [places]);

  const list = cat === "all" ? places : places.filter((p) => p.cat === cat);
  const n = list.length;
  const go = (i: number) => setActive(((i % n) + n) % n);
  const current = list[Math.min(active, n - 1)];
  const cats = (Object.keys(CAT_LABEL) as GuideCategory[]).filter((c) => places.some((p) => p.cat === c));
  const fallback = `/images/regions/${regionKey}.webp`;

  const onKey = (e: KeyboardEvent) => {
    if (e.key === "ArrowLeft") go(active - 1);
    else if (e.key === "ArrowRight") go(active + 1);
    else return;
    e.preventDefault();
  };
  const onPointerDown = (e: PointerEvent) => {
    swipe.current = e.clientX;
  };
  const onPointerUp = (e: PointerEvent) => {
    if (swipe.current === null) return;
    const dx = e.clientX - swipe.current;
    swipe.current = null;
    if (Math.abs(dx) > 40) go(active + (dx < 0 ? 1 : -1));
  };

  if (!current) return null;

  return (
    <div className="space-y-4">
      <div role="group" aria-label="Filter places" className="flex flex-wrap justify-center gap-2 text-xs">
        {(["all", ...cats] as const).map((c) => (
          <button
            key={c}
            type="button"
            aria-pressed={cat === c}
            onClick={() => {
              setCat(c);
              setActive(0);
            }}
            className="inline-flex items-center gap-1.5 rounded-full bg-surface px-3 py-1.5 font-medium text-muted shadow-soft hover:text-ink aria-pressed:bg-surface-2 aria-pressed:text-ink"
          >
            {c !== "all" && <span className="h-2 w-2 rounded-full" style={{ background: CAT_DOT[c] }} aria-hidden="true" />}
            {c === "all" ? `All places (${places.length})` : CAT_LABEL[c]}
          </button>
        ))}
      </div>

      <section
        ref={stage}
        aria-roledescription="carousel"
        aria-label={`Places in ${regionName}`}
        tabIndex={0}
        onKeyDown={onKey}
        onPointerDown={onPointerDown}
        onPointerUp={onPointerUp}
        onPointerCancel={() => (swipe.current = null)}
        className="place-stage relative isolate touch-pan-y select-none overflow-hidden rounded-[2rem] focus-visible:outline-offset-4"
      >
        <span className="place-pedestal" aria-hidden="true" />
        <ul className="relative mx-auto h-[calc(100vw+2.5rem)] [perspective:1400px] sm:h-[34rem]">
          {list.map((p, i) => {
            let d = i - active;
            if (d > n / 2) d -= n;
            if (d < -n / 2) d += n;
            const a = Math.abs(d);
            const s = Math.sign(d);
            const shown = a <= 2;
            const isActive = d === 0;
            return (
              <li
                key={p.slug}
                aria-hidden={!isActive}
                className="place-card absolute left-1/2 top-6 w-[min(80vw,24rem)] transition-[transform,opacity,filter] duration-500 ease-out sm:top-8"
                style={{
                  transform: `translateX(calc(-50% + ${s * X[Math.min(a, 2)]}%)) translateZ(${Z[Math.min(a, 2)]}px) rotateY(${-s * TURN[Math.min(a, 2)]}deg) scale(${SCALE[Math.min(a, 2)]})`,
                  zIndex: 10 - a,
                  opacity: shown ? 1 : 0,
                  pointerEvents: shown ? "auto" : "none",
                  filter: isActive ? "none" : `brightness(${a === 1 ? 0.8 : 0.62})`,
                }}
              >
                <article
                  aria-roledescription="slide"
                  aria-label={`${i + 1} of ${n}: ${p.name}`}
                  className="relative aspect-[4/5] overflow-hidden rounded-[1.75rem]"
                >
                  <Image
                    src={p.image ?? fallback}
                    alt=""
                    fill
                    sizes="(min-width: 640px) 24rem, 80vw"
                    className={p.image ? "object-cover" : "scale-125 object-cover blur-xl brightness-[0.55]"}
                    priority={isActive}
                  />
                  {/* No illustration of this place yet: a blurred region backdrop, never another landmark. */}
                  {!p.image && (
                    <span className="absolute inset-x-0 top-[22%] flex flex-col items-center gap-2 text-white/85" aria-hidden="true">
                      <span className="place-glass grid h-14 w-14 place-items-center rounded-full">
                        <Icon name="camera" className="h-6 w-6" />
                      </span>
                      <span className="text-xs font-medium">Picture coming soon</span>
                    </span>
                  )}
                  {isActive ? (
                    <>
                      <div className="absolute inset-x-0 top-3 flex items-center justify-between px-3">
                        <span className="art-badge rounded-full bg-black/45 px-2.5 py-1 text-[10px] font-medium text-white backdrop-blur-md">
                          {p.image ? "Art · UzLeeder Studio" : "No picture yet"}
                        </span>
                        <button
                          type="button"
                          onClick={() => dialog.current?.showModal()}
                          className="place-glass inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-medium text-white"
                        >
                          <svg viewBox="0 0 24 24" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" aria-hidden="true">
                            <path d="M14 4h6v6M20 4l-7 7M10 20H4v-6M4 20l7-7" />
                          </svg>
                          Expand
                        </button>
                      </div>
                      <div className="place-info absolute inset-x-0 bottom-0 px-4 pb-4 pt-10 text-white sm:px-5 sm:pb-5">
                        <div className="flex items-baseline justify-between gap-3">
                          <h3 className="line-clamp-2 text-xl font-bold leading-tight sm:text-[1.75rem]">{p.name}</h3>
                          <span className="shrink-0 text-xs tabular-nums text-white/75">
                            {i + 1} / {n}
                          </span>
                        </div>
                        <p className="mt-2 line-clamp-3 text-[13px] leading-relaxed text-white/90 sm:text-sm">{p.about ?? p.text}</p>
                        {p.location && (
                          <p className="mt-3 flex items-center gap-1.5 text-xs text-white/85">
                            <PinIcon />
                            {p.location}
                          </p>
                        )}
                        <p className="mt-1.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-white/80">
                          <span className="inline-flex items-center gap-1.5">
                            <span className="h-2 w-2 rounded-full" style={{ background: CAT_DOT[p.cat] }} aria-hidden="true" />
                            {CAT_LABEL[p.cat]}
                          </span>
                          {(p.aboutSource ?? p.source) && (
                            <a href={p.aboutSource ?? p.source} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 underline-offset-2 hover:underline">
                              Source: {host(p.aboutSource ?? p.source)} <Icon name="arrowUpRight" className="h-3 w-3" />
                            </a>
                          )}
                        </p>
                      </div>
                    </>
                  ) : (
                    <button
                      type="button"
                      tabIndex={-1}
                      onClick={() => go(i)}
                      className={`place-info absolute inset-0 flex flex-col justify-end px-4 pb-4 text-white ${d > 0 ? "items-end text-right" : "items-start text-left"}`}
                    >
                      <span className="text-lg font-semibold leading-tight">{p.name}</span>
                      <span className="mt-0.5 text-xs text-white/80">{p.location ?? CAT_LABEL[p.cat]}</span>
                      <span className="sr-only">Show {p.name}</span>
                    </button>
                  )}
                </article>
              </li>
            );
          })}
        </ul>

        <div className="relative z-20 mx-auto -mt-2 mb-3 w-[min(92%,28rem)] sm:-mt-4">
          <div className="place-bar flex items-center gap-3 rounded-full p-2 pr-2.5">
            <button type="button" onClick={() => go(active - 1)} aria-label="Previous place" className="place-round grid h-10 w-10 shrink-0 place-items-center rounded-full">
              <Icon name="chevronLeft" className="h-4 w-4" />
            </button>
            <span className="relative h-12 w-12 shrink-0 overflow-hidden rounded-full ring-2 ring-white/50">
              <Image src={fallback} alt="" fill sizes="48px" className="object-cover" />
            </span>
            <span className="min-w-0 flex-1">
              <span className="block truncate font-semibold">
                <T tr={label.name} />
              </span>
              <span className="block truncate text-xs opacity-80">
                <T tr={label.desc} />
              </span>
            </span>
            <Link
              href={`/planner?ask=${encodeURIComponent(`Tell me about ${current.name}`)}`}
              aria-label={`Ask T-AI about ${current.name}`}
              title="Ask T-AI"
              className="place-round grid h-10 w-10 shrink-0 place-items-center rounded-full"
            >
              <Icon name="sparkle" className="h-4 w-4" />
            </Link>
            <button type="button" onClick={() => go(active + 1)} aria-label="Next place" className="place-round grid h-10 w-10 shrink-0 place-items-center rounded-full">
              <Icon name="chevronLeft" className="h-4 w-4 rotate-180" />
            </button>
          </div>
          <div className="mt-3 flex flex-wrap justify-center gap-1.5">
            {list.map((p, i) => (
              <button
                key={p.slug}
                type="button"
                onClick={() => go(i)}
                aria-label={`Show ${p.name}`}
                aria-current={i === active || undefined}
                className="place-dot h-1.5 rounded-full transition-all"
                style={{ width: i === active ? 22 : 6 }}
              />
            ))}
          </div>
        </div>
        <p aria-live="polite" className="sr-only">
          {current.name}, {active + 1} of {n}
        </p>
      </section>

      <dialog
        ref={dialog}
        aria-labelledby="place-dialog-h"
        onClick={(e) => e.target === e.currentTarget && dialog.current?.close()}
        className="m-auto max-h-[92vh] w-[min(94vw,56rem)] overflow-y-auto rounded-[1.75rem] bg-navy p-0 text-ink shadow-[0_30px_80px_-20px_rgb(0_0_0/0.6)] backdrop:bg-black/60 backdrop:backdrop-blur-sm"
      >
        <div className={`relative overflow-hidden ${current.image ? "aspect-video" : "aspect-[16/5]"}`}>
          <Image
            src={current.image ?? fallback}
            alt={current.image ? `Illustration of ${current.name}` : ""}
            fill
            loading="eager"
            sizes="(min-width: 960px) 56rem, 94vw"
            className={current.image ? "object-cover" : "scale-125 object-cover blur-2xl brightness-[0.55]"}
          />
          <span className="absolute left-3 top-3 rounded-full bg-black/55 px-2.5 py-1 text-[11px] font-medium text-white backdrop-blur">
            {current.image ? "Art · UzLeeder Studio" : "No picture of this place yet"}
          </span>
          <button
            type="button"
            onClick={() => dialog.current?.close()}
            aria-label="Close"
            className="absolute right-3 top-3 grid h-9 w-9 place-items-center rounded-full bg-black/50 text-white backdrop-blur hover:bg-black/70"
          >
            <Icon name="close" className="h-4 w-4" />
          </button>
        </div>
        <PlaceDetails place={current} regionName={regionName} />
      </dialog>
    </div>
  );
}
