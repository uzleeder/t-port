"""Everything T-AI says, in English, Uzbek (Latin) and Russian.

Templates only: every name, number, time and price filled in comes from validated input or search
data, never from a language model. ``say(key, lang, **values)`` falls back to English.
"""

from __future__ import annotations

from datetime import date

Lang = str  # "en" | "uz" | "ru"

_T: dict[str, dict[str, str]] = {
    # --- questions ---------------------------------------------------------------------------
    "ask_route": {
        "en": "Where are you travelling from, and where to? For example: “Tashkent to Bukhara on Friday”.",
        "uz": "Qayerdan qayerga borasiz? Masalan: “Toshkentdan Buxoroga juma kuni”.",
        "ru": "Откуда и куда вы едете? Например: «из Ташкента в Бухару в пятницу».",
    },
    "ask_origin": {
        "en": "Where will you be starting from?",
        "uz": "Qayerdan yo‘lga chiqasiz?",
        "ru": "Откуда вы отправляетесь?",
    },
    "ask_destination": {
        "en": "Where would you like to go?",
        "uz": "Qayerga bormoqchisiz?",
        "ru": "Куда вы хотите поехать?",
    },
    "ask_date": {
        "en": "Which day do you want to travel from {origin} to {destination}?",
        "uz": "{origin} → {destination}: qaysi kuni borasiz?",
        "ru": "{origin} → {destination}: в какой день вы едете?",
    },
    "ask_trip_dates": {
        "en": "When is the trip to {destination}, and for how many days?",
        "uz": "{destination}: sayohat qachon va necha kunga?",
        "ru": "{destination}: когда поездка и на сколько дней?",
    },
    "ask_start": {
        "en": "Which day do you leave for {destination}?",
        "uz": "{destination}: qaysi kuni yo‘lga chiqasiz?",
        "ru": "{destination}: в какой день вы отправляетесь?",
    },
    "ask_travellers": {
        "en": "How many adults and children are travelling? Children's ages help too.",
        "uz": "Necha kishi borasiz: nechta katta va nechta bola? Bolalarning yoshi ham yordam beradi.",
        "ru": "Сколько взрослых и детей едут? Возраст детей тоже поможет.",
    },
    "abroad": {
        "en": "{place} ({country}) is outside Uzbekistan, and T-Port has no transport data there yet, so I can't compare journeys or prices for this trip. You can check the providers below directly; T-Port has not confirmed that they serve this route. Check entry and visa rules with official sources before you travel.",
        "uz": "{place} ({country}) O‘zbekistondan tashqarida, T-Portda u yerga transport ma’lumotlari hali yo‘q, shuning uchun bu safar uchun variant va narxlarni solishtira olmayman. Quyidagi provayderlarda o‘zingiz tekshiring; ular bu yo‘nalishga xizmat qilishi T-Port tomonidan tasdiqlanmagan. Kirish va viza qoidalarini rasmiy manbalardan tekshiring.",
        "ru": "{place} ({country}) находится за пределами Узбекистана, а данных о транспорте туда в T-Port пока нет, поэтому сравнить варианты и цены для этой поездки я не могу. Проверьте у перевозчиков ниже; T-Port не подтверждал, что они обслуживают этот маршрут. Правила въезда и визы уточняйте в официальных источниках.",
    },
    "unknown_place": {
        "en": "T-AI covers places in Uzbekistan for now, and “{place}” isn't one it knows yet.",
        "uz": "Hozircha T-AI faqat O‘zbekistondagi joylarni biladi, “{place}” esa hali ro‘yxatda yo‘q.",
        "ru": "Пока T-AI знает только места в Узбекистане, а «{place}» среди них ещё нет.",
    },
    "days_vs_dates": {
        "en": "{start} to {end} is {span} calendar days and {nights} nights, but you said {days} days. Which is right?",
        "uz": "{start} – {end} bu {span} kalendar kun va {nights} kecha, siz esa {days} kun dedingiz. Qaysi biri to‘g‘ri?",
        "ru": "С {start} по {end} — это {span} календарных дней и {nights} ночей, а вы указали {days} дней. Как правильно?",
    },
    "nights_vs_dates": {
        "en": "{start} to {end} is {span} nights, but you said {nights}. Which is right?",
        "uz": "{start} – {end} bu {span} kecha, siz esa {nights} dedingiz. Qaysi biri to‘g‘ri?",
        "ru": "С {start} по {end} — это {span} ночей, а вы указали {nights}. Как правильно?",
    },
    "end_before_start": {
        "en": "The trip ends before it starts. Could you check the dates?",
        "uz": "Sayohat boshlanishidan oldin tugayapti. Sanalarni tekshirib bering.",
        "ru": "Поездка заканчивается раньше, чем начинается. Проверьте, пожалуйста, даты.",
    },
    "trip_beyond_window": {
        "en": "I've noted your trip. Transport can only be searched up to {days} days ahead, so I can't check journeys for {date} yet.",
        "uz": "Sayohatingizni yozib oldim. Transportni faqat {days} kun oldinga qidirish mumkin, shuning uchun {date} uchun hali tekshira olmayman.",
        "ru": "Я записал вашу поездку. Транспорт можно искать только на {days} дней вперёд, поэтому на {date} проверить пока не могу.",
    },
    # --- validation problems (from app/ai/intent.py), by their English text ------------------
    "p_origin_unknown": {"en": "The starting point isn't a city T-Port covers yet.", "uz": "Jo‘nash joyi hali T-Port qamrovida emas.", "ru": "Пункт отправления пока не охвачен T-Port."},
    "p_destination_unknown": {"en": "The destination isn't a city T-Port covers yet.", "uz": "Borish joyi hali T-Port qamrovida emas.", "ru": "Пункт назначения пока не охвачен T-Port."},
    "p_same": {"en": "Origin and destination are the same place.", "uz": "Jo‘nash va borish joyi bir xil.", "ru": "Пункты отправления и назначения совпадают."},
    "p_bad_date": {"en": "The travel date could not be understood.", "uz": "Sayohat sanasini tushunolmadim.", "ru": "Не удалось понять дату поездки."},
    "p_past": {"en": "That date is in the past.", "uz": "Bu sana o‘tib ketgan.", "ru": "Эта дата уже прошла."},
    "p_far": {"en": "Dates more than {days} days ahead are not searchable yet.", "uz": "{days} kundan uzoq sanalarni hozircha qidirib bo‘lmaydi.", "ru": "Даты дальше чем на {days} дней вперёд пока нельзя искать."},
    "p_all_excluded": {"en": "Every transport mode was excluded.", "uz": "Barcha transport turlari chiqarib tashlandi.", "ru": "Исключены все виды транспорта."},
    "p_times": {"en": "The latest departure time is before the earliest one.", "uz": "Eng kech jo‘nash vaqti eng erta vaqtdan oldin.", "ru": "Самое позднее время отправления раньше самого раннего."},
    "p_currency": {
        "en": "Fares are listed in UZS and T-Port does not convert currencies; please give your budget in UZS instead of {cur}.",
        "uz": "Narxlar UZSda ko‘rsatiladi va T-Port valyuta almashtirmaydi; byudjetni {cur} o‘rniga UZSda ayting.",
        "ru": "Цены указаны в UZS, а T-Port не конвертирует валюты; укажите бюджет в UZS вместо {cur}.",
    },
    # --- quick replies -------------------------------------------------------------------------
    "today": {"en": "Today", "uz": "Bugun", "ru": "Сегодня"},
    "tomorrow": {"en": "Tomorrow", "uz": "Ertaga", "ru": "Завтра"},
    "today_text": {"en": "today", "uz": "bugun", "ru": "сегодня"},
    "tomorrow_text": {"en": "tomorrow", "uz": "ertaga", "ru": "завтра"},
    # --- trip summary notes -----------------------------------------------------------------
    "span": {
        "en": "{span} calendar days and {nights} nights.",
        "uz": "{span} kalendar kun va {nights} kecha.",
        "ru": "{span} календарных дней и {nights} ночей.",
    },
    "year": {
        "en": "No year was given, so I assumed {year}.",
        "uz": "Yil aytilmadi, shuning uchun {year}-yil deb oldim.",
        "ru": "Год не указан, поэтому я взял {year} год.",
    },
    "ages_partial": {
        "en": "Not every child's age was given.",
        "uz": "Hamma bolalarning yoshi aytilmadi.",
        "ru": "Указан возраст не всех детей.",
    },
    "itinerary_soon": {
        "en": "Day-by-day itineraries and budgets are not available in T-AI yet; below are the transport options I can check.",
        "uz": "Kunlik reja va byudjet hisobi T-AIda hali yo‘q; quyida tekshira oladigan transport variantlari.",
        "ru": "Подробные планы по дням и бюджеты в T-AI пока недоступны; ниже — варианты транспорта, которые я могу проверить.",
    },
    "trip_saved": {
        "en": "Got it: {summary}.",
        "uz": "Tushundim: {summary}.",
        "ru": "Понял: {summary}.",
    },
    "reset": {
        "en": "Okay, starting a new trip. Where would you like to go?",
        "uz": "Mayli, yangi sayohatni boshlaymiz. Qayerga bormoqchisiz?",
        "ru": "Хорошо, начнём новую поездку. Куда вы хотите поехать?",
    },
    # --- explanations (search results) ---------------------------------------------------------
    "found": {
        "en": "I found {n} option(s) from {route}.",
        "uz": "{route} bo‘yicha {n} ta variant topdim.",
        "ru": "Я нашёл вариантов: {n} ({route}).",
    },
    "top": {
        "en": "Sorted by {basis}, the top result is {desc}.",
        "uz": "{basis} bo‘yicha eng yaxshisi: {desc}.",
        "ru": "По критерию «{basis}» лучший вариант: {desc}.",
    },
    "price_is": {"en": "That price is {kind}.", "uz": "Bu narx — {kind}.", "ru": "Эта цена — {kind}."},
    "stale": {
        "en": "Its data has not been refreshed recently, so check the schedule before you travel.",
        "uz": "Ma’lumot yaqinda yangilanmagan, jo‘nashdan oldin jadvalni tekshiring.",
        "ru": "Данные давно не обновлялись, проверьте расписание перед поездкой.",
    },
    "source": {"en": "Source: {names}.", "uz": "Manba: {names}.", "ru": "Источник: {names}."},
    "applied": {"en": "Applied: {items}.", "uz": "Qo‘llangan: {items}.", "ru": "Учтено: {items}."},
    "demo": {
        "en": "These results come from demonstration data, not real schedules.",
        "uz": "Bu natijalar namunaviy (demo) ma’lumotdan, haqiqiy jadval emas.",
        "ru": "Это демонстрационные данные, а не реальное расписание.",
    },
    "no_match": {
        "en": "I couldn't find a matching journey from {route} in the data T-Port currently has{why}. {hint}",
        "uz": "{route} bo‘yicha T-Portdagi ma’lumotlarda mos sayohat topilmadi{why}. {hint}",
        "ru": "В данных T-Port не нашлось подходящей поездки ({route}){why}. {hint}",
    },
    "hint": {
        "en": "Try a different date, more transport modes, or a wider time window.",
        "uz": "Boshqa sana, ko‘proq transport turi yoki kengroq vaqtni sinab ko‘ring.",
        "ru": "Попробуйте другую дату, больше видов транспорта или шире окно времени.",
    },
    "hint_direct": {
        "en": "Try allowing a change, a different date, or more transport modes.",
        "uz": "Bir marta almashishga ruxsat bering, boshqa sana yoki ko‘proq transport turini tanlang.",
        "ru": "Разрешите пересадку, выберите другую дату или больше видов транспорта.",
    },
    "no_verified": {
        "en": "I cannot verify current prices or availability for this route yet. You can check the following transport providers",
        "uz": "Bu yo‘nalish uchun joriy narx va joylarni hozircha tasdiqlay olmayman. Quyidagi transport provayderlarida tekshirishingiz mumkin",
        "ru": "Пока я не могу проверить текущие цены и наличие мест на этом маршруте. Вы можете проверить у этих перевозчиков",
    },
    "also_check": {
        "en": " You can also check prices and seats directly with: {names}.",
        "uz": " Narx va joylarni to‘g‘ridan-to‘g‘ri bu yerda ham tekshiring: {names}.",
        "ru": " Цены и места также можно проверить напрямую: {names}.",
    },
}  # fmt: skip

