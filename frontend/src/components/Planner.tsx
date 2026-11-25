"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useId, useRef, useState } from "react";
import { Icon, type IconName } from "./Icons";
import { LocationCombobox } from "./LocationCombobox";
import { ModeIcon } from "./ModeIcon";
import { TAILogo } from "./TAILogo";
import { TripSummaryCard } from "./TripSummaryCard";
import { useLang } from "./LanguageSelect";
import { TripBudgetCard, TripPlanCard } from "./TripPlanCard";
import { ProviderOptions } from "./ProviderOptions";
import { ApiError, clientApi } from "@/lib/api";
import {
  appliedCorrections,
  confirmChoices,
  understoodAs,
  type Choice,
  type ConversationState,
  type TripSummary,
  type Itinerary,
  type TripBudget,
  type InterpretResponse,
  type PlaceAnswer,
} from "@/lib/assistant";
import { PLACE_IMAGE } from "@/lib/explore";
import { fill, inLang, type Lang } from "@/lib/i18n";
import { uzOut } from "@/lib/uz-alphabet";
import { durationIn, TAI, TAI_MODE, TAI_PROMPTS, type TaiKey } from "@/lib/tai-i18n";
import { buildSearchQuery, formatMoney, formatPriceRange, localTime, marketToday } from "@/lib/format";
import { ALL_MODES, type Journey, type Location, type Mode, type ProviderOption, type SearchResponse, type SortKey } from "@/lib/types";

type Message = {
  role: "user" | "assistant";
  text: string;
  places?: PlaceAnswer[];
  lang?: "en" | "uz";
  /** One-tap answers to a T-AI question (e.g. "Yes: Toshkentdan Samarqandga"). */
  choices?: Choice[];
  replyLang?: "en" | "uz" | "ru";
};

type Tab = "recommended" | "cheapest" | "fastest" | "fewest" | "all";

const PRIORITIES: { value: SortKey; label: TaiKey }[] = [
  { value: "recommended", label: "priRecommended" },
  { value: "price", label: "priPrice" },
  { value: "duration", label: "priDuration" },
  { value: "transfers", label: "priTransfers" },
];

/** Interface text in the page's language (the site's language switch). */
function useTai() {
  const lang = useLang();
  const tr = (k: TaiKey, vars?: Record<string, string | number>) => fill(inLang(TAI[k], lang), vars);
  return { lang, tr };
}

const modeName = (m: Mode, lang: Lang) => inLang(TAI_MODE[m], lang);

interface Picks {
  recommended: Journey;
  cheapest: Journey;
  fastest: Journey;
  fewest: Journey;
}

function pick(items: Journey[]): Picks | null {
  if (items.length === 0) return null;
  const by = (f: (a: Journey, b: Journey) => number) => [...items].sort(f)[0];
  return {
    recommended: items[0], // the search engine's own ranking for the chosen priority
    cheapest: by((a, b) => Number(a.price) - Number(b.price) || a.total_minutes - b.total_minutes),
    fastest: by((a, b) => a.total_minutes - b.total_minutes || Number(a.price) - Number(b.price)),
    fewest: by((a, b) => a.transfers - b.transfers || a.total_minutes - b.total_minutes),
  };
}

