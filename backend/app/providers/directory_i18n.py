"""Uzbek (official Latin) and Russian text for the provider directory, used when T-AI answers in
those languages. The English text in ``directory.py`` is the original; these say the same thing
and add nothing. Provider names are proper names and stay as they are.
"""

from __future__ import annotations

_DESCRIPTION: dict[str, dict[str, str]] = {
    "uzbekistan-railways": {
        "uz": "Poyezdlar jadvali, joriy narxlar va boʻsh joylarni temir yoʻlning rasmiy saytida tekshiring.",
        "ru": "Расписание поездов, актуальные цены и свободные места — на официальном сайте железной дороги.",
    },
    "uzbekistan-airways": {
        "uz": "Ichki va xalqaro reyslar, aviakompaniyaning oʻz saytida band qilinadi.",
        "ru": "Внутренние и международные рейсы, бронирование на сайте авиакомпании.",
    },
    "silk-avia": {
        "uz": "Asosan ichki yoʻnalishlarga ixtisoslashgan mintaqaviy aviakompaniya; chiptalar oʻz bron saytida.",
        "ru": "Региональная авиакомпания, в основном внутренние рейсы; бронирование на её собственном сайте.",
    },
    "centrum-air": {
        "uz": "Toshkentda joylashgan aviakompaniya; chiptalar oʻz saytida sotiladi.",
        "ru": "Авиакомпания из Ташкента; билеты продаются на её сайте.",
    },
    "qanot-sharq": {
        "uz": "Muntazam reyslar aviakompaniya saytida. Charter reyslarni u yerda band qilib boʻlmasligi mumkin.",
        "ru": "Регулярные рейсы на сайте авиакомпании. Чартерные рейсы там могут быть недоступны.",
    },
    "avtoticket": {
        "uz": "Oʻzbekiston avtovokzallari uchun shaharlararo avtobus chiptalari onlayn.",
        "ru": "Билеты на междугородние автобусы с автовокзалов Узбекистана онлайн.",
    },
    "uzbus": {
        "uz": "Raqamli transport markazining avtobus chiptalari ilovasi (Android).",
        "ru": "Приложение Цифрового транспортного центра для покупки билетов на автобус (Android).",
    },
    "atto": {
        "uz": "Bir necha turdagi transport uchun toʻlov kartasi va ilova.",
        "ru": "Транспортная карта и приложение для оплаты разных видов транспорта.",
    },
    "yandex-go": {
        "uz": "Oʻzbekiston shaharlarida taksi chaqirish. Shaharlararo safarlar va narxlar faqat Yandex Go ilovasida koʻrinadi.",
        "ru": "Заказ такси в городах Узбекистана. Междугородние поездки и цены видны только в приложении Yandex Go.",
    },
    "indrive": {
        "uz": "Haydovchilar soʻrovingizga javob beradigan shaharlararo safarlar. Soʻrov tasdiqlangan safar emas.",
        "ru": "Междугородние поездки, водители откликаются на ваш запрос. Запрос — не подтверждённая поездка.",
    },
    "rideuz": {
        "uz": "Oʻzbekistondagi shaharlararo safarlar ilovasi. Soʻralgan safar tasdiqlangan bron emas.",
        "ru": "Приложение междугородних поездок по Узбекистану. Запрошенная поездка — не подтверждённое бронирование.",
    },
    "uztrans": {
        "uz": "Rasmiy transport maʼlumotlari va xizmatlarni topish. Chipta sotish xizmati emas.",
        "ru": "Официальная информация о транспорте и поиск услуг. Не продаёт билеты.",
    },
    "data-egov": {
        "uz": "Litsenziyali maʼlumotlar toʻplamlari (bekatlar, infratuzilma, hududlar); har birining litsenziyasini tekshirish kerak.",
        "ru": "Лицензируемые наборы данных (станции, инфраструктура, регионы); лицензию каждого нужно проверять.",
    },
}

_ACTION: dict[str, dict[str, str]] = {
    "Search Tickets": {"uz": "Chiptalarni qidirish", "ru": "Найти билеты"},
    "Search Flights": {"uz": "Reyslarni qidirish", "ru": "Найти рейсы"},
    "Check Bus Tickets": {"uz": "Avtobus chiptalarini koʻrish", "ru": "Билеты на автобус"},
    "Get the UzBUS app": {"uz": "UzBUS ilovasini olish", "ru": "Скачать приложение UzBUS"},
    "Open Taxi Service": {"uz": "Taksi xizmatini ochish", "ru": "Открыть сервис такси"},
    "Continue to Provider": {"uz": "Provayder saytiga oʻtish", "ru": "Перейти к провайдеру"},
    "Visit Provider Website": {"uz": "Provayder saytiga oʻtish", "ru": "Сайт провайдера"},
}

_COVERAGE_NOTE = {
    "uz": "Qamrov tasdiqlanmagan: yoʻnalishingizni provayder saytida tekshiring.",
    "ru": "Покрытие не подтверждено: проверьте маршрут на сайте провайдера.",
}


def description(provider_id: str, english: str, lang: str) -> str:
    return _DESCRIPTION.get(provider_id, {}).get(lang, english) if english else english


def action_label(english: str, lang: str) -> str:
    return _ACTION.get(english, {}).get(lang, english)


def coverage_note(english: str, lang: str) -> str:
    return _COVERAGE_NOTE.get(lang, english) if english else english
