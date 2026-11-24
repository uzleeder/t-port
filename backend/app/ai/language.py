"""T-AI language layer: normalisation, Uzbek Cyrillic -> Latin transliteration, language detection.

Everything here is deterministic and runs on T-Port's own servers. The user's original text is
never changed; callers keep ``original``, ``normalized`` and (after place correction) ``corrected``
separately.

Language detection is a transparent heuristic (scripts + marker words). It is the baseline the
trained language-identification model (milestone AI-08) must beat on the benchmark.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

# Every apostrophe-like character people type for Uzbek oʻ/gʻ and the tutuq belgisi.
APOSTROPHES = "'’‘`ʻʼ´ʹ′"
_APOS_RE = re.compile(f"[{re.escape(APOSTROPHES)}]")
_SPACES = re.compile(r"\s+")

# Uzbek Cyrillic -> Uzbek Latin (official 1995 alphabet, with oʻ/gʻ written o'/g').
_UZ_CYR = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ж": "j", "з": "z", "и": "i", "й": "y",
    "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
    "у": "u", "ф": "f", "х": "x", "ч": "ch", "ш": "sh", "ъ": "'", "ь": "", "э": "e", "ю": "yu",
    "я": "ya", "ё": "yo", "ў": "o'", "қ": "q", "ғ": "g'", "ҳ": "h", "ц": "ts", "щ": "sh", "ы": "i",
}  # fmt: skip
_UZ_ONLY = set("ўқғҳ")
_CYRILLIC = re.compile(r"[Ѐ-ӿ]")
_LATIN = re.compile(r"[A-Za-z]")
_WORD = re.compile(r"[\w']+", re.UNICODE)

# Marker words (lower-case, apostrophes as '). Kept small and specific; extend with the benchmark.
_UZ_LATN = {
    "men", "bormoqchiman", "boraman", "borishim", "borish", "kerak", "kere", "ertaga", "bugun",
    "indinga", "qanday", "qachon", "oilam", "bilan", "blan", "uchun", "poyezd", "poyez", "chipta",
    "bilet", "sayohat", "mehmonxona", "mehmonhona", "marshrut", "tuz", "bormi", "ketadi", "kunga",
    "arzon", "tez", "bola", "bolalar", "katta", "kattalar", "samolyot", "avtobus", "taksi", "yo'q",
    "qilmoqchiman", "kim", "nima", "qayerda", "yaqin", "eng", "rejamni", "saqla", "lekin",
    "budjetni", "tushir", "dollarga",
}  # fmt: skip
_UZ_CYRL = {
    "мен", "бораман", "бормоқчиман", "керак", "эртага", "бугун", "қандай", "қачон", "оилам",
    "билан", "учун", "поезд", "чипта", "саёҳат", "меҳмонхона", "маршрут",
}  # fmt: skip
_RU = {
    "из", "в", "во", "на", "мне", "нужно", "надо", "поехать", "хочу", "как", "добраться",
    "завтра", "сегодня", "послезавтра", "билет", "билеты", "поезд", "поездом", "самолет",
    "самолёт", "автобус", "такси", "с", "семьей", "семьёй", "дешево", "дёшево", "когда", "есть",
    "до", "найди", "сколько", "стоит",
}  # fmt: skip
_EN = {
    "i", "want", "to", "from", "the", "a", "travel", "trip", "go", "tomorrow", "today", "train",
    "flight", "bus", "taxi", "with", "my", "family", "how", "get", "cheapest", "fastest", "need",
    "find", "plan", "and", "for", "days", "please", "is", "there", "what", "when", "hotel",
}  # fmt: skip
# Uzbek case endings that mark a travel role (Latin); used for detection and place matching.
UZ_FROM = ("dan", "tan")
UZ_TO = ("gacha", "ga", "ka", "qa")
_UZ_SUFFIX = re.compile(r"\w{3,}(?:dan|ga|gacha|ka|qa)$")


@dataclass(frozen=True, slots=True)
class LanguageGuess:
    code: str  # uz-Latn | uz-Cyrl | ru | en | unknown
    confidence: float  # share of recognised marker evidence for ``code`` (0..1)
    mixed: bool  # evidence for more than one language
    others: tuple[str, ...] = ()  # the other languages detected, if mixed

    @property
    def reply_language(self) -> str:
        """The language T-AI answers in: en | uz | ru (Uzbek in both scripts answers in Latin)."""
        return {"uz-Latn": "uz", "uz-Cyrl": "uz", "ru": "ru"}.get(self.code, "en")


def normalize(text: str) -> str:
    """NFC, one apostrophe character ('), single spaces, no control characters. Case is kept."""
    text = unicodedata.normalize("NFC", text)
    text = "".join(ch for ch in text if ch == "\n" or not unicodedata.category(ch).startswith("C"))
    text = _APOS_RE.sub("'", text)
    return _SPACES.sub(" ", text).strip()


def transliterate_uz_cyrillic(text: str) -> str:
    """Uzbek Cyrillic to Uzbek Latin, keeping case and non-Cyrillic characters."""
    out = []
    for i, ch in enumerate(text):
        low = ch.lower()
        if low == "е":  # "ye" at the start of a word or after a vowel, else "e"
            prev = text[i - 1].lower() if i else " "
            lat = "ye" if (not prev.isalpha() or prev in "аеёиоуўэюяъ") else "e"
        elif low in _UZ_CYR:
            lat = _UZ_CYR[low]
        else:
            out.append(ch)
            continue
        if ch != low and lat:  # keep capitals: Тошкент -> Toshkent, Ш -> Sh
            lat = lat[0].upper() + lat[1:]
        out.append(lat)
    return "".join(out)


def words(text: str) -> list[str]:
    return [w.lower() for w in _WORD.findall(text)]


def detect_language(text: str) -> LanguageGuess:
    norm = normalize(text)
    toks = words(norm)
    if not toks:
        return LanguageGuess("unknown", 0.0, False)
    cyr = len(_CYRILLIC.findall(norm))
    lat = len(_LATIN.findall(norm))
    score = {"uz-Latn": 0.0, "uz-Cyrl": 0.0, "ru": 0.0, "en": 0.0}
    for t in toks:
        if _CYRILLIC.search(t):
            if set(t) & _UZ_ONLY or t in _UZ_CYRL:
                score["uz-Cyrl"] += 1.5
            elif t in _RU:
                score["ru"] += 1
            elif re.search(r"(дан|га|гача)$", t):
                score["uz-Cyrl"] += 0.5
        else:
            if t in _UZ_LATN or "'" in t and re.search(r"[og]'", t):
                score["uz-Latn"] += 1
            elif t in _EN:
                score["en"] += 1
            elif _UZ_SUFFIX.match(t):
                score["uz-Latn"] += 0.5
    total = sum(score.values())
    if total == 0:  # no markers: fall back on the script
        if cyr > lat:
            return LanguageGuess("ru", 0.3, False)
        return LanguageGuess("en" if lat else "unknown", 0.2 if lat else 0.0, False)
    best = max(score, key=lambda k: score[k])
    others = tuple(k for k, v in score.items() if v > 0 and k != best)
    return LanguageGuess(best, round(score[best] / total, 2), bool(others), others)
