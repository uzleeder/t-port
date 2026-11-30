import Link from "next/link";
import type { Itinerary, TripBudget } from "@/lib/assistant";

import { uzOut } from "@/lib/uz-alphabet";

type Lang = "en" | "uz" | "ru";

const L = {
  plan: { en: "Day-by-day plan", uz: "Kunlik reja", ru: "План по дням" },
  basisRoute: {
    en: "Following the route suggested in T-Port's guide to",
    uz: "T-Port qoʻllanmasidagi yoʻnalish asosida:",
    ru: "По маршруту из путеводителя T-Port:",
  },
  basisGuide: {
    en: "Places from T-Port's guide to",
    uz: "T-Port qoʻllanmasidagi joylar:",
    ru: "Места из путеводителя T-Port:",
  },
  source: { en: "Source", uz: "Manba", ru: "Источник" },
  outing: { en: "Trip out", uz: "Shahardan tashqariga", ru: "Выезд" },
  free: {
    en: "No more places in the guide for this day.",
    uz: "Bu kun uchun qoʻllanmada boshqa joy yoʻq.",
    ru: "Для этого дня в путеводителе больше нет мест.",
  },
  more: {
    en: "Also in the guide",
    uz: "Qoʻllanmada yana",
    ru: "Ещё в путеводителе",
  },
  guide: {
    en: "Open the guide",
    uz: "Qoʻllanmani ochish",
    ru: "Открыть путеводитель",
  },
  costs: { en: "Costs", uz: "Xarajatlar", ru: "Расходы" },
  unknown: { en: "unknown", uz: "nomaʼlum", ru: "неизвестно" },
  notAdded: { en: "not added", uz: "qoʻshilmadi", ru: "не учтено" },
  known: {
    en: "Known costs",
    uz: "Maʼlum xarajatlar",
    ru: "Известные расходы",
  },
  budget: { en: "Your budget", uz: "Byudjetingiz", ru: "Ваш бюджет" },
  remaining: { en: "Left", uz: "Qoladi", ru: "Остаток" },
  over: { en: "Over budget by", uz: "Byudjetdan oshdi", ru: "Перерасход" },
  booking: {
    en: "Nothing here is a booking.",
    uz: "Bu yerda hech narsa bron qilinmaydi.",
    ru: "Здесь ничего не бронируется.",
  },
} as const;

const LOCALE: Record<Lang, string> = {
  en: "en-GB",
  uz: "uz-Latn-UZ",
  ru: "ru-RU",
};

function dayTitle(n: number, lang: Lang): string {
  return lang === "uz" ? `${n}-kun` : lang === "ru" ? `День ${n}` : `Day ${n}`;
}

function shortDate(iso: string, lang: Lang): string {
  const d = new Date(`${iso}T00:00:00Z`);
  try {
    return d.toLocaleDateString(LOCALE[lang], {
      weekday: "short",
      day: "numeric",
      month: "short",
      timeZone: "UTC",
    });
  } catch {
    return iso;
  }
}

function amount(a: string, currency: string): string {
  const n = Number(a);
  return Number.isFinite(n)
    ? `${n.toLocaleString("en-US", { maximumFractionDigits: 2 }).replace(/,/g, " ")} ${currency}`
    : `${a} ${currency}`;
}

