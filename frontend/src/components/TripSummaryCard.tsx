import type { TripSummary } from "@/lib/assistant";
import { uzOut } from "@/lib/uz-alphabet";

type Lang = "en" | "uz" | "ru";

const L = {
  title: { en: "Your trip so far", uz: "Sayohatingiz", ru: "Ваша поездка" },
  route: { en: "Route", uz: "Yoʻnalish", ru: "Маршрут" },
  dates: { en: "Dates", uz: "Sanalar", ru: "Даты" },
  length: { en: "Length", uz: "Davomiyligi", ru: "Длительность" },
  travellers: { en: "Travellers", uz: "Sayohatchilar", ru: "Путешественники" },
  budget: { en: "Budget", uz: "Byudjet", ru: "Бюджет" },
  interests: { en: "Interests", uz: "Qiziqishlar", ru: "Интересы" },
  stay: { en: "Stay", uz: "Turar joy", ru: "Проживание" },
  missing: { en: "Still needed", uz: "Yana kerak", ru: "Ещё нужно" },
  days: { en: "days", uz: "kun", ru: "дн." },
  nights: { en: "nights", uz: "kecha", ru: "ноч." },
  adults: { en: "adults", uz: "katta", ru: "взр." },
  adult: { en: "adult", uz: "katta", ru: "взр." },
  children: { en: "children", uz: "bola", ru: "дет." },
  child: { en: "child", uz: "bola", ru: "реб." },
  people: { en: "people", uz: "kishi", ru: "чел." },
  family: { en: "family", uz: "oila bilan", ru: "с семьёй" },
  flights: { en: "flights excluded", uz: "aviachiptalarsiz", ru: "без перелёта" },
  itinerary: {
    en: "Tell me how many days the trip is for a day-by-day plan. Nothing here is a booking.",
    uz: "Kunlik reja uchun sayohat necha kunligini ayting. Bu yerda hech narsa bron qilinmaydi.",
    ru: "Скажите, на сколько дней поездка, чтобы получить план по дням. Здесь ничего не бронируется.",
  },
} as const;

const TAGS: Record<string, Record<Lang, string>> = {
  history: { en: "history", uz: "tarix", ru: "история" },
  kids: { en: "for children", uz: "bolalar uchun", ru: "для детей" },
  food: { en: "local food", uz: "milliy taomlar", ru: "местная кухня" },
  nature: { en: "nature", uz: "tabiat", ru: "природа" },
  museums: { en: "museums", uz: "muzeylar", ru: "музеи" },
  shopping: { en: "shopping", uz: "xarid", ru: "покупки" },
  hotel: { en: "hotel", uz: "mehmonxona", ru: "гостиница" },
  central: { en: "central", uz: "markazda", ru: "в центре" },
  near_metro: { en: "near the metro", uz: "metroga yaqin", ru: "у метро" },
  family_room: { en: "family room", uz: "oilaviy xona", ru: "семейный номер" },
  destination: { en: "destination", uz: "borish joyi", ru: "куда" },
  origin: { en: "starting point", uz: "joʻnash joyi", ru: "откуда" },
  dates: { en: "dates", uz: "sanalar", ru: "даты" },
  travellers: { en: "who is travelling", uz: "kim boradi", ru: "кто едет" },
};

function money(amount: string, currency: string): string {
  const n = Number(amount);
  const v = Number.isFinite(n) ? n.toLocaleString("en-US", { maximumFractionDigits: 2 }) : amount;
  return currency === "USD" ? `$${v}` : currency === "EUR" ? `€${v}` : `${v} ${currency}`;
}

/** What T-AI understood about a trip: stated values only, with what is still missing. */
export function TripSummaryCard({ trip, lang }: { trip: TripSummary; lang: Lang }) {
  const out = (s: string) => (lang === "uz" ? uzOut(s) : s);
  const t = (k: keyof typeof L) => out(L[k][lang]);
  const tag = (k: string) => out(TAGS[k]?.[lang] ?? k);
  const tr = trip.travellers;
  const who = [
    tr.adults != null && `${tr.adults} ${t(tr.adults === 1 ? "adult" : "adults")}`,
    tr.children != null &&
      `${tr.children} ${t(tr.children === 1 ? "child" : "children")}${tr.child_ages.length ? ` (${tr.child_ages.join(", ")})` : ""}`,
    tr.adults == null && tr.children == null && tr.people != null && `${tr.people} ${t("people")}`,
    tr.family && tr.adults == null && tr.children == null && tr.people == null && t("family"),
  ].filter(Boolean);
  const length = [trip.days && `${trip.days} ${t("days")}`, trip.nights != null && `${trip.nights} ${t("nights")}`]
    .filter(Boolean)
    .join(" · ");
  const rows: [string, string][] = [
    [t("route"), [trip.origin, trip.destination].filter(Boolean).join(" → ")],
    [t("dates"), [trip.start_date, trip.end_date].filter(Boolean).join(" – ")],
    [t("length"), length],
    [t("travellers"), who.join(", ")],
    [
      t("budget"),
      trip.budget
        ? `${money(trip.budget.amount, trip.budget.currency)}${trip.budget.excludes.includes("flights") ? ` (${t("flights")})` : ""}`
        : "",
    ],
    [t("interests"), trip.interests.map(tag).join(", ")],
    [t("stay"), trip.stay.map(tag).join(", ")],
  ];
  return (
    <section aria-label={t("title")} className="rounded-2xl bg-card p-4 text-sm ring-1 ring-line">
      <h3 className="font-semibold">{t("title")}</h3>
      <dl className="mt-2 grid grid-cols-[auto_minmax(0,1fr)] gap-x-4 gap-y-1">
        {rows
          .filter(([, v]) => v)
          .map(([k, v]) => (
            <div key={k} className="contents">
              <dt className="text-muted">{k}</dt>
              <dd>{v}</dd>
            </div>
          ))}
        {trip.missing.length > 0 && (
          <div className="contents">
            <dt className="text-muted">{t("missing")}</dt>
            <dd className="text-gold">{trip.missing.map(tag).join(", ")}</dd>
          </div>
        )}
      </dl>
      {trip.notes.length > 0 && (
        <ul className="mt-2 list-disc pl-5 text-xs text-muted">
          {trip.notes.map((n) => (
            <li key={n}>{n}</li>
          ))}
        </ul>
      )}
      {!trip.itinerary_available && <p className="mt-2 text-xs text-muted">{t("itinerary")}</p>}
    </section>
  );
}