BASIS = {
    "price": {"en": "the lowest fare", "uz": "eng arzon narx", "ru": "самая низкая цена"},
    "duration": {
        "en": "the shortest travel time",
        "uz": "eng qisqa yo‘l vaqti",
        "ru": "самое короткое время в пути",
    },
    "departure": {"en": "the earliest departure", "uz": "eng erta jo‘nash", "ru": "самое раннее отправление"},
    "transfers": {"en": "the fewest changes", "uz": "eng kam almashish", "ru": "наименьшее число пересадок"},
    "recommended": {
        "en": "the best balance of price, time and changes",
        "uz": "narx, vaqt va almashishlar muvozanati",
        "ru": "баланс цены, времени и пересадок",
    },
}
PRICE_KIND = {
    "confirmed": {"en": "a live fare from the source", "uz": "manbadan olingan joriy narx", "ru": "актуальная цена из источника"},
    "indicative": {
        "en": "an indicative fare; confirm it with the operator before travelling",
        "uz": "taxminiy narx; safardan oldin tashuvchida tasdiqlang",
        "ru": "ориентировочная цена; уточните её у перевозчика перед поездкой",
    },
    "estimated": {"en": "an estimate, not a fixed fare", "uz": "taxmin, qat’iy narx emas", "ru": "оценка, а не точная цена"},
    "demo": {"en": "demonstration data, not a real fare", "uz": "namunaviy ma’lumot, haqiqiy narx emas", "ru": "демо-данные, не реальная цена"},
}  # fmt: skip
MODE = {
    "train": {"en": "train", "uz": "poyezd", "ru": "поезд"},
    "bus": {"en": "bus", "uz": "avtobus", "ru": "автобус"},
    "flight": {"en": "flight", "uz": "samolyot", "ru": "самолёт"},
    "taxi": {"en": "taxi", "uz": "taksi", "ru": "такси"},
}
_MONTHS = {
    "uz": ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"],
    "ru": ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"],
}  # fmt: skip
_WEEKDAYS = {
    "uz": ["dushanba", "seshanba", "chorshanba", "payshanba", "juma", "shanba", "yakshanba"],
    "ru": ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"],
}