/** A plan made only from the guide's places; every stop links to the guide's source. */
export function TripPlanCard({ plan, lang }: { plan: Itinerary; lang: Lang }) {
  const t = (k: keyof typeof L) => (lang === "uz" ? uzOut(L[k].uz) : L[k][lang]);
  return (
    <section
      aria-label={t("plan")}
      className="rounded-2xl bg-card p-4 text-sm ring-1 ring-line"
    >
      <h3 className="font-semibold">{t("plan")}</h3>
      <p className="mt-1 text-xs text-muted">
        {plan.basis === "owner_route" ? t("basisRoute") : t("basisGuide")}{" "}
        <Link
          href={`/explore/${plan.region_id}`}
          className="underline underline-offset-2 hover:text-ink"
        >
          {plan.region}
        </Link>
      </p>
      <ol className="mt-3 space-y-3">
        {plan.days.map((d) => (
          <li key={d.number} className="rounded-xl bg-surface-2/60 p-3">
            <p className="flex flex-wrap items-baseline gap-x-2 gap-y-1">
              <span className="font-semibold">{dayTitle(d.number, lang)}</span>
              {d.date && (
                <span className="text-xs text-muted">
                  {shortDate(d.date, lang)}
                </span>
              )}
              <span
                className={`rounded-full px-2 py-0.5 text-[11px] ${
                  d.kind === "outing"
                    ? "bg-gold/15 text-gold"
                    : "bg-card text-muted ring-1 ring-line"
                }`}
              >
                {d.label}
              </span>
            </p>
            {d.stops.length === 0 ? (
              <p className="mt-1 text-xs text-muted">{t("free")}</p>
            ) : (
              <ul
                className={`mt-2 space-y-2 ${d.options ? "" : "list-decimal pl-5"}`}
              >
                {d.stops.map((s) => (
                  <li
                    key={s.slug}
                    className={d.options ? "border-l-2 border-line pl-3" : ""}
                  >
                    <span className="font-medium">{s.name}</span>
                    {s.outing && d.kind !== "outing" && (
                      <span className="ml-2 rounded-full bg-gold/15 px-2 py-0.5 text-[11px] text-gold">
                        {t("outing")}
                      </span>
                    )}
                    {s.location && (
                      <span className="text-xs text-muted">
                        {" "}
                        · {s.location}
                      </span>
                    )}
                    {s.text && <p className="text-xs text-muted">{s.text}</p>}
                    <a
                      href={s.source}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-[11px] text-muted underline underline-offset-2 hover:text-ink"
                    >
                      {t("source")}
                    </a>
                  </li>
                ))}
              </ul>
            )}
          </li>
        ))}
      </ol>
      {plan.more.length > 0 && (
        <details className="mt-3">
          <summary className="cursor-pointer text-xs font-medium">
            {t("more")} ({plan.more.length})
          </summary>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-xs">
            {plan.more.map((s) => (
              <li key={s.slug}>
                {s.name}
                {s.text && <span className="text-muted"> — {s.text}</span>}
              </li>
            ))}
          </ul>
        </details>
      )}
      {plan.notes.length > 0 && (
        <ul className="mt-3 list-disc space-y-0.5 pl-5 text-xs text-muted">
          {plan.notes.map((n) => (
            <li key={n}>{n}</li>
          ))}
        </ul>
      )}
    </section>
  );
}

/** Known costs only: every unknown line says why; currencies are never converted. */
export function TripBudgetCard({
  budget,
  lang,
}: {
  budget: TripBudget;
  lang: Lang;
}) {
  const t = (k: keyof typeof L) => (lang === "uz" ? uzOut(L[k].uz) : L[k][lang]);
  return (
    <section
      aria-label={t("costs")}
      className="rounded-2xl bg-card p-4 text-sm ring-1 ring-line"
    >
      <h3 className="font-semibold">{t("costs")}</h3>
      <table className="mt-2 w-full text-left">
        <tbody>
          {budget.lines.map((l) => (
            <tr
              key={l.category}
              className="border-t border-line first:border-0 align-top"
            >
              <th scope="row" className="py-1.5 pr-3 font-normal">
                {l.label}
                <span className="block text-xs text-muted">{l.detail}</span>
              </th>
              <td
                className={`py-1.5 text-right tabular-nums ${l.status === "counted" ? "font-medium" : "text-muted"}`}
              >
                {l.status === "counted" && l.amount && l.currency
                  ? amount(l.amount, l.currency)
                  : l.status === "unknown"
                    ? t("unknown")
                    : t("notAdded")}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <dl className="mt-3 grid grid-cols-[auto_minmax(0,1fr)] gap-x-4 gap-y-1 border-t border-line pt-2">
        {budget.totals.length > 0 && (
          <div className="contents">
            <dt className="text-muted">{t("known")}</dt>
            <dd className="text-right font-semibold tabular-nums">
              {budget.totals.map((m) => m.text).join(" + ")}
            </dd>
          </div>
        )}
        {budget.budget && (
          <div className="contents">
            <dt className="text-muted">{t("budget")}</dt>
            <dd className="text-right tabular-nums">{budget.budget.text}</dd>
          </div>
        )}
        {budget.remaining && (
          <div className="contents">
            <dt className="text-muted">
              {Number(budget.remaining.amount) < 0 ? t("over") : t("remaining")}
            </dt>
            <dd
              className={`text-right font-semibold tabular-nums ${Number(budget.remaining.amount) < 0 ? "text-danger" : "text-success"}`}
            >
              {amount(
                String(Math.abs(Number(budget.remaining.amount))),
                budget.remaining.currency,
              )}
            </dd>
          </div>
        )}
      </dl>
      {budget.notes.length > 0 && (
        <ul className="mt-2 list-disc space-y-0.5 pl-5 text-xs text-muted">
          {budget.notes.map((n) => (
            <li key={n}>{n}</li>
          ))}
        </ul>
      )}
      <p className="mt-2 text-xs text-muted">{t("booking")}</p>
    </section>
  );
}