export function Planner() {
  const id = useId();
  const { lang, tr } = useTai();
  const inputRef = useRef<HTMLInputElement>(null);
  const [origin, setOrigin] = useState<Location | null>(null);
  const [destination, setDestination] = useState<Location | null>(null);
  const [date, setDate] = useState("");
  const [mode, setMode] = useState<Mode | "all">("all");
  const [priority, setPriority] = useState<SortKey>("recommended");
  const [maxTransfers, setMaxTransfers] = useState<0 | 1 | 2>(1);
  const [maxPrice, setMaxPrice] = useState("");
  const [text, setText] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<SearchResponse | null>(null);
  const [query, setQuery] = useState<string | null>(null);
  const [chips, setChips] = useState<string[]>([]);
  const [tab, setTab] = useState<Tab>("recommended");
  const [tripPlaces, setTripPlaces] = useState<Message | null>(null);
  // Conversation memory lives here (this tab only); T-AI re-validates it on every message.
  const [convo, setConvo] = useState<ConversationState | null>(null);
  const [abroad, setAbroad] = useState<ProviderOption[]>([]);
  const [trip, setTrip] = useState<{ data: TripSummary; lang: "en" | "uz" | "ru" } | null>(null);
  const [plan, setPlan] = useState<{ itinerary: Itinerary | null; budget: TripBudget | null; lang: "en" | "uz" | "ru" } | null>(null);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- "tomorrow" uses the visitor's clock, after mount
    setDate((d) => d || marketToday(new Date(), 1));
  }, []);

  // "Ask T-AI" links (e.g. from Explore) open the chat with a question: /planner?ask=...
  useEffect(() => {
    const q = new URLSearchParams(window.location.search).get("ask")?.trim();
    if (!q) return;
    const t = setTimeout(() => {
      window.history.replaceState(null, "", window.location.pathname); // a reload won't ask again
      void ask(q.slice(0, 500));
    }, 0);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- runs once, on arrival
  }, []);

  const picks = result ? pick(result.items) : null;

  async function runSearch(qs: string, userText: string, explanation?: string | null) {
    const res = await clientApi<SearchResponse>(`/api/v1/journeys/search?${qs}&page_size=50`);
    setResult(res);
    setQuery(qs);
    setTab("recommended");
    setMessages((m) => [
      ...m,
      {
        role: "assistant",
        text:
          explanation ??
          (res.total
            ? tr("found", { n: res.total, from: res.query.origin.name, to: res.query.destination.name })
            : tr("notFound", { q: userText })),
      },
    ]);
  }

  async function ask(value: string) {
    const q = value.trim();
    if (!q || pending) return;
    setPending(true);
    setError(null);
    setText("");
    setTripPlaces(null);
    setMessages((m) => [...m, { role: "user", text: q }]);
    try {
      const answer = await clientApi<InterpretResponse>("/api/v1/ai/interpret", {
        method: "POST",
        // The page language decides the reply only when the message itself shows no language.
        body: JSON.stringify({ text: q, context: convo, ui_language: lang }),
      });
      // Corrections T-AI made on its own are always shown, so the user can see what it read.
      setChips([...appliedCorrections(answer.understanding), ...understoodAs(answer.intent)]);
      setConvo(answer.state ?? null);
      setAbroad(answer.provider_options ?? []);
      setTrip(answer.trip ? { data: answer.trip, lang: answer.understanding?.reply_language ?? "en" } : null);
      setPlan(
        answer.itinerary || answer.budget
          ? { itinerary: answer.itinerary ?? null, budget: answer.budget ?? null, lang: answer.understanding?.reply_language ?? "en" }
          : null,
      );
      const intro = answer.answer;
      const isTrip = !answer.needs_clarification && !!answer.search_query;
      if (answer.places.length > 0 && intro) {
        const placesMsg: Message = { role: "assistant", text: intro, places: answer.places, lang: answer.language };
        if (isTrip) setTripPlaces(placesMsg);
        else setMessages((m) => [...m, placesMsg]);
      }
      if (answer.needs_clarification || !answer.search_query) {
        setMessages((m) => [
          ...m,
          {
            role: "assistant",
            text: answer.clarification ?? answer.explanation ?? tr("tellMore"),
            choices: [...confirmChoices(answer.understanding), ...(answer.quick_replies ?? [])],
            replyLang: answer.understanding?.reply_language,
          },
        ]);
        setResult(null);
      } else {
        await runSearch(answer.search_query, q, answer.explanation);
      }
    } catch (e) {
      setError(e instanceof ApiError ? e.message : tr("unavailable"));
    } finally {
      setPending(false);
    }
  }

  async function planFromForm(e: React.FormEvent) {
    e.preventDefault();
    if (!origin || !destination) return setError(tr("chooseBoth"));
    if (origin.id === destination.id) return setError(tr("sameOD"));
    const pri = PRIORITIES.find((p) => p.value === priority)?.label ?? "priRecommended";
    const summary = tr("formSummary", {
      from: origin.name,
      to: destination.name,
      date,
      mode: mode === "all" ? "" : tr("formMode", { mode: modeName(mode, lang).toLowerCase() }),
      priority: tr(pri).toLowerCase(),
      n: maxTransfers,
      budget: maxPrice ? tr("formBudget", { amount: Number(maxPrice).toLocaleString("en-US") }) : "",
    });
    setPending(true);
    setError(null);
    setChips([]);
    setTripPlaces(null);
    setMessages((m) => [...m, { role: "user", text: summary }]);
    try {
      const qs = buildSearchQuery({
        origin: origin.id,
        destination: destination.id,
        date,
        modes: mode === "all" ? [] : [mode],
        sort: priority,
        maxTransfers,
        maxPrice: maxPrice || null,
      });
      await runSearch(qs, summary);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : tr("searchFailed"));
    } finally {
      setPending(false);
    }
  }

  const tabs: [Tab, string, IconName][] = [
    ["recommended", tr("tabRecommended"), "sparkle"],
    ["cheapest", tr("tabCheapest"), "coin"],
    ["fastest", tr("tabFastest"), "clock"],
    ["fewest", tr("tabFewest"), "route"],
    ["all", tr("tabAll", { n: result?.total ?? 0 }), "compass"],
  ];

  return (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-5 xl:grid-cols-[minmax(0,1fr)_21rem]">
      <section
        aria-label={tr("conversation")}
        className="flex min-h-[36rem] flex-col rounded-3xl bg-surface p-5 shadow-soft"
      >
        <div className="flex-1 space-y-4" aria-live="polite">
          <Bubble role="assistant">
            {tr("hiBefore")}
            <strong>T-AI</strong>
            {tr("hiAfter")}
          </Bubble>
          {messages.length === 0 && (
            <div>
              <p className="mb-2 flex items-center gap-1.5 text-sm text-gold">
                <Icon name="ai" className="h-4 w-4" /> {tr("tryAsking")}
              </p>
              <ul className="flex flex-wrap gap-2">
                {TAI_PROMPTS[lang].map((p) => (lang === "uz" ? uzOut(p) : p)).map((p) => (
                  <li key={p}>
                    <button
                      type="button"
                      onClick={() => void ask(p)}
                      className="rounded-full px-3 py-1.5 text-sm text-ink ring-1 ring-line hover:ring-blue"
                    >
                      “{p}”
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
          {messages.map((m, i) => (
            <Bubble key={i} role={m.role}>
              {m.text}
              {m.places && m.places.length > 0 && (
                <ul className="mt-3 grid gap-3 sm:grid-cols-2">
                  {m.places.map((p) => (
                    <li key={p.key}>
                      <PlaceAnswerCard place={p} lang={m.lang ?? "en"} />
                    </li>
                  ))}
                </ul>
              )}
              {m.choices && m.choices.length > 0 && i === messages.length - 1 && (
                <div className="mt-3 flex flex-wrap gap-2">
                  {m.choices.map((c) => (
                    <button
                      key={c.text}
                      type="button"
                      onClick={() => void ask(c.text)}
                      disabled={pending}
                      className="rounded-full bg-blue px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-hover disabled:opacity-60"
                    >
                      {c.label}
                    </button>
                  ))}
                  <button
                    type="button"
                    onClick={() => inputRef.current?.focus()}
                    className="rounded-full px-3 py-1.5 text-sm ring-1 ring-line hover:bg-surface-2"
                  >
                    {inLang(TAI.rephrase, m.replyLang ?? lang)}
                  </button>
                </div>
              )}
            </Bubble>
          ))}
          {trip && (
            <div className="pl-12">
              <TripSummaryCard trip={trip.data} lang={trip.lang} />
            </div>
          )}
          {plan?.itinerary && (
            <div className="pl-12">
              <TripPlanCard plan={plan.itinerary} lang={plan.lang} />
            </div>
          )}
          {plan?.budget && (
            <div className="pl-12">
              <TripBudgetCard budget={plan.budget} lang={plan.lang} />
            </div>
          )}
          {abroad.length > 0 && (
            <div className="pl-12">
              <ProviderOptions options={abroad} from="" to="" date={null} headingLevel={3} basket={false} />
            </div>
          )}
          {chips.length > 0 && (
            <ul aria-label={tr("understoodAs")} className="flex flex-wrap gap-1.5 pl-12">
              {chips.map((c) => (
                <li key={c} className="flex items-center gap-1 rounded-full bg-card px-2.5 py-1 text-xs">
                  <Icon name="check" className="h-3.5 w-3.5 text-success" /> {c}
                </li>
              ))}
            </ul>
          )}
          {pending && (
            <div role="status" className="flex items-center gap-3 pl-12 text-sm text-muted">
              <TAILogo size={32} /> {tr("thinking")}
            </div>
          )}
          {error && (
            <p role="alert" className="pl-12 text-sm text-danger">
              {error}
            </p>
          )}

          {picks && result && (
            <>
              <div role="tablist" aria-label={tr("views")} className="flex gap-2 overflow-x-auto pb-1">
                {tabs.map(([key, label, icon]) => (
                  <button
                    key={key}
                    type="button"
                    role="tab"
                    aria-selected={tab === key}
                    onClick={() => setTab(key)}
                    className={`flex shrink-0 items-center gap-2 rounded-2xl px-4 py-2.5 text-sm font-medium transition ${
                      tab === key ? "bg-blue text-white" : "text-muted ring-1 ring-line hover:text-ink"
                    }`}
                  >
                    <Icon name={icon} className="h-4 w-4" /> {label}
                  </button>
                ))}
              </div>
              {tab === "all" ? (
                <ul className="space-y-2">
                  {result.items.map((j) => (
                    <li key={j.id}>
                      <Link
                        href={`/journeys/${encodeURIComponent(j.id)}`}
                        className="flex flex-wrap items-center gap-3 rounded-2xl bg-card px-4 py-3 ring-1 ring-line hover:ring-blue"
                      >
                        <span className="flex gap-1 text-sky">
                          {j.modes.map((m) => (
                            <ModeIcon key={m} mode={m} className="h-5 w-5" />
                          ))}
                        </span>
                        <span className="min-w-0 flex-1 truncate text-sm font-medium">
                          {j.legs.map((l) => l.operator).join(" + ")}
                        </span>
                        <span className="text-sm text-muted tabular-nums">
                          {localTime(j.legs[0].departure_local)} · {durationIn(j.total_minutes, lang)}
                        </span>
                        <span className="font-semibold text-gold tabular-nums">
                          {formatPriceRange(j.price, j.price_max, j.currency)}
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="grid gap-3 sm:grid-cols-2 2xl:grid-cols-4">
                  <PickCard kind="recommended" journey={picks.recommended} active={tab === "recommended"} lang={lang} />
                  <PickCard kind="cheapest" journey={picks.cheapest} active={tab === "cheapest"} lang={lang} />
                  <PickCard kind="fastest" journey={picks.fastest} active={tab === "fastest"} lang={lang} />
                  <PickCard kind="fewest" journey={picks.fewest} active={tab === "fewest"} lang={lang} />
                </div>
              )}
              <Insight picks={picks} result={result} lang={lang} />
              {query && (
                <Link
                  href={`/search?${query}`}
                  className="inline-flex items-center gap-1.5 text-sm font-medium text-sky hover:underline"
                >
                  {tr("seeAll", { n: result.total })} <Icon name="arrowRight" className="h-4 w-4" />
                </Link>
              )}
            </>
          )}
          {tripPlaces && (
            <Bubble role="assistant">
              {tripPlaces.text}
              <ul className="mt-3 grid gap-3 sm:grid-cols-2">
                {tripPlaces.places?.map((p) => (
                  <li key={p.key}>
                    <PlaceAnswerCard place={p} lang={tripPlaces.lang ?? "en"} />
                  </li>
                ))}
              </ul>
            </Bubble>
          )}
        </div>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void ask(text);
          }}
          className="mt-5 flex items-center gap-2 rounded-full bg-card p-1.5 pl-4 ring-1 ring-line focus-within:ring-blue"
        >
          <Icon name="ai" className="h-5 w-5 shrink-0" />
          <label htmlFor={`${id}-ask`} className="sr-only">
            {tr("askLabel")}
          </label>
          <input
            ref={inputRef}
            id={`${id}-ask`}
            value={text}
            onChange={(e) => setText(e.target.value)}
            maxLength={500}
            placeholder={tr("placeholder")}
            className="min-w-0 flex-1 bg-transparent py-2 text-sm text-ink outline-none placeholder:text-muted/80"
          />
          <button
            type="submit"
            disabled={pending || !text.trim()}
            className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-blue text-white disabled:opacity-40"
          >
            <Icon name="send" className="h-4 w-4" />
            <span className="sr-only">{tr("send")}</span>
          </button>
        </form>
        {convo && (
          <button
            type="button"
            onClick={() => {
              setConvo(null);
              setTrip(null);
              setPlan(null);
              setAbroad([]);
            }}
            className="mt-2 text-xs text-muted underline hover:text-ink"
          >
            {tr("newTrip")}
          </button>
        )}
      </section>

      <form
        onSubmit={planFromForm}
        aria-label={tr("planTitle")}
        className="grid h-fit gap-4 rounded-3xl bg-surface p-5 shadow-soft md:grid-cols-2 md:gap-x-6 xl:sticky xl:top-24 xl:grid-cols-1"
      >
        <div className="flex items-start gap-3 md:col-span-2 xl:col-span-1">
          <Icon name="compass" className="mt-0.5 h-6 w-6 text-sky" />
          <div>
            <p className="text-lg font-semibold">{tr("planTitle")}</p>
            <p className="text-sm text-muted">{tr("planSub")}</p>
          </div>
        </div>
        <div className="h-fit space-y-3 rounded-2xl bg-card p-3">
          <LocationCombobox
            label={tr("from_")}
            name="origin"
            value={origin}
            onChange={setOrigin}
            placeholder={tr("cityOrRegion")}
          />
          <LocationCombobox
            label={tr("to")}
            name="destination"
            value={destination}
            onChange={setDestination}
            placeholder={tr("cityOrRegion")}
          />
          <label htmlFor={`${id}-date`} className="block text-xs font-medium text-muted">
            {tr("date")}
            <input
              id={`${id}-date`}
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              className="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2.5 text-sm text-ink"
            />
          </label>
        </div>
        <div className="space-y-3">
          <p className="flex items-center gap-2 text-sm font-semibold">
            <Icon name="sparkle" className="h-4 w-4 text-gold" /> {tr("prefs")}
          </p>
          <Select
            id={`${id}-mode`}
            label={tr("mode")}
            value={mode}
            onChange={(v) => setMode(v as Mode | "all")}
          >
            <option value="all">{tr("anyMode")}</option>
            {ALL_MODES.map((m) => (
              <option key={m} value={m}>
                {modeName(m, lang)}
              </option>
            ))}
          </Select>
          <Select id={`${id}-priority`} label={tr("priority")} value={priority} onChange={(v) => setPriority(v as SortKey)}>
            {PRIORITIES.map((p) => (
              <option key={p.value} value={p.value}>
                {tr(p.label)}
              </option>
            ))}
          </Select>
          <Select
            id={`${id}-changes`}
            label={tr("maxTransfers")}
            value={String(maxTransfers)}
            onChange={(v) => setMaxTransfers(Number(v) as 0 | 1 | 2)}
          >
            <option value="0">{tr("directOnly")}</option>
            <option value="1">{tr("upTo1")}</option>
            <option value="2">{tr("upTo2")}</option>
          </Select>
          <label htmlFor={`${id}-budget`} className="block text-xs font-medium text-muted">
            {tr("budget")}
            <input
              id={`${id}-budget`}
              type="number"
              inputMode="numeric"
              min={1000}
              step={1000}
              value={maxPrice}
              onChange={(e) => setMaxPrice(e.target.value)}
              placeholder={tr("any")}
              className="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2.5 text-sm text-ink"
            />
          </label>
        </div>
        <button
          type="submit"
          disabled={pending}
          className="btn-gold flex w-full items-center justify-center gap-2 rounded-2xl px-4 py-3.5 font-bold disabled:opacity-60 md:col-span-2 xl:col-span-1"
        >
          <Icon name="ai" className="h-5 w-5" /> {tr("submit")}
        </button>
      </form>
    </div>
  );
}

function Select({
  id,
  label,
  value,
  onChange,
  children,
}: {
  id: string;
  label: string;
  value: string;
  onChange: (v: string) => void;
  children: React.ReactNode;
}) {
  return (
    <label htmlFor={id} className="flex items-center justify-between gap-3 text-sm text-muted">
      {label}
      <select
        id={id}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-44 rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink"
      >
        {children}
      </select>
    </label>
  );
}

function Bubble({ role, children }: { role: "user" | "assistant"; children: React.ReactNode }) {
  const mine = role === "user";
  const { tr } = useTai();
  return (
    <div className={`flex items-start gap-3 ${mine ? "flex-row-reverse" : ""}`}>
      {mine ? (
        <span aria-hidden="true" className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-surface-2">
          <Icon name="user" className="h-4 w-4 text-ink" />
        </span>
      ) : (
        <TAILogo size={36} still />
      )}
      <div
        className={`max-w-[46rem] rounded-2xl px-4 py-3 text-sm leading-relaxed ${mine ? "bg-blue/20 ring-1 ring-blue/40" : "bg-card"}`}
      >
        <span className="sr-only">{mine ? tr("you") : "T-AI: "}</span>
        {children}
      </div>
    </div>
  );
}

const KIND: Record<"recommended" | "cheapest" | "fastest" | "fewest", { title: TaiKey; icon: IconName; tone: string }> =
  {
    recommended: { title: "kindRecommended", icon: "sparkle", tone: "btn-gold" },
    cheapest: { title: "kindCheapest", icon: "coin", tone: "bg-success text-white" },
    fastest: { title: "kindFastest", icon: "clock", tone: "bg-blue text-white" },
    fewest: { title: "kindFewest", icon: "route", tone: "bg-violet text-white" },
  };

function PickCard({
  kind,
  journey,
  active,
  lang,
}: {
  kind: keyof typeof KIND;
  journey: Journey;
  active: boolean;
  lang: Lang;
}) {
  const k = KIND[kind];
  const tr = (key: TaiKey, vars?: Record<string, string | number>) => fill(inLang(TAI[key], lang), vars);
  const first = journey.legs[0];
  const last = journey.legs[journey.legs.length - 1];
  return (
    <article
      className={`flex flex-col overflow-hidden rounded-2xl bg-card transition ${
        active ? (kind === "recommended" ? "ring-2 ring-gold" : "ring-2 ring-blue") : "ring-1 ring-line"
      }`}
    >
      <div className="relative flex h-20 items-end bg-gradient-to-br from-[#14306e] via-[#1d3f8f] to-[#3a2a7a] p-3">
        <ModeIcon mode={journey.modes[0]} className="absolute right-3 top-3 h-10 w-10 text-white/25" />
        <span className={`flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold ${k.tone}`}>
          <Icon name={k.icon} className="h-3.5 w-3.5" /> {tr(k.title)}
        </span>
      </div>
      <div className="flex flex-1 flex-col p-4">
        <p className="flex items-center gap-2 font-semibold">
          <ModeIcon mode={journey.modes[0]} className="h-4 w-4 text-sky" />
          {journey.modes.map((m) => modeName(m, lang)).join(" + ")}
        </p>
        <p className="text-xs text-muted">
          {first.origin.name} → {last.destination.name}
        </p>
        <p className="mt-3 flex items-baseline justify-between text-sm">
          <span className="font-semibold tabular-nums">
            {first.departure_local
              ? `${localTime(first.departure_local)} – ${localTime(last.arrival_local)}`
              : tr("flexible")}
          </span>
          <span className="text-muted">{durationIn(journey.total_minutes, lang)}</span>
        </p>
        <p className="mt-2 flex flex-wrap gap-1.5 text-xs">
          <span className="rounded-full bg-surface-2 px-2 py-0.5">
            {journey.transfers === 0 ? tr("direct") : tr("changes", { n: journey.transfers })}
          </span>
          {journey.is_demo && <span className="rounded-full bg-gold/15 px-2 py-0.5 text-gold">{tr("demo")}</span>}
        </p>
        <div className="mt-auto flex items-center justify-between gap-2 pt-4">
          <span className="text-sm text-muted">
            {tr("from")}{" "}
            <span className="text-lg font-bold text-gold tabular-nums">
              {formatPriceRange(journey.price, journey.price_max, journey.currency)}
            </span>
          </span>
          <Link
            href={`/journeys/${encodeURIComponent(journey.id)}`}
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full btn-gold"
          >
            <Icon name="arrowRight" className="h-4 w-4" />
            <span className="sr-only">{tr("selectRoute")}</span>
          </Link>
        </div>
      </div>
    </article>
  );
}

/** Facts about the recommended pick, computed from the results (no invented claims). */
function Insight({ picks, result, lang }: { picks: Picks; result: SearchResponse; lang: Lang }) {
  const tr = (key: TaiKey, vars?: Record<string, string | number>) => fill(inLang(TAI[key], lang), vars);
  const d = (min: number) => durationIn(min, lang);
  const r = picks.recommended;
  const facts: string[] = [];
  if (r.id === picks.fastest.id) facts.push(tr("fastestOption", { d: d(r.total_minutes) }));
  else facts.push(tr("fastestIs", { d: d(r.total_minutes), f: d(picks.fastest.total_minutes) }));
  facts.push(r.transfers === 0 ? tr("directNoTransfers") : tr("transfersChecked", { n: r.transfers }));
  if (r.id === picks.cheapest.id) facts.push(tr("cheapestFare"));
  else
    facts.push(
      tr("moreThanCheapest", { amount: formatMoney(Number(r.price) - Number(picks.cheapest.price), r.currency) }),
    );
  return (
    <section
      aria-label={tr("insight")}
      className="flex flex-wrap items-center gap-4 rounded-2xl bg-gradient-to-r from-violet/20 via-blue/10 to-transparent p-4 ring-1 ring-violet/40"
    >
      <p className="flex items-center gap-2 font-semibold">
        <Icon name="ai" className="h-6 w-6" /> {tr("insight")}
      </p>
      <div className="min-w-0 flex-1 text-sm sm:border-l sm:border-line sm:pl-4">
        <p>
          {tr("insightText", {
            modes: r.modes.map((m) => modeName(m, lang)).join(" + "),
            ops: r.legs.map((l) => l.operator).join(" + "),
            n: result.total,
          })}
        </p>
        <ul className="mt-1.5 flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted">
          {facts.map((f) => (
            <li key={f} className="flex items-center gap-1">
              <Icon name="check" className="h-3.5 w-3.5 text-success" /> {f}
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

const PLACE_LABELS = {
  en: {
    history: "History & significance",
    see: "What to see",
    tip: "Plan your visit",
    more: "Read more",
    sources: "Sources",
    journeys: "Journeys to",
    art: "Art · UzLeeder Studio",
  },
  uz: {
    history: "Tarix va ahamiyat",
    see: "Nimalarni koʻrish mumkin",
    tip: "Tashrif uchun maslahat",
    more: "Batafsil",
    sources: "Manbalar",
    journeys: "Yoʻnalishlar:",
    art: "Rasm · UzLeeder Studio",
  },
} as const;

/** One place from T-AI's knowledge: quoted text, its sources, and where to go next. */
function PlaceAnswerCard({ place: p, lang }: { place: PlaceAnswer; lang: "en" | "uz" }) {
  const t = lang === "uz" ? Object.fromEntries(Object.entries(PLACE_LABELS.uz).map(([k, v]) => [k, uzOut(v)])) as Record<keyof typeof PLACE_LABELS.uz, string> : PLACE_LABELS.en;
  const origin = p.city_id === "tashkent" ? "samarkand" : "tashkent";
  return (
    <article lang={lang} aria-label={p.name} className="overflow-hidden rounded-2xl bg-surface ring-1 ring-line">
      <div className="relative">
        <Image
          src={p.image}
          alt=""
          width={PLACE_IMAGE.width}
          height={PLACE_IMAGE.height}
          sizes="(min-width: 1024px) 22rem, 90vw"
          className="h-auto w-full"
        />
        <span className="absolute left-2 top-2 rounded-full bg-black/55 px-2 py-0.5 text-[10px] font-medium text-white backdrop-blur">
          {t.art}
        </span>
      </div>
      <div className="space-y-2 p-3.5">
        <div>
          <p className="text-[11px] font-semibold uppercase tracking-wide text-sky">{p.category}</p>
          <h3 className="font-semibold leading-tight">{p.name}</h3>
          <p className="text-xs text-muted">{p.area}</p>
        </div>
        {(
          [
            [t.history, p.history],
            [t.see, p.see],
            [t.tip, p.tip],
          ] as const
        ).map(([label, text]) => (
          <p key={label} className="text-sm">
            <span className="font-medium">{label}. </span>
            <span className="text-muted">{text}</span>
          </p>
        ))}
        <p className="text-xs text-muted">
          {t.sources}:{" "}
          {p.sources.map((s, i) => (
            <span key={s.url}>
              {i > 0 && ", "}
              <a href={s.url} target="_blank" rel="noopener noreferrer" className="text-sky underline">
                {s.label}
              </a>
            </span>
          ))}
        </p>
        <div className="flex flex-wrap gap-2 pt-1">
          <Link
            href={`/search?origin=${origin}&destination=${p.city_id}`}
            className="inline-flex items-center gap-1 rounded-full bg-blue px-3 py-1.5 text-xs font-medium text-white hover:bg-blue-hover"
          >
            {t.journeys} {p.city_name} <Icon name="arrowRight" className="h-3.5 w-3.5" />
          </Link>
          <Link
            href={p.explore_url}
            className="inline-flex items-center rounded-full px-3 py-1.5 text-xs font-medium ring-1 ring-line hover:text-sky"
          >
            {t.more}
          </Link>
        </div>
      </div>
    </article>
  );
}