# Phrases used to describe search results (app/ai/service.py).
_CHANGES = {
    "direct": {"en": "direct", "uz": "to‘g‘ridan-to‘g‘ri", "ru": "без пересадок"},
    "n": {"en": "{n} change{s} ({hubs})", "uz": "{n} ta almashish ({hubs})", "ru": "пересадок: {n} ({hubs})"},
}
_DESC = {
    "en": "the {modes} by {operators}, {when}, {changes}, taking {taking}, from {price}",
    "uz": "{modes} ({operators}), {when}, {changes}, yo‘lda {taking}, narxi {price}dan",
    "ru": "{modes} ({operators}), {when}, {changes}, в пути {taking}, от {price}",
}
_WHEN = {
    "dep": {"en": "departing {t}", "uz": "jo‘nash {t}", "ru": "отправление в {t}"},
    "flex": {
        "en": "with a flexible departure time",
        "uz": "jo‘nash vaqti moslashuvchan",
        "ru": "время отправления гибкое",
    },
    "arr": {"en": ", arriving {t}", "uz": ", yetib kelish {t}", "ru": ", прибытие в {t}"},
}
_APPLIED = {
    "arrive": {"en": "arriving by {t}", "uz": "{t} gacha yetib borish", "ru": "прибытие до {t}"},
    "window": {
        "en": "departing between {lo} and {hi}",
        "uz": "{lo}–{hi} oralig‘ida jo‘nash",
        "ru": "отправление с {lo} до {hi}",
    },
    "any_time": {"en": "any time", "uz": "istalgan vaqt", "ru": "любое время"},
    "midnight": {"en": "midnight", "uz": "yarim tun", "ru": "полночь"},
    "price": {"en": "up to {p} UZS", "uz": "{p} UZSgacha", "ru": "до {p} UZS"},
    "direct": {"en": "direct journeys only", "uz": "faqat almashishsiz", "ru": "только без пересадок"},
    "prefer": {"en": "preferring {m}", "uz": "afzal: {m}", "ru": "предпочтение: {m}"},
    "or": {"en": " or ", "uz": " yoki ", "ru": " или "},
}
_COMPARE = {
    "best": {
        "en": "Best option by mode: {lines}.",
        "uz": "Har bir transport turi bo‘yicha eng yaxshisi: {lines}.",
        "ru": "Лучший вариант по видам транспорта: {lines}.",
    },
    "one": {
        "en": "Only one transport mode has matching journeys, so there is nothing to compare.",
        "uz": "Faqat bitta transport turida mos variant bor, solishtiradigan narsa yo‘q.",
        "ru": "Подходящие варианты есть только для одного вида транспорта, сравнивать нечего.",
    },
}
_WHY = {
    "over_budget": {"en": "{n} option(s) were over your budget", "uz": "{n} ta variant byudjetdan oshdi", "ru": "{n} вариант(ов) дороже вашего бюджета"},
    "window_arrival": {"en": "{n} did not fit your arrival or departure time", "uz": "{n} tasi vaqtingizga to‘g‘ri kelmadi", "ru": "{n} не подошли по времени"},
    "window": {"en": "{n} did not fit your preferred time", "uz": "{n} tasi tanlangan vaqtga to‘g‘ri kelmadi", "ru": "{n} не подошли по времени"},
    "departed": {"en": "{n} had already left", "uz": "{n} tasi allaqachon jo‘nab ketgan", "ru": "{n} уже отправились"},
    "expired": {"en": "{n} were hidden because their data is out of date", "uz": "{n} tasi ma’lumoti eskirgani uchun yashirildi", "ru": "{n} скрыты: данные устарели"},
    "failed": {"en": "{names} could not be reached", "uz": "{names} javob bermadi", "ru": "{names} не ответили"},
}  # fmt: skip


