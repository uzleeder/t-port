/**
 * Interface text for the public landing page, its navigation and the footer, in English, Uzbek
 * (Latin) and Russian. Every string carries all three languages; <T> renders them all and CSS shows
 * the one matching <html lang> (set before first paint from the visitor's choice), so switching is
 * instant and needs no client JavaScript. The rest of the app is English for now.
 */

import { uzOut } from "./uz-alphabet";

export const LANGS = ["en", "uz", "ru"] as const;
export type Lang = (typeof LANGS)[number];
export const LANG_LABEL: Record<Lang, string> = { en: "English", uz: "Oʻzbek", ru: "Русский" };
export const LANG_SHORT: Record<Lang, string> = { en: "EN", uz: "UZ", ru: "RU" };
export const LANG_KEY = "tport.lang";

export type Tr = Record<Lang, string>;

/** A translation in ``lang``; Uzbek in the configured official alphabet (lib/uz-alphabet.ts). */
export function inLang(tr: Tr, lang: Lang): string {
  return lang === "uz" ? uzOut(tr.uz) : tr[lang];
}
const t = (en: string, uz: string, ru: string): Tr => ({ en, uz, ru });

export const I18N = {
  // navigation
  "nav.home": t("Home", "Bosh sahifa", "Главная"),
  "nav.explore": t("Explore", "Kashf etish", "Обзор"),
  "nav.how": t("How It Works", "Qanday ishlaydi", "Как это работает"),
  "nav.ai": t("AI Planner", "AI rejalashtiruvchi", "AI-планировщик"),
  "nav.about": t("About", "Biz haqimizda", "О нас"),
  "nav.signIn": t("Sign in", "Kirish", "Войти"),
  "nav.getStarted": t("Get started", "Boshlash", "Начать"),
  "nav.language": t("Language", "Til", "Язык"),
  "nav.menu": t("Menu", "Menyu", "Меню"),
  "nav.close": t("Close menu", "Menyuni yopish", "Закрыть меню"),

  // intro
  "intro.skip": t("Skip intro", "Oʻtkazib yuborish", "Пропустить"),
  slogan: t("One Destination. Every Way to Get There.", "Bitta manzil. Unga yetib borishning barcha yoʻllari.", "Одна цель. Все пути к ней."),

  // hero
  "hero.eyebrow": t("The future of travel", "Sayohatning kelajagi", "Будущее путешествий"),
  "hero.line1": t("One Destination.", "Bitta manzil.", "Одна цель."),
  "hero.line2": t("Every Way to Get There.", "Unga yetib borishning barcha yoʻllari.", "Все пути к ней."),
  "hero.desc": t(
    "Discover, compare, and plan your journeys with intelligent transportation technology. Trains, flights, buses, and taxis — together in one platform.",
    "Aqlli transport texnologiyasi bilan sayohatlaringizni toping, solishtiring va rejalashtiring. Poyezdlar, reyslar, avtobuslar va taksilar — barchasi bitta platformada.",
    "Находите, сравнивайте и планируйте поездки с помощью интеллектуальных транспортных технологий. Поезда, авиарейсы, автобусы и такси — на одной платформе.",
  ),
  "hero.cta": t("Explore T-PORT", "T-PORT bilan tanishing", "Открыть T-PORT"),
  "hero.ai": t("Meet Your AI Planner", "AI rejalashtiruvchi bilan tanishing", "Познакомьтесь с AI-планировщиком"),
  "hero.scroll": t("Scroll down", "Pastga aylantiring", "Листайте вниз"),
  "hero.art": t("Illustrations by UzLeeder Studio", "Illyustratsiyalar: UzLeeder Studio", "Иллюстрации: UzLeeder Studio"),

  // search
  "search.title": t("Where to?", "Qayerga?", "Куда?"),
  "search.modes": t("Transport", "Transport", "Транспорт"),
  "search.all": t("All", "Barchasi", "Все"),
  "search.train": t("Train", "Poyezd", "Поезд"),
  "search.flight": t("Flight", "Reys", "Авиарейс"),
  "search.bus": t("Bus", "Avtobus", "Автобус"),
  "search.taxi": t("Taxi", "Taksi", "Такси"),
  "search.multimodal": t("Multimodal", "Multimodal", "Мультимодально"),
  "search.multimodalHint": t(
    "Any mode, combined, up to 2 changes",
    "Har qanday transport, birgalikda, 2 tagacha almashinuv",
    "Любой транспорт в комбинации, до 2 пересадок",
  ),
  "search.from": t("From", "Qayerdan", "Откуда"),
  "search.to": t("To", "Qayerga", "Куда"),
  "search.date": t("Date", "Sana", "Дата"),
  "search.placeholder": t("City, district or region", "Shahar, tuman yoki viloyat", "Город, район или область"),
  "search.swap": t("Swap origin and destination", "Joʻnash va borish joyini almashtirish", "Поменять пункты местами"),
  "search.submit": t("Search journeys", "Yoʻnalishlarni qidirish", "Найти маршруты"),
  "search.searching": t("Searching…", "Qidirilmoqda…", "Поиск…"),
  "search.errPick": t(
    "Choose an origin and a destination from the list.",
    "Roʻyxatdan joʻnash va borish joyini tanlang.",
    "Выберите пункты отправления и назначения из списка.",
  ),
  "search.errSame": t(
    "Origin and destination must be different.",
    "Joʻnash va borish joyi har xil boʻlishi kerak.",
    "Пункты отправления и назначения должны различаться.",
  ),
  "search.errDate": t("Choose today or a future date.", "Bugungi yoki keyingi sanani tanlang.", "Выберите сегодняшнюю или будущую дату."),
  "search.errModes": t("Select at least one transport mode.", "Kamida bitta transport turini tanlang.", "Выберите хотя бы один вид транспорта."),

  // explore
  "explore.title": t("Explore Uzbekistan.", "Oʻzbekistonni kashf eting.", "Откройте Узбекистан."),
  "explore.sub": t(
    "Fourteen regions. Extraordinary destinations. One connected experience.",
    "Oʻn toʻrt hudud. Ajoyib manzillar. Yagona bogʻlangan tajriba.",
    "Четырнадцать регионов. Удивительные места. Единый опыт путешествий.",
  ),
  "explore.all": t("All regions and places", "Barcha hududlar va joylar", "Все регионы и места"),
  "explore.illus": t("Art · UzLeeder Studio", "Rasm · UzLeeder Studio", "Арт · UzLeeder Studio"),
  "explore.open": t("Explore", "Koʻrish", "Смотреть"),

  // AI showcase
  "ai.title1": t("Your Journey.", "Sayohatingiz.", "Ваше путешествие."),
  "ai.title2": t("Reimagined by AI.", "AI bilan yangicha.", "Переосмыслено с AI."),
  "ai.desc": t(
    "Tell us where you want to go, and T-PORT helps you compare routes based on your time, budget, and travel preferences.",
    "Qayerga borishni xohlayotganingizni ayting — T-PORT vaqtingiz, byudjetingiz va afzalliklaringizga qarab yoʻnalishlarni solishtirishga yordam beradi.",
    "Скажите, куда вы хотите поехать, и T-PORT поможет сравнить маршруты с учётом вашего времени, бюджета и предпочтений.",
  ),
  "ai.example": t(
    "Find the best way to travel from Tashkent to Samarkand tomorrow.",
    "Ertaga Toshkentdan Samarqandga borishning eng yaxshi yoʻlini toping.",
    "Найди лучший способ добраться завтра из Ташкента в Самарканд.",
  ),
  "ai.reply": t(
    "I compared {n} options from Tashkent to Samarkand for tomorrow. Here are the highlights:",
    "Ertangi kun uchun Toshkentdan Samarqandga {n} ta variantni solishtirdim. Asosiylari:",
    "Я сравнил {n} вариантов из Ташкента в Самарканд на завтра. Главное:",
  ),
  "ai.none": t(
    "T-Port links you to the transport companies' own websites for times, fares and tickets. Ask T-AI to plan the trip and find the right providers.",
    "T-Port vaqt, narx va chiptalar uchun transport kompaniyalarining oʻz saytlariga yoʻnaltiradi. Sayohatni rejalashtirish va kerakli provayderlarni topish uchun T-AI dan soʻrang.",
    "T-Port ведёт на сайты самих перевозчиков за временем, ценами и билетами. Спросите T-AI, чтобы спланировать поездку и найти нужных перевозчиков.",
  ),
  "ai.cheapest": t("Cheapest journey", "Eng arzon yoʻnalish", "Самый дешёвый"),
  "ai.fastest": t("Fastest journey", "Eng tez yoʻnalish", "Самый быстрый"),
  "ai.recommended": t("Recommended journey", "Tavsiya etilgan", "Рекомендуемый"),
  "ai.direct": t("Direct", "Toʻgʻridan-toʻgʻri", "Без пересадок"),
  "ai.changes": t("{n} change(s)", "{n} ta almashinuv", "Пересадок: {n}"),
  "ai.from": t("from", "dan", "от"),
  "ai.demo": t("Demonstration data", "Namoyish maʼlumotlari", "Демонстрационные данные"),
  "ai.real": t("From T-PORT search", "T-PORT qidiruvidan", "Из поиска T-PORT"),
  "ai.cta": t("Plan with AI", "AI bilan rejalashtirish", "Спланировать с AI"),
  "ai.ask": t("Ask T-AI this", "T-AI dan soʻrash", "Спросить T-AI"),
  "ai.honest": t(
    "T-AI never invents prices, schedules, availability or providers.",
    "T-AI narx, jadval, mavjudlik yoki tashuvchilarni oʻylab topmaydi.",
    "T-AI не выдумывает цены, расписания, наличие мест и перевозчиков.",
  ),
  "ai.you": t("You", "Siz", "Вы"),

  // how it works
  "how.eyebrow": t("How it works", "Qanday ishlaydi", "Как это работает"),
  "how.title": t("Four steps from idea to journey.", "Gʻoyadan sayohatgacha toʻrt qadam.", "Четыре шага от идеи до поездки."),
  "how.s1": t("Search", "Qidiring", "Найдите"),
  "how.s1d": t(
    "Enter your origin, destination, and travel date.",
    "Joʻnash joyi, manzil va sayohat sanasini kiriting.",
    "Укажите пункт отправления, назначения и дату поездки.",
  ),
  "how.s2": t("Compare", "Solishtiring", "Сравните"),
  "how.s2d": t(
    "Discover transport options based on price, duration, and transfers.",
    "Transport variantlarini narx, davomiylik va almashinuvlar boʻyicha koʻring.",
    "Сравните варианты по цене, времени в пути и пересадкам.",
  ),
  "how.s3": t("Plan", "Rejalashtiring", "Спланируйте"),
  "how.s3d": t(
    "Use the AI assistant to find a journey matching your preferences.",
    "Afzalliklaringizga mos yoʻnalishni topish uchun AI yordamchidan foydalaning.",
    "Используйте AI-помощника, чтобы найти маршрут по вашим предпочтениям.",
  ),
  "how.s4": t("Continue to Provider", "Tashuvchiga oʻting", "Перейдите к перевозчику"),
  "how.s4d": t(
    "Visit the authorized transport provider to complete your booking.",
    "Bronni yakunlash uchun rasmiy transport tashuvchisi saytiga oʻting.",
    "Завершите бронирование на сайте официального перевозчика.",
  ),
  "how.note": t(
    "T-PORT is a discovery and planning platform. Tickets and payments are completed with the transport provider, where booking is available.",
    "T-PORT — yoʻnalishlarni topish va rejalashtirish platformasi. Chipta va toʻlov bron mavjud boʻlgan hollarda transport tashuvchisi orqali amalga oshiriladi.",
    "T-PORT — платформа для поиска и планирования поездок. Билеты и оплата оформляются у перевозчика, если доступно бронирование.",
  ),

  // why
  "why.eyebrow": t("Why T-PORT", "Nega T-PORT", "Почему T-PORT"),
  "why.title": t("Everything you need to choose well.", "Toʻgʻri tanlov uchun kerakli hamma narsa.", "Всё, чтобы выбрать правильно."),
  "why.sub": t(
    "One place to discover, compare and plan every way to travel, with every source shown.",
    "Sayohatning barcha yoʻllarini topish, solishtirish va rejalashtirish uchun bitta joy — har bir manba koʻrsatiladi.",
    "Одно место, чтобы находить, сравнивать и планировать любые поездки, — с указанием каждого источника.",
  ),
  "why.f1": t("Unified Transportation", "Yagona transport", "Единый транспорт"),
  "why.f1d": t(
    "Multiple transport modes within one experience.",
    "Bir nechta transport turi bitta joyda.",
    "Несколько видов транспорта в одном сервисе.",
  ),
  "why.f2": t("Intelligent Planning", "Aqlli rejalashtirish", "Умное планирование"),
  "why.f2d": t(
    "AI-assisted journey discovery and recommendations.",
    "AI yordamida yoʻnalish topish va tavsiyalar.",
    "Поиск маршрутов и рекомендации с помощью AI.",
  ),
  "why.f3": t("Transparent Comparison", "Shaffof solishtirish", "Прозрачное сравнение"),
  "why.f3d": t(
    "Understand prices, durations, and connections.",
    "Narx, davomiylik va ulanishlarni aniq koʻring.",
    "Понятные цены, время в пути и пересадки.",
  ),
  "why.f4": t("Source Transparency", "Manbalar ochiqligi", "Открытые источники"),
  "why.f4d": t(
    "See where journey information comes from.",
    "Maʼlumot qayerdan olinganini koʻring.",
    "Видно, откуда взята информация о поездке.",
  ),
  "why.f5": t("Personal Travel Hub", "Shaxsiy sayohat markazi", "Личный центр поездок"),
  "why.f5d": t(
    "Save journeys and revisit your plans.",
    "Yoʻnalishlarni saqlang va rejalaringizga qayting.",
    "Сохраняйте маршруты и возвращайтесь к планам.",
  ),
  "why.f6": t("Responsive Experience", "Har qanday qurilmada", "На любом устройстве"),
  "why.f6d": t(
    "An interface designed for computers, tablets, and smartphones.",
    "Kompyuter, planshet va smartfonlar uchun yaratilgan interfeys.",
    "Интерфейс для компьютеров, планшетов и смартфонов.",
  ),

  // vision / about
  "vision.eyebrow": t("About T-PORT", "T-PORT haqida", "О T-PORT"),
  "vision.title": t("From Uzbekistan to the World.", "Oʻzbekistondan dunyoga.", "Из Узбекистана — в мир."),
  "vision.p1": t(
    "Our vision is to create a connected transportation experience that brings people, destinations, and intelligent technology together.",
    "Maqsadimiz — odamlar, manzillar va aqlli texnologiyalarni birlashtiruvchi yagona transport tajribasini yaratish.",
    "Наша цель — единый транспортный опыт, который объединяет людей, направления и интеллектуальные технологии.",
  ),
  "vision.p2": t(
    "Starting in Uzbekistan, T-PORT plans to expand across Central Asia (Turkestan), Türkiye, Azerbaijan and Hungary, then connect more international destinations.",
    "Oʻzbekistondan boshlab, T-PORT Markaziy Osiyo (Turkiston), Turkiya, Ozarbayjon va Vengriya boʻylab kengayishni, keyin esa boshqa xalqaro manzillarni bogʻlashni rejalashtiradi.",
    "Начав с Узбекистана, T-PORT планирует расшириться на Центральную Азию (Туркестан), Турцию, Азербайджан и Венгрию, а затем связать другие международные направления.",
  ),
  "vision.by": t("T-PORT is a project by UzLeeder.", "T-PORT — UzLeeder loyihasi.", "T-PORT — проект UzLeeder."),
  "vision.r1": t("Uzbekistan", "Oʻzbekiston", "Узбекистан"),
  "vision.r1d": t("Initial market", "Dastlabki bozor", "Стартовый рынок"),
  "vision.r1s": t("Pilot now", "Hozir: pilot", "Сейчас: пилот"),
  "vision.r2": t("CA (Turkestan) + Turkic Union", "MO (Turkiston) + Turkiy ittifoq", "ЦА (Туркестан) + Тюркский союз"),
  "vision.r2d": t(
    "Planned expansion: Uzbekistan, Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan, Türkiye, Azerbaijan and Hungary.",
    "Kengayish rejasi: Oʻzbekiston, Qozogʻiston, Qirgʻiziston, Tojikiston, Turkmaniston, Turkiya, Ozarbayjon va Vengriya.",
    "План расширения: Узбекистан, Казахстан, Кыргызстан, Таджикистан, Туркменистан, Турция, Азербайджан и Венгрия.",
  ),
  "vision.r2s": t("Planned", "Rejada", "В планах"),
  "vision.r3": t("Global Network", "Global tarmoq", "Глобальная сеть"),
  "vision.r3d": t("Long-term vision", "Uzoq muddatli maqsad", "Долгосрочное видение"),
  "vision.r3s": t("Vision", "Maqsad", "Видение"),
  "vision.soon": t("Coming soon", "Tez kunda", "Скоро"),
  "vision.exploreTitle": t("Explore the Turkic Union", "Turkiy ittifoqni kashf eting", "Откройте для себя Тюркский союз"),
  "vision.exploreDesc": t(
    "Country guides, landmarks and travel inspiration across the Turkic states are coming soon to T-PORT. We’re preparing the information for you.",
    "Turkiy davlatlar boʻyicha mamlakat qoʻllanmalari, diqqatga sazovor joylar va sayohat gʻoyalari tez kunda T-PORTʼda. Siz uchun maʼlumotlarni tayyorlayapmiz.",
    "Путеводители по тюркским государствам, достопримечательности и идеи для путешествий скоро появятся на T-PORT. Мы готовим информацию для вас.",
  ),
  "vision.note": t(
    "Central Asian and international routes are plans, not live services.",
    "Markaziy Osiyo va xalqaro yoʻnalishlar hozircha reja, ishlayotgan xizmat emas.",
    "Центральная Азия и международные маршруты — это планы, а не действующие сервисы.",
  ),

  // final CTA
  "cta.title": t("Your Next Journey Starts Here.", "Keyingi sayohatingiz shu yerdan boshlanadi.", "Ваше следующее путешествие начинается здесь."),
  "cta.sub": t(
    "Explore more possibilities. Make smarter travel decisions.",
    "Koʻproq imkoniyatlarni kashf eting. Aqlliroq qarorlar qabul qiling.",
    "Открывайте больше возможностей. Принимайте более взвешенные решения.",
  ),
  "cta.primary": t("Get started", "Boshlash", "Начать"),
  "cta.secondary": t("Explore destinations", "Manzillarni koʻrish", "Смотреть направления"),

  // footer
  "footer.product": t("Product", "Mahsulot", "Продукт"),
  "footer.search": t("Search journeys", "Yoʻnalish qidirish", "Поиск маршрутов"),
  "footer.explore": t("Explore Uzbekistan", "Oʻzbekistonni kashf etish", "Узбекистан"),
  "footer.ai": t("T-AI planner", "T-AI rejalashtiruvchi", "Планировщик T-AI"),
  "footer.compare": t("Compare journeys", "Solishtirish", "Сравнение"),
  "footer.trips": t("My trips", "Mening sayohatlarim", "Мои поездки"),
  "footer.modes": t("Transport", "Transport", "Транспорт"),
  "footer.company": t("T-PORT", "T-PORT", "T-PORT"),
  "footer.about": t("About T-PORT", "T-PORT haqida", "О T-PORT"),
  "footer.help": t("Help: how it works", "Yordam: qanday ishlaydi", "Помощь: как это работает"),
  "footer.privacy": t("Privacy", "Maxfiylik", "Конфиденциальность"),
  "footer.credits": t("Photo credits", "Foto mualliflari", "Авторы фото"),
  "footer.providers": t("Transport providers", "Transport provayderlari", "Перевозчики"),
  "footer.pilot": t(
    "Pilot · Planning information only — no ticket sales.",
    "Pilot · Faqat rejalashtirish uchun maʼlumot — chipta sotilmaydi.",
    "Пилот · Только информация для планирования — без продажи билетов.",
  ),
  "footer.rights": t("© T-PORT. All rights reserved.", "© T-PORT. Barcha huquqlar himoyalangan.", "© T-PORT. Все права защищены."),
  "footer.by": t("A project by UzLeeder.", "UzLeeder loyihasi.", "Проект UzLeeder."),

  // Phase 4: data status labels (same meaning in every language)
  "status.live": t("Live data", "Jonli maʼlumot", "Актуальные данные"),
  "status.timetable": t("Published timetable", "Eʼlon qilingan jadval", "Опубликованное расписание"),
  "status.indicative": t("Indicative price", "Taxminiy narx", "Ориентировочная цена"),
  "status.stale": t("Stale data", "Eskirgan maʼlumot", "Устаревшие данные"),
  "status.noPrice": t("Price unavailable", "Narx mavjud emas", "Цена недоступна"),
  "status.check": t("Check with provider", "Provayderda tekshiring", "Уточните у перевозчика"),
  "status.unavailable": t(
    "Provider temporarily unavailable",
    "Provayder vaqtincha ishlamayapti",
    "Перевозчик временно недоступен",
  ),
  "status.coverage": t("Coverage not confirmed", "Qamrov tasdiqlanmagan", "Покрытие не подтверждено"),
  "status.demo": t("Demo data", "Demo maʼlumot", "Демо-данные"),

  // Phase 4: search directly with providers
  "providers.title": t(
    "Search directly with providers",
    "Toʻgʻridan-toʻgʻri provayderlarda qidiring",
    "Искать напрямую у перевозчиков",
  ),
  "providers.sub": t(
    "These are the official websites and apps. T-Port can't see their current prices, times or seats, so these are not journey offers. Check your route on the provider's site.",
    "Bular rasmiy saytlar va ilovalar. T-Port ularning joriy narxlari, vaqtlari va joylarini koʻrmaydi, shuning uchun bular sayohat takliflari emas. Yoʻnalishingizni provayder saytida tekshiring.",
    "Это официальные сайты и приложения. T-Port не видит их текущие цены, время и наличие мест, поэтому это не предложения поездок. Проверьте маршрут на сайте перевозчика.",
  ),
  "providers.noPartner": t(
    "Links open the provider's own site. T-Port has no partnership with these companies and sells no tickets.",
    "Havolalar provayderning oʻz saytini ochadi. T-Port bu kompaniyalar bilan hamkor emas va chipta sotmaydi.",
    "Ссылки ведут на сайт перевозчика. T-Port не является партнёром этих компаний и не продаёт билеты.",
  ),
  "providers.verified": t("Verified journey results", "Tasdiqlangan sayohat natijalari", "Проверенные варианты поездок"),
  "providers.demoResults": t("Demo journeys (simulated)", "Demo sayohatlar (simulyatsiya)", "Демо-поездки (симуляция)"),
  "providers.noVerified": t(
    "T-Port doesn't show times or prices: check them and buy your ticket on the providers' own websites below.",
    "T-Port vaqt va narxlarni koʻrsatmaydi: ularni quyidagi provayderlarning oʻz saytlarida tekshiring va chipta oling.",
    "T-Port не показывает время и цены: смотрите их и покупайте билет на сайтах перевозчиков ниже.",
  ),
  "providers.noVerifiedTitle": t(
    "Check this route with the providers",
    "Bu yoʻnalishni provayderlarda tekshiring",
    "Проверьте этот маршрут у перевозчиков",
  ),
  "providers.linkModel": t(
    "T-Port links to each company's own website or app. Times, fares and seats are on their site, and you book with them directly.",
    "T-Port har bir kompaniyaning oʻz sayti yoki ilovasiga havola beradi. Vaqt, narx va joylar oʻsha saytda, chiptani ham bevosita ulardan olasiz.",
    "T-Port даёт ссылки на сайты и приложения самих компаний. Время, цены и места — на их сайте, и бронируете вы напрямую у них.",
  ),
  "providers.checked": t("Links checked on {date}.", "Havolalar {date} kuni tekshirilgan.", "Ссылки проверены {date}."),
  "providers.directory": t("All transport providers", "Barcha transport provayderlari", "Все перевозчики"),
  "providers.website": t("Visit Provider Website", "Provayder saytiga oʻtish", "Перейти на сайт перевозчика"),

  // Phase 4: journey basket
  "basket.title": t("Journey basket", "Sayohat savati", "Корзина поездки"),
  "basket.add": t("Add to basket", "Savatga qoʻshish", "В корзину"),
  "basket.added": t("In basket", "Savatda", "В корзине"),
  "basket.remove": t("Remove", "Oʻchirish", "Удалить"),
  "basket.empty": t(
    "Add legs from search results or provider cards to plan a multi-stop trip.",
    "Koʻp bekatli safarni rejalash uchun qidiruv natijalari yoki provayder kartalaridan qismlar qoʻshing.",
    "Добавляйте участки из результатов поиска или карточек перевозчиков, чтобы спланировать поездку.",
  ),
  "basket.disclaimer": t(
    "Tickets are purchased separately through the transport providers. Connections are not guaranteed unless explicitly confirmed by the provider.",
    "Chiptalar transport provayderlari orqali alohida sotib olinadi. Provayder aniq tasdiqlamasa, ulanishlar kafolatlanmaydi.",
    "Билеты покупаются отдельно у перевозчиков. Стыковки не гарантируются, если перевозчик явно их не подтвердил.",
  ),
  "basket.total": t("Estimated total", "Taxminiy jami", "Примерная сумма"),
  "basket.partial": t(
    "Partial total: some legs have no known price",
    "Qisman jami: baʼzi qismlarning narxi nomaʼlum",
    "Частичная сумма: у некоторых участков цена неизвестна",
  ),
  "basket.noTotal": t(
    "No total: no real prices are known for these legs",
    "Jami yoʻq: bu qismlarning haqiqiy narxi nomaʼlum",
    "Без суммы: реальные цены этих участков неизвестны",
  ),
  "basket.mixed": t(
    "No total: prices are in different currencies",
    "Jami yoʻq: narxlar turli valyutalarda",
    "Без суммы: цены в разных валютах",
  ),
  "basket.clear": t("Clear basket", "Savatni tozalash", "Очистить корзину"),
  "basket.open": t("Continue to provider", "Provayderga oʻtish", "Перейти к перевозчику"),
} satisfies Record<string, Tr>;

