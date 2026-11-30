import Link from "next/link";
import { T } from "./T";

const DEMO = {
  title: {
    en: "Demonstration data.",
    uz: "Namoyish maʼlumotlari.",
    ru: "Демонстрационные данные.",
  },
  text: {
    en: "Schedules, fares and operators shown are simulated and are not real travel information. T-Port is a planning tool and does not sell tickets.",
    uz: "Koʻrsatilgan jadvallar, narxlar va tashuvchilar namoyish uchun yaratilgan, haqiqiy sayohat maʼlumoti emas. T-Port — rejalashtirish vositasi, chipta sotmaydi.",
    ru: "Показанные расписания, цены и перевозчики смоделированы и не являются реальной информацией. T-Port — инструмент планирования и не продаёт билеты.",
  },
};

const NO_LIVE = {
  title: {
    en: "Book on the providers' own websites.",
    uz: "Chiptani provayderlarning oʻz saytlarida oling.",
    ru: "Бронируйте на сайтах самих перевозчиков.",
  },
  text: {
    en: "T-Port shows which trains, flights, buses and taxis can take you there and links to each company's official website or app, where you check times, fares and seats. T-Port does not sell tickets.",
    uz: "T-Port manzilingizga qaysi poyezd, samolyot, avtobus va taksilar olib borishini koʻrsatadi va har bir kompaniyaning rasmiy sayti yoki ilovasiga havola beradi; vaqt, narx va joylarni oʻsha yerda tekshirasiz. T-Port chipta sotmaydi.",
    ru: "T-Port показывает, какие поезда, самолёты, автобусы и такси довезут вас, и даёт ссылки на официальные сайты и приложения компаний, где вы смотрите время, цены и места. T-Port не продаёт билеты.",
  },
};

/** How T-Port works: it links to the providers' own websites (it ships no timetable data). */
export function NoLiveDataNotice() {
  return (
    <div role="note" className="rounded-2xl bg-blue/10 px-4 py-3 text-sm text-ink ring-1 ring-blue/30">
      <strong>
        <T tr={NO_LIVE.title} />
      </strong>{" "}
      <T tr={NO_LIVE.text} />
    </div>
  );
}

/** Only when results are labelled as demo data (test fixtures); the app itself ships none. */
export function DemoNotice() {
  return (
    <div
      role="note"
      className="rounded-2xl bg-amber/15 px-4 py-3 text-sm text-gold"
    >
      <strong>
        <T tr={DEMO.title} />
      </strong>{" "}
      <T tr={DEMO.text} />
    </div>
  );
}

/** Explains the reliability labels used on journey cards. */
export function LabelsHelp() {
  return (
    <details className="rounded-2xl bg-surface px-4 py-2.5 text-sm text-muted shadow-soft">
      <summary className="cursor-pointer text-ink">How to read prices and labels</summary>
      <dl className="mt-2 grid gap-x-4 gap-y-1 sm:grid-cols-[auto_1fr]">
        <dt className="text-ink">Confirmed price</dt>
        <dd>A current price reported live by the provider.</dd>
        <dt className="text-ink">Indicative price</dt>
        <dd>A published fare or an earlier price; the operator&apos;s final price may differ.</dd>
        <dt className="text-ink">Estimate</dt>
        <dd>A range, e.g. for taxis. Agree the fare before you travel.</dd>
        <dt className="text-ink">Demo data</dt>
        <dd>Simulated for this pilot. Not real schedules or fares, and never bookable.</dd>
        <dt className="text-ink">Data may be outdated</dt>
        <dd>The source hasn&apos;t been refreshed recently. Check with the operator before travelling.</dd>
        <dt className="text-ink">Update time unknown</dt>
        <dd>The source didn&apos;t say when it last changed. Treat it like outdated data.</dd>
      </dl>
    </details>
  );
}

export function StateMessage({
  title,
  children,
  tone = "neutral",
  action,
}: {
  title: React.ReactNode;
  children?: React.ReactNode;
  tone?: "neutral" | "error";
  action?: { href: string; label: string };
}) {
  return (
    <div
      role={tone === "error" ? "alert" : "status"}
      className={`rounded-3xl px-6 py-10 text-center shadow-soft ${
        tone === "error" ? "border border-danger/40" : ""
      } bg-surface`}
    >
      <h2 className={`text-lg font-semibold ${tone === "error" ? "text-danger" : ""}`}>{title}</h2>
      {children && <div className="mx-auto mt-2 max-w-prose text-muted">{children}</div>}
      {action && (
        <Link
          href={action.href}
          className="mt-4 inline-block rounded-full bg-blue px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-hover"
        >
          {action.label}
        </Link>
      )}
    </div>
  );
}
