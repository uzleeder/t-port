/**
 * Interface text of the T-AI page (chat, results and the trip form) in English, Uzbek and Russian.
 * Uzbek uses the official Latin alphabet: oʻ and gʻ with U+02BB (ʻ), the tutuq belgisi with U+02BC
 * (ʼ). A unit test checks every Uzbek string for look-alike apostrophes.
 *
 * T-AI's own replies come from the server in the language of the message; this file only covers
 * the page around them, which follows the site's language switch.
 */

import type { Lang, Tr } from "./i18n";
import type { Mode } from "./types";

const t = (en: string, uz: string, ru: string): Tr => ({ en, uz, ru });

export const TAI = {
  bannerAccent: t(
    "Travel Assistant",
    "Sayohat yordamchisi",
    "Помощник в поездках",
  ),
  bannerSub: t(
    "Plans your trips and knows Uzbekistan's 14 regions and 28 places to visit.",
    "Sayohatlaringizni rejalashtiradi, Oʻzbekistonning 14 viloyati va 28 ta diqqatga sazovor joyini biladi.",
    "Планирует поездки и знает 14 регионов Узбекистана и 28 мест для посещения.",
  ),
  hiBefore: t("Hi! I'm ", "Salom! Men ", "Привет! Я "),
  hiAfter: t(
    ", T-Port's travel assistant. Tell me your trip and I'll find and compare real options, or ask me about any of Uzbekistan's 14 regions and what to see there. I never invent prices, times or facts: everything comes from listed sources.",
    ", T-Portning sayohat yordamchisiman. Sayohatingizni aytib bering — haqiqiy variantlarni topib, solishtirib beraman. Oʻzbekistonning 14 viloyati va u yerda nimalarni koʻrish mumkinligi haqida ham soʻrashingiz mumkin. Men narx, vaqt yoki faktlarni oʻzim oʻylab topmayman: hammasi koʻrsatilgan manbalardan olinadi.",
    ", помощник T-Port в поездках. Расскажите о поездке — я найду и сравню реальные варианты, или спросите о любом из 14 регионов Узбекистана и о том, что там посмотреть. Я не выдумываю цены, время и факты: всё берётся из указанных источников.",
  ),
  tryAsking: t("Try asking", "Masalan, soʻrang", "Попробуйте спросить"),
  conversation: t(
    "Conversation with T-AI",
    "T-AI bilan suhbat",
    "Разговор с T-AI",
  ),
  understoodAs: t("Understood as", "Tushunilgani", "Понято как"),
  thinking: t("T-AI is thinking…", "T-AI oʻylamoqda…", "T-AI думает…"),
  askLabel: t("Ask T-AI", "T-AI ga savol", "Спросить T-AI"),
  placeholder: t(
    "Ask T-AI about a trip or a place…",
    "Sayohat yoki joy haqida T-AI dan soʻrang…",
    "Спросите T-AI о поездке или месте…",
  ),
  send: t("Send", "Yuborish", "Отправить"),
  newTrip: t(
    "New trip (forget this conversation)",
    "Yangi sayohat (bu suhbatni unutish)",
    "Новая поездка (забыть этот разговор)",
  ),
  rephrase: t("No, I’ll rephrase", "Yoʻq, qayta yozaman", "Нет, напишу иначе"),
  you: t("You: ", "Siz: ", "Вы: "),
  unavailable: t(
    "T-AI is unavailable right now.",
    "T-AI hozir ishlamayapti.",
    "T-AI сейчас недоступен.",
  ),
  tellMore: t(
    "Could you tell me more?",
    "Batafsilroq aytib bera olasizmi?",
    "Расскажите подробнее?",
  ),
  found: t(
    "I found {n} option(s) from {from} to {to} and compared them for you.",
    "{from} → {to}: {n} ta variant topdim va solishtirdim.",
    "Нашёл вариантов: {n} ({from} → {to}) и сравнил их.",
  ),
  notFound: t(
    "I couldn't find a matching journey for “{q}” in the data T-Port currently has.",
    "T-Portdagi maʼlumotlarda “{q}” boʻyicha mos yoʻnalish topilmadi.",
    "В данных T-Port не нашлось подходящего маршрута для «{q}».",
  ),
  chooseBoth: t(
    "Choose where you start and where you're going.",
    "Qayerdan va qayerga borishingizni tanlang.",
    "Выберите, откуда и куда вы едете.",
  ),
  sameOD: t(
    "Origin and destination must be different.",
    "Joʻnash va borish joyi har xil boʻlishi kerak.",
    "Пункты отправления и назначения должны различаться.",
  ),
  searchFailed: t(
    "Search failed. Please try again.",
    "Qidiruv amalga oshmadi. Qaytadan urinib koʻring.",
    "Поиск не удался. Попробуйте ещё раз.",
  ),
  formSummary: t(
    "I want to go from {from} to {to} on {date}{mode}. Priority: {priority}, up to {n} change(s){budget}.",
    "{from} → {to}, {date}{mode}. Ustuvorlik: {priority}, koʻpi bilan {n} ta almashinuv{budget}.",
    "Хочу поехать: {from} → {to}, {date}{mode}. Приоритет: {priority}, пересадок не больше {n}{budget}.",
  ),
  formMode: t(" by {mode}", ", transport: {mode}", ", транспорт: {mode}"),
  formBudget: t(
    ", under {amount} UZS",
    ", {amount} soʻmgacha",
    ", до {amount} UZS",
  ),

  // results
  views: t(
    "Recommendation views",
    "Tavsiyalar koʻrinishi",
    "Варианты рекомендаций",
  ),
  tabRecommended: t("Recommended", "Tavsiya etilgan", "Рекомендуемые"),
  tabCheapest: t("Cheapest", "Eng arzon", "Самые дешёвые"),
  tabFastest: t("Fastest", "Eng tez", "Самые быстрые"),
  tabFewest: t("Fewest changes", "Kam almashinuvli", "Меньше пересадок"),
  tabAll: t(
    "All options ({n})",
    "Barcha variantlar ({n})",
    "Все варианты ({n})",
  ),
  kindRecommended: t("Recommended", "Tavsiya etilgan", "Рекомендуем"),
  kindCheapest: t("Cheapest", "Eng arzon", "Самый дешёвый"),
  kindFastest: t("Fastest", "Eng tez", "Самый быстрый"),
  kindFewest: t("Fewest changes", "Kam almashinuv", "Меньше пересадок"),
  flexible: t("Flexible", "Moslashuvchan", "Гибко"),
  direct: t("Direct", "Toʻgʻridan-toʻgʻri", "Без пересадок"),
  changes: t("{n} change(s)", "{n} ta almashinuv", "Пересадок: {n}"),
  demo: t("Demo data", "Namoyish maʼlumotlari", "Демо-данные"),
  from: t("from", "narxi", "от"),
  selectRoute: t("Select route", "Yoʻnalishni tanlash", "Выбрать маршрут"),
  seeAll: t(
    "See all {n} results with filters",
    "Barcha {n} ta natijani filtrlar bilan koʻrish",
    "Все результаты ({n}) с фильтрами",
  ),
  insight: t("T-AI Insight", "T-AI xulosasi", "Вывод T-AI"),
  insightText: t(
    "I recommend the {modes} by {ops}: the top result for your priority among {n} option(s).",
    "Tavsiyam: {modes} ({ops}) — {n} ta variant ichida siz tanlagan ustuvorlik boʻyicha eng yaxshi natija.",
    "Рекомендую: {modes} ({ops}) — лучший результат по вашему приоритету среди вариантов: {n}.",
  ),
  fastestOption: t(
    "{d}: the fastest option",
    "{d} — eng tez variant",
    "{d} — самый быстрый вариант",
  ),
  fastestIs: t(
    "{d} (fastest is {f})",
    "{d} (eng tezi {f})",
    "{d} (самый быстрый — {f})",
  ),
  directNoTransfers: t(
    "Direct (no transfers)",
    "Toʻgʻridan-toʻgʻri (almashinuvsiz)",
    "Без пересадок",
  ),
  transfersChecked: t(
    "{n} transfer(s), connections checked",
    "{n} ta almashinuv, ulanishlar tekshirilgan",
    "Пересадок: {n}, стыковки проверены",
  ),
  cheapestFare: t(
    "Cheapest listed fare",
    "Roʻyxatdagi eng arzon narx",
    "Самая низкая цена в списке",
  ),
  moreThanCheapest: t(
    "{amount} more than the cheapest",
    "eng arzonidan {amount} qimmat",
    "на {amount} дороже самого дешёвого",
  ),

  // trip form
  planTitle: t(
    "Plan your trip",
    "Sayohatingizni rejalashtiring",
    "Спланируйте поездку",
  ),
  planSub: t(
    "Tell T-AI your travel preferences.",
    "T-AI ga sayohat istaklaringizni ayting.",
    "Расскажите T-AI о своих предпочтениях.",
  ),
  from_: t("From", "Qayerdan", "Откуда"),
  to: t("To", "Qayerga", "Куда"),
  cityOrRegion: t("City or region", "Shahar yoki viloyat", "Город или регион"),
  date: t("Travel date", "Sayohat sanasi", "Дата поездки"),
  prefs: t("Travel preferences", "Sayohat istaklari", "Предпочтения"),
  mode: t("Preferred transport", "Afzal transport", "Транспорт"),
  anyMode: t(
    "Any (all modes)",
    "Istalgan (barcha turlari)",
    "Любой (все виды)",
  ),
  priority: t("Priority", "Ustuvorlik", "Приоритет"),
  priRecommended: t(
    "Balanced (recommended)",
    "Muvozanatli (tavsiya)",
    "Сбалансированно (рекомендуем)",
  ),
  priPrice: t("Cheapest", "Eng arzon", "Дешевле всего"),
  priDuration: t("Fastest", "Eng tez", "Быстрее всего"),
  priTransfers: t("Fewest changes", "Kam almashinuv", "Меньше пересадок"),
  maxTransfers: t("Max transfers", "Almashinuvlar soni", "Макс. пересадок"),
  directOnly: t(
    "Direct only",
    "Faqat toʻgʻridan-toʻgʻri",
    "Только без пересадок",
  ),
  upTo1: t("Up to 1 transfer", "1 tagacha almashinuv", "До 1 пересадки"),
  upTo2: t("Up to 2 transfers", "2 tagacha almashinuv", "До 2 пересадок"),
  budget: t(
    "Budget (UZS, optional)",
    "Byudjet (soʻm, ixtiyoriy)",
    "Бюджет (UZS, необязательно)",
  ),
  any: t("Any", "Istalgan", "Любой"),
  submit: t(
    "Plan with T-AI",
    "T-AI bilan rejalashtirish",
    "Спланировать с T-AI",
  ),
} as const;