export type Key = keyof typeof I18N;

/** Fill "{name}" placeholders. */
export function fill(text: string, vars?: Record<string, string | number>): string {
  return vars ? text.replace(/\{(\w+)\}/g, (_, k) => String(vars[k] ?? `{${k}}`)) : text;
}

export function isLang(v: unknown): v is Lang {
  return typeof v === "string" && (LANGS as readonly string[]).includes(v);
}

/** Region tiles on the landing page: verified places from the place-card pack, in three languages. */
export const REGION_TEXT: Record<string, { name: Tr; desc: Tr }> = {
  "tashkent-city": {
    name: t("Tashkent City", "Toshkent shahri", "Город Ташкент"),
    desc: t("The capital", "Poytaxt", "Столица"),
  },
  "tashkent-region": {
    name: t("Tashkent Region", "Toshkent viloyati", "Ташкентская область"),
    desc: t("Mountain escapes", "Togʻlar va dam olish", "Горный отдых"),
  },
  samarkand: {
    name: t("Samarkand", "Samarqand", "Самарканд"),
    desc: t("Registan Square", "Registon va tarix", "Площадь Регистан"),
  },
  bukhara: {
    name: t("Bukhara", "Buxoro", "Бухара"),
    desc: t("Islamic heritage", "Islom madaniyati markazi", "Исламское наследие"),
  },
  khorezm: {
    name: t("Khorezm", "Xorazm", "Хорезм"),
    desc: t("Khiva’s walled city", "Xiva va Ichan qalʼa", "Обнесённая стеной Хива"),
  },
  fergana: {
    name: t("Fergana", "Fargʻona", "Фергана"),
    desc: t("Traditional crafts", "Hunarmandchilik", "Традиционные ремёсла"),
  },
  andijan: {
    name: t("Andijan", "Andijon", "Андижан"),
    desc: t("Babur’s legacy", "Bobur merosi", "Наследие Бабура"),
  },
  namangan: {
    name: t("Namangan", "Namangan", "Наманган"),
    desc: t("City of flowers", "Gullar shahri", "Город цветов"),
  },
  kashkadarya: {
    name: t("Kashkadarya", "Qashqadaryo", "Кашкадарья"),
    desc: t("Shahrisabz heritage", "Shahrisabz merosi", "Наследие Шахрисабза"),
  },
  surkhandarya: {
    name: t("Surkhandarya", "Surxondaryo", "Сурхандарья"),
    desc: t("Ancient monuments", "Qadimiy yodgorliklar", "Древние памятники"),
  },
  jizzakh: {
    name: t("Jizzakh", "Jizzax", "Джизак"),
    desc: t("Zaamin mountains", "Zomin togʻlari", "Горы Заамина"),
  },
  syrdarya: {
    name: t("Syrdarya", "Sirdaryo", "Сырдарья"),
    desc: t("Riverside landscapes", "Daryo boʻyidagi manzaralar", "Речные пейзажи"),
  },
  navoi: {
    name: t("Navoi", "Navoiy", "Навои"),
    desc: t("Rabati Malik", "Raboti Malik", "Рабати-Малик"),
  },
  karakalpakstan: {
    name: t("Karakalpakstan", "Qoraqalpogʻiston", "Каракалпакстан"),
    desc: t("Desert fortresses", "Qadimiy qalʼalar", "Крепости пустыни"),
  },
};
