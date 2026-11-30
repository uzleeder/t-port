"""Everything T-AI says, in English, Uzbek (Latin) and Russian.

Templates only: every name, number, time and price filled in comes from validated input or search
data, never from a language model. ``say(key, lang, **values)`` falls back to English.
"""

from __future__ import annotations

from datetime import date

from app.ai.language import official_uz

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
        "uz": "Qayerdan yoʻlga chiqasiz?",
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
        "uz": "{destination}: qaysi kuni yoʻlga chiqasiz?",
        "ru": "{destination}: в какой день вы отправляетесь?",
    },
    "ask_travellers": {
        "en": "How many adults and children are travelling? Children's ages help too.",
        "uz": "Necha kishi borasiz: nechta katta va nechta bola? Bolalarning yoshi ham yordam beradi.",
        "ru": "Сколько взрослых и детей едут? Возраст детей тоже поможет.",
    },
    "abroad": {
        "en": "{place} ({country}) is outside Uzbekistan, and T-Port has no transport data there yet, so I can't compare journeys or prices for this trip. You can check the providers below directly; T-Port has not confirmed that they serve this route. Check entry and visa rules with official sources before you travel.",
        "uz": "{place} ({country}) Oʻzbekistondan tashqarida, T-Portda u yerga transport maʼlumotlari hali yoʻq, shuning uchun bu safar uchun variant va narxlarni solishtira olmayman. Quyidagi provayderlarda oʻzingiz tekshiring; ular bu yoʻnalishga xizmat qilishi T-Port tomonidan tasdiqlanmagan. Kirish va viza qoidalarini rasmiy manbalardan tekshiring.",
        "ru": "{place} ({country}) находится за пределами Узбекистана, а данных о транспорте туда в T-Port пока нет, поэтому сравнить варианты и цены для этой поездки я не могу. Проверьте у перевозчиков ниже; T-Port не подтверждал, что они обслуживают этот маршрут. Правила въезда и визы уточняйте в официальных источниках.",
    },
    "unknown_place": {
        "en": "T-AI covers places in Uzbekistan for now, and “{place}” isn't one it knows yet.",
        "uz": "Hozircha T-AI faqat Oʻzbekistondagi joylarni biladi, “{place}” esa hali roʻyxatda yoʻq.",
        "ru": "Пока T-AI знает только места в Узбекистане, а «{place}» среди них ещё нет.",
    },
    "days_vs_dates": {
        "en": "{start} to {end} is {span} calendar days and {nights} nights, but you said {days} days. Which is right?",
        "uz": "{start} – {end} bu {span} kalendar kun va {nights} kecha, siz esa {days} kun dedingiz. Qaysi biri toʻgʻri?",
        "ru": "С {start} по {end} — это {span} календарных дней и {nights} ночей, а вы указали {days} дней. Как правильно?",
    },
    "nights_vs_dates": {
        "en": "{start} to {end} is {span} nights, but you said {nights}. Which is right?",
        "uz": "{start} – {end} bu {span} kecha, siz esa {nights} dedingiz. Qaysi biri toʻgʻri?",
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
    "p_origin_unknown": {"en": "The starting point isn't a city T-Port covers yet.", "uz": "Joʻnash joyi hali T-Port qamrovida emas.", "ru": "Пункт отправления пока не охвачен T-Port."},
    "p_destination_unknown": {"en": "The destination isn't a city T-Port covers yet.", "uz": "Borish joyi hali T-Port qamrovida emas.", "ru": "Пункт назначения пока не охвачен T-Port."},
    "p_same": {"en": "Origin and destination are the same place.", "uz": "Joʻnash va borish joyi bir xil.", "ru": "Пункты отправления и назначения совпадают."},
    "p_bad_date": {"en": "The travel date could not be understood.", "uz": "Sayohat sanasini tushunolmadim.", "ru": "Не удалось понять дату поездки."},
    "p_past": {"en": "That date is in the past.", "uz": "Bu sana oʻtib ketgan.", "ru": "Эта дата уже прошла."},
    "p_far": {"en": "Dates more than {days} days ahead are not searchable yet.", "uz": "{days} kundan uzoq sanalarni hozircha qidirib boʻlmaydi.", "ru": "Даты дальше чем на {days} дней вперёд пока нельзя искать."},
    "p_all_excluded": {"en": "Every transport mode was excluded.", "uz": "Barcha transport turlari chiqarib tashlandi.", "ru": "Исключены все виды транспорта."},
    "p_times": {"en": "The latest departure time is before the earliest one.", "uz": "Eng kech joʻnash vaqti eng erta vaqtdan oldin.", "ru": "Самое позднее время отправления раньше самого раннего."},
    "p_currency": {
        "en": "Fares are listed in UZS and T-Port does not convert currencies; please give your budget in UZS instead of {cur}.",
        "uz": "Narxlar UZSda koʻrsatiladi va T-Port valyuta almashtirmaydi; byudjetni {cur} oʻrniga UZSda ayting.",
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
    "plan_need_days": {
        "en": "Tell me how many days the trip is and I'll make a day-by-day plan from T-Port's guide.",
        "uz": "Sayohat necha kunligini ayting, T-Port qoʻllanmasidan kunlik reja tuzib beraman.",
        "ru": "Скажите, на сколько дней поездка, и я составлю план по дням по путеводителю T-Port.",
    },
    "disclaimer": {
        "en": "T-AI only interprets your request. Prices, times and operators come from the listed data "
        "sources; place information comes from the sources listed with each place.",
        "uz": "T-AI faqat soʻrovingizni tushunadi. Narxlar, vaqtlar va tashuvchilar koʻrsatilgan "
        "manbalardan olinadi; joylar haqidagi maʼlumot har bir joy yonida koʻrsatilgan manbalardan.",
        "ru": "T-AI только понимает ваш запрос. Цены, время и перевозчики берутся из указанных "
        "источников; сведения о местах — из источников, указанных у каждого места.",
    },
    # --- itinerary and budget (AI-06/07) ------------------------------------------------------
    "plan_lead": {
        "en": "Here is a {days}-day plan made from T-Port's guide to {region}.",
        "uz": "T-Portning {region} boʻyicha qoʻllanmasidan tuzilgan {days} kunlik reja.",
        "ru": "Вот план на {days} дн., составленный по путеводителю T-Port «{region}».",
    },
    "plan_lead_route": {
        "en": "Here is a {days}-day plan following the route suggested in T-Port's guide to {region}.",
        "uz": "T-Portning {region} qoʻllanmasidagi tavsiya etilgan yoʻnalish asosida {days} kunlik reja.",
        "ru": "Вот план на {days} дн. по маршруту, предложенному в путеводителе T-Port «{region}».",
    },
    "plan_no_guide": {
        "en": "T-Port has no travel guide for {region} yet, so I can't suggest places there.",
        "uz": "T-Portda {region} uchun hali qoʻllanma yoʻq, shuning uchun joylarni taklif qila olmayman.",
        "ru": "У T-Port пока нет путеводителя по региону «{region}», поэтому предложить места я не могу.",
    },
    "budget_lead": {
        "en": "The cost breakdown counts only known prices; everything else is marked unknown.",
        "uz": "Xarajatlar hisobida faqat maʼlum narxlar bor; qolganlari “nomaʼlum” deb belgilangan.",
        "ru": "В расчёте расходов только известные цены; всё остальное отмечено как неизвестное.",
    },
    "n_no_hours": {
        "en": "T-Port has no opening hours or travel times between places: check them locally before you go.",
        "uz": "T-Portda ish vaqti va joylar orasidagi yoʻl vaqti yoʻq: borishdan oldin joyida aniqlang.",
        "ru": "У T-Port нет часов работы и времени в пути между местами: уточните их на месте заранее.",
    },
    "n_travel_days": {
        "en": "Day 1 includes the journey there, and T-Port doesn't know your arrival time, so keep that day light.",
        "uz": "1-kun yoʻl bilan oʻtadi va T-Port yetib kelish vaqtingizni bilmaydi, shuning uchun u kunni yengil rejalang.",
        "ru": "В первый день — дорога, а время вашего прибытия T-Port не знает, поэтому не перегружайте этот день.",
    },
    "n_outing_transport": {
        "en": "Days marked “Trip out” are places the guide describes as a separate excursion: check how to get there first.",
        "uz": "“Shahardan tashqariga” deb belgilangan kunlar — qoʻllanmada alohida sayohat deb yozilgan joylar: avval qanday borishni aniqlang.",
        "ru": "Дни с пометкой «Выезд» — места, которые путеводитель описывает как отдельную поездку: сначала узнайте, как туда добраться.",
    },
    "n_guide_exhausted": {
        "en": "T-Port's guide has no more places for {region}, so the remaining days are left free.",
        "uz": "T-Port qoʻllanmasida {region} boʻyicha boshqa joy yoʻq, shuning uchun qolgan kunlar boʻsh qoldirildi.",
        "ru": "Других мест в путеводителе «{region}» нет, поэтому оставшиеся дни свободны.",
    },
    "n_interests_unmatched": {
        "en": "The guide has nothing specific for: {interests}.",
        "uz": "Qoʻllanmada quyidagilar uchun alohida joy yoʻq: {interests}.",
        "ru": "В путеводителе нет ничего конкретного для: {interests}.",
    },
    "n_text_en": {
        "en": "",
        "uz": "Joylar tavsifi qoʻllanmaning inglizcha matnidan tarjima qilingan; manbalar asl tilida.",
        "ru": "Описания мест пока на английском языке.",
    },
    "b_mixed_currency": {
        "en": "The costs are in different currencies and T-Port doesn't convert currencies, so there is no single total.",
        "uz": "Xarajatlar turli valyutalarda, T-Port esa valyuta ayirboshlamaydi, shuning uchun umumiy summa yoʻq.",
        "ru": "Расходы в разных валютах, а T-Port не конвертирует валюты, поэтому общей суммы нет.",
    },
    "b_per_traveller": {
        "en": "The fare is for one ticket: tell me how many people are travelling to count all tickets.",
        "uz": "Narx bitta chipta uchun: hamma chiptalarni hisoblash uchun necha kishi borishini ayting.",
        "ru": "Цена указана за один билет: скажите, сколько человек едет, чтобы посчитать все билеты.",
    },
    "b_budget_excludes_flights": {
        "en": "Your budget excludes flights.",
        "uz": "Byudjetingizga aviachiptalar kirmaydi.",
        "ru": "Ваш бюджет не включает авиаперелёты.",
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
        "uz": "{route} boʻyicha {n} ta variant topdim.",
        "ru": "Я нашёл вариантов: {n} ({route}).",
    },
    "top": {
        "en": "Sorted by {basis}, the top result is {desc}.",
        "uz": "Saralash mezoni — {basis}; eng yaxshisi: {desc}.",
        "ru": "По критерию «{basis}» лучший вариант: {desc}.",
    },
    "price_is": {"en": "That price is {kind}.", "uz": "Bu narx — {kind}.", "ru": "Эта цена — {kind}."},
    "stale": {
        "en": "Its data has not been refreshed recently, so check the schedule before you travel.",
        "uz": "Maʼlumot yaqinda yangilanmagan, joʻnashdan oldin jadvalni tekshiring.",
        "ru": "Данные давно не обновлялись, проверьте расписание перед поездкой.",
    },
    "source": {"en": "Source: {names}.", "uz": "Manba: {names}.", "ru": "Источник: {names}."},
    "applied": {"en": "Applied: {items}.", "uz": "Qoʻllangan: {items}.", "ru": "Учтено: {items}."},
    "demo": {
        "en": "These results come from demonstration data, not real schedules.",
        "uz": "Bu natijalar namunaviy (demo) maʼlumotdan, haqiqiy jadval emas.",
        "ru": "Это демонстрационные данные, а не реальное расписание.",
    },
    "no_match": {
        "en": "I couldn't find a matching journey from {route} in the data T-Port currently has{why}. {hint}",
        "uz": "{route} boʻyicha T-Portdagi maʼlumotlarda mos sayohat topilmadi{why}. {hint}",
        "ru": "В данных T-Port не нашлось подходящей поездки ({route}){why}. {hint}",
    },
    "hint": {
        "en": "Try a different date, more transport modes, or a wider time window.",
        "uz": "Boshqa sana, koʻproq transport turi yoki kengroq vaqtni sinab koʻring.",
        "ru": "Попробуйте другую дату, больше видов транспорта или шире окно времени.",
    },
    "hint_direct": {
        "en": "Try allowing a change, a different date, or more transport modes.",
        "uz": "Bir marta almashishga ruxsat bering, boshqa sana yoki koʻproq transport turini tanlang.",
        "ru": "Разрешите пересадку, выберите другую дату или больше видов транспорта.",
    },
    "no_verified": {
        "en": "I cannot verify current prices or availability for this route yet. You can check the following transport providers",
        "uz": "Bu yoʻnalish uchun joriy narx va joylarni hozircha tasdiqlay olmayman. Quyidagi transport provayderlarida tekshirishingiz mumkin",
        "ru": "Пока я не могу проверить текущие цены и наличие мест на этом маршруте. Вы можете проверить у этих перевозчиков",
    },
    "also_check": {
        "en": " You can also check prices and seats directly with: {names}.",
        "uz": " Narx va joylarni toʻgʻridan-toʻgʻri bu yerda ham tekshiring: {names}.",
        "ru": " Цены и места также можно проверить напрямую: {names}.",
    },
}  # fmt: skip

BASIS = {
    "price": {"en": "the lowest fare", "uz": "eng arzon narx", "ru": "самая низкая цена"},
    "duration": {
        "en": "the shortest travel time",
        "uz": "eng qisqa yoʻl vaqti",
        "ru": "самое короткое время в пути",
    },
    "departure": {"en": "the earliest departure", "uz": "eng erta joʻnash", "ru": "самое раннее отправление"},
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
    "estimated": {"en": "an estimate, not a fixed fare", "uz": "taxmin, qatʼiy narx emas", "ru": "оценка, а не точная цена"},
    "demo": {"en": "demonstration data, not a real fare", "uz": "namunaviy maʼlumot, haqiqiy narx emas", "ru": "демо-данные, не реальная цена"},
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
    "direct": {"en": "direct", "uz": "toʻgʻridan-toʻgʻri", "ru": "без пересадок"},
    "n": {"en": "{n} change{s} ({hubs})", "uz": "{n} ta almashish ({hubs})", "ru": "пересадок: {n} ({hubs})"},
}
_DESC = {
    "en": "the {modes} by {operators}, {when}, {changes}, taking {taking}, from {price}",
    "uz": "{modes} ({operators}), {when}, {changes}, yoʻlda {taking}, narxi {price}dan",
    "ru": "{modes} ({operators}), {when}, {changes}, в пути {taking}, от {price}",
}
_WHEN = {
    "dep": {"en": "departing {t}", "uz": "joʻnash {t}", "ru": "отправление в {t}"},
    "flex": {
        "en": "with a flexible departure time",
        "uz": "joʻnash vaqti moslashuvchan",
        "ru": "время отправления гибкое",
    },
    "arr": {"en": ", arriving {t}", "uz": ", yetib kelish {t}", "ru": ", прибытие в {t}"},
}
_APPLIED = {
    "arrive": {"en": "arriving by {t}", "uz": "{t} gacha yetib borish", "ru": "прибытие до {t}"},
    "window": {
        "en": "departing between {lo} and {hi}",
        "uz": "{lo}–{hi} oraligʻida joʻnash",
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
        "uz": "Har bir transport turi boʻyicha eng yaxshisi: {lines}.",
        "ru": "Лучший вариант по видам транспорта: {lines}.",
    },
    "one": {
        "en": "Only one transport mode has matching journeys, so there is nothing to compare.",
        "uz": "Faqat bitta transport turida mos variant bor, solishtiradigan narsa yoʻq.",
        "ru": "Подходящие варианты есть только для одного вида транспорта, сравнивать нечего.",
    },
}
_WHY = {
    "over_budget": {"en": "{n} option(s) were over your budget", "uz": "{n} ta variant byudjetdan oshdi", "ru": "{n} вариант(ов) дороже вашего бюджета"},
    "window_arrival": {"en": "{n} did not fit your arrival or departure time", "uz": "{n} tasi vaqtingizga toʻgʻri kelmadi", "ru": "{n} не подошли по времени"},
    "window": {"en": "{n} did not fit your preferred time", "uz": "{n} tasi tanlangan vaqtga toʻgʻri kelmadi", "ru": "{n} не подошли по времени"},
    "departed": {"en": "{n} had already left", "uz": "{n} tasi allaqachon joʻnab ketgan", "ru": "{n} уже отправились"},
    "expired": {"en": "{n} were hidden because their data is out of date", "uz": "{n} tasi maʼlumoti eskirgani uchun yashirildi", "ru": "{n} скрыты: данные устарели"},
    "failed": {"en": "{names} could not be reached", "uz": "{names} javob bermadi", "ru": "{names} не ответили"},
}  # fmt: skip


DAY_KIND = {
    "route": {"en": "Guide's route", "uz": "Qoʻllanma yoʻnalishi", "ru": "Маршрут путеводителя"},
    "guide": {"en": "From the guide", "uz": "Qoʻllanmadan", "ru": "Из путеводителя"},
    "outing": {"en": "Trip out", "uz": "Shahardan tashqariga", "ru": "Выезд"},
    "free": {"en": "Free day", "uz": "Boʻsh kun", "ru": "Свободный день"},
    "options": {"en": "Choose one", "uz": "Bittasini tanlang", "ru": "Выберите одно"},
}
INTEREST = {
    "history": {"en": "history", "uz": "tarix", "ru": "история"},
    "kids": {"en": "children's activities", "uz": "bolalar uchun", "ru": "для детей"},
    "food": {"en": "food", "uz": "taomlar", "ru": "еда"},
    "nature": {"en": "nature", "uz": "tabiat", "ru": "природа"},
    "museums": {"en": "museums", "uz": "muzeylar", "ru": "музеи"},
    "shopping": {"en": "shopping", "uz": "xarid", "ru": "покупки"},
}
BUDGET_LINE = {
    "transport_out": {"en": "Transport there", "uz": "Borish yoʻli", "ru": "Дорога туда"},
    "children_tickets": {"en": "Children's tickets", "uz": "Bolalar chiptalari", "ru": "Детские билеты"},
    "transport_back": {"en": "Return journey", "uz": "Qaytish yoʻli", "ru": "Обратная дорога"},
    "lodging": {"en": "Accommodation", "uz": "Turar joy", "ru": "Проживание"},
    "meals": {"en": "Food", "uz": "Ovqat", "ru": "Питание"},
    "daily": {"en": "Daily spending", "uz": "Kunlik xarajat", "ru": "Расходы в день"},
    "sights": {"en": "Entrance tickets", "uz": "Kirish chiptalari", "ru": "Входные билеты"},
    "local_transport": {"en": "Local transport", "uz": "Mahalliy transport", "ru": "Местный транспорт"},
}
BUDGET_REASON = {
    "no_fare": {"en": "no real fare found", "uz": "haqiqiy narx topilmadi", "ru": "реальная цена не найдена"},
    "not_searched": {"en": "not searched", "uz": "qidirilmagan", "ru": "не искали"},
    "not_in_data": {
        "en": "not in T-Port's data",
        "uz": "T-Port maʼlumotlarida yoʻq",
        "ru": "нет в данных T-Port",
    },
    "no_rate": {"en": "no price given", "uz": "narx aytilmagan", "ru": "цена не указана"},
    "no_nights": {
        "en": "number of nights unknown",
        "uz": "kechalar soni nomaʼlum",
        "ru": "число ночей неизвестно",
    },
    "no_days": {"en": "number of days unknown", "uz": "kunlar soni nomaʼlum", "ru": "число дней неизвестно"},
    "no_travellers": {
        "en": "number of travellers unknown",
        "uz": "sayohatchilar soni nomaʼlum",
        "ru": "число путешественников неизвестно",
    },
    "budget_excludes_flights": {
        "en": "not in your budget (flights excluded)",
        "uz": "byudjetga kirmaydi (aviachiptalarsiz)",
        "ru": "не входит в бюджет (без перелётов)",
    },
    "estimate": {
        "en": "price range, not added",
        "uz": "taxminiy narx, qoʻshilmadi",
        "ru": "диапазон цен, не учтён",
    },
}
BUDGET_UNIT = {
    "ticket": {
        "en": "{price} × {count} ticket(s)",
        "uz": "{price} × {count} ta chipta",
        "ru": "{price} × {count} билет(а)",
    },
    "night": {
        "en": "{price} × {count} night(s)",
        "uz": "{price} × {count} kecha",
        "ru": "{price} × {count} ноч.",
    },
    "night_person": {
        "en": "{price} per person × {count} person-night(s)",
        "uz": "kishi boshiga {price} × {count}",
        "ru": "{price} с человека × {count}",
    },
    "day": {"en": "{price} × {count} day(s)", "uz": "{price} × {count} kun", "ru": "{price} × {count} дн."},
    "day_person": {
        "en": "{price} per person × {count} person-day(s)",
        "uz": "kishi boshiga {price} × {count}",
        "ru": "{price} с человека × {count}",
    },
    "rate": {"en": "{price} a {unit}", "uz": "{price} / {unit}", "ru": "{price} / {unit}"},
    "range": {
        "en": "{low}–{high} per ticket",
        "uz": "chipta uchun {low}–{high}",
        "ru": "{low}–{high} за билет",
    },
}
UNIT_WORD = {
    "night": {"en": "night", "uz": "kecha", "ru": "ночь"},
    "day": {"en": "day", "uz": "kun", "ru": "день"},
    "ticket": {"en": "ticket", "uz": "chipta", "ru": "билет"},
}


def money(amount, currency: str) -> str:
    """1 500 000 UZS, 50 USD, 12.50 EUR: digits grouped with spaces; never converted."""
    q = amount.quantize(1) if amount == amount.to_integral_value() else amount.quantize(type(amount)("0.01"))
    text = f"{q:,}".replace(",", " ")
    return f"{text} {currency}"


def say(key: str, lang: Lang, **values) -> str:
    table = _T[key]
    text = (table.get(lang) or table["en"]).format(**values)
    return official_uz(text) if lang == "uz" else text


def pick(table: dict[str, dict[str, str]], key: str, lang: Lang) -> str:
    row = table[key]
    text = row.get(lang) or row["en"]
    return official_uz(text) if lang == "uz" else text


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
        return official_uz(latin[0])
    return location.name