export type TaiKey = keyof typeof TAI;

export const TAI_MODE: Record<Mode, Tr> = {
  train: t("Train", "Poyezd", "Поезд"),
  bus: t("Bus", "Avtobus", "Автобус"),
  flight: t("Flight", "Samolyot", "Самолёт"),
  taxi: t("Taxi", "Taksi", "Такси"),
};

/** Example questions under the greeting, in the page's language. */
export const TAI_PROMPTS: Record<Lang, string[]> = {
  en: [
    "Find the cheapest route from Tashkent to Samarkand tomorrow",
    "What can I see in Khiva?",
    "Fastest way from Tashkent to Bukhara on Friday",
    "Buxoro haqida aytib bering",
  ],
  uz: [
    "Ertaga Toshkentdan Samarqandga eng arzon yoʻl",
    "Xivada nimalarni koʻrish mumkin?",
    "Buxoroga 3 kunlik sayohat rejasi, byudjet 400 dollar",
    "Juma kuni Toshkentdan Buxoroga eng tez yoʻl",
  ],
  ru: [
    "Самый дешёвый путь из Ташкента в Самарканд завтра",
    "Что посмотреть в Хиве?",
    "План поездки в Бухару на 3 дня",
    "Самый быстрый путь из Ташкента в Бухару в пятницу",
  ],
};

/** "2h 05m" / "2 soat 05 daq" / "2 ч 05 мин". */
export function durationIn(minutes: number, lang: Lang): string {
  if (!Number.isFinite(minutes) || minutes < 0) return "—";
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  const [hu, mu] =
    lang === "uz"
      ? [" soat", " daq"]
      : lang === "ru"
        ? [" ч", " мин"]
        : ["h", "m"];
  if (h === 0) return `${m}${mu}`;
  return `${h}${hu} ${String(m).padStart(2, "0")}${mu}`;
}