def say(key: str, lang: Lang, **values) -> str:
    table = _T[key]
    return (table.get(lang) or table["en"]).format(**values)


def pick(table: dict[str, dict[str, str]], key: str, lang: Lang) -> str:
    row = table[key]
    return row.get(lang) or row["en"]


def day(d: date, lang: Lang, *, weekday: bool = True) -> str:
    """25 November (Wednesday) / 25-noyabr (chorshanba) / 25 ноября (среда)."""
    if lang == "uz":
        s = f"{d.day}-{_MONTHS['uz'][d.month - 1]}"
        return f"{s} ({_WEEKDAYS['uz'][d.weekday()]})" if weekday else s
    if lang == "ru":
        s = f"{d.day} {_MONTHS['ru'][d.month - 1]}"
        return f"{s} ({_WEEKDAYS['ru'][d.weekday()]})" if weekday else s
    return f"{d:%A} {d.day} {d:%B}" if weekday else f"{d.day} {d:%B}"


def place_name(location, lang: Lang) -> str:
    """The catalogue name in the reply language: an Uzbek Latin or Russian alias when there is one."""
    if location is None:
        return ""
    cyrillic = [a for a in location.aliases if any("Ѐ" <= c <= "ӿ" for c in a)]
    latin = [a for a in location.aliases if a not in cyrillic and a != location.name and " " not in a]
    if lang == "ru" and cyrillic:
        return cyrillic[0]
    if lang == "uz" and latin:
        return latin[0]
    return location.name
