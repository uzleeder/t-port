"""T-AI language layer: normalisation, Uzbek Cyrillic -> Latin transliteration, language detection.

Everything here is deterministic and runs on T-Port's own servers. The user's original text is
never changed; callers keep ``original``, ``normalized`` and (after place correction) ``corrected``
separately.

Language detection is a transparent heuristic (scripts + marker words). It is the baseline the
trained language-identification model (milestone AI-08) must beat on the benchmark.
"""

from __future__ import annotations

import os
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
    # questions about places, plans and money
    "haqida", "aytib", "bering", "ber", "nimalar", "nimalarni", "mumkin", "qayerga",
    "qayerdan", "kunlik", "rejasi", "reja", "byudjet", "kishi", "necha", "qancha", "yangi", "va",
    "juma", "shanba", "yakshanba", "dushanba", "seshanba", "chorshanba", "payshanba",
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
    text = from_new_uz_letters(unicodedata.normalize("NFC", text))  # Ö/Ş (2027) == Oʻ/Sh
    text = "".join(ch for ch in text if ch == "\n" or not unicodedata.category(ch).startswith("C"))
    text = _APOS_RE.sub("'", text)
    return _SPACES.sub(" ", text).strip()


# Official Uzbek Latin letters for output: oʻ and gʻ take the turned comma U+02BB (ʻ), and the
# tutuq belgisi (maʼlum, sanʼat) takes the modifier apostrophe U+02BC (ʼ). Input may use any of
# APOSTROPHES; everything T-AI writes in Uzbek goes through ``official_uz``.
OKINA = "ʻ"
TUTUQ = "ʼ"
_UZ_OG = re.compile(rf"([oOgG])[{re.escape(APOSTROPHES)}](?=[^\W\d_])")
_UZ_TUTUQ = re.compile(rf"(?<=[^\W\d_])[{re.escape(APOSTROPHES.replace(OKINA, ''))}](?=[^\W\d_])")


def official_uz(text: str) -> str:
    """Uzbek Latin text with the official oʻ, gʻ and tutuq characters ("yo‘l" -> "yoʻl",
    "ma’lum" -> "maʼlum"). Only for Uzbek text: English "it's" would become "itʼs"."""
    return _UZ_TUTUQ.sub(TUTUQ, _UZ_OG.sub(rf"\g<1>{OKINA}", text))


# The 2026 alphabet law (O'RQ-1184, signed 21 October 2026, in force from April 2027) replaces
# Oʻ, Gʻ, Sh and Ch with Ö, Ğ, Ş and Ç; the tutuq (ʼ) stays. T-AI's Uzbek text is kept in the
# current official Latin and converted on the way out; TPORT_UZ_ALPHABET=1995 keeps the old letters.
UZ_ALPHABET = os.environ.get("TPORT_UZ_ALPHABET", "2027")
_NEW_LETTERS = {
    "Oʻ": "Ö",
    "oʻ": "ö",
    "Gʻ": "Ğ",
    "gʻ": "ğ",
    "SH": "Ş",
    "Sh": "Ş",
    "sh": "ş",
    "CH": "Ç",
    "Ch": "Ç",
    "ch": "ç",
}
_NEW_RE = re.compile("|".join(map(re.escape, _NEW_LETTERS)))
_WORD = re.compile(r"[^\W\d_][\wʻʼ'-]*")
# Letters Uzbek Latin does not use on their own: a word with c (not ch) or w is a foreign name
# ("Demo Coach Lines", "AvtoTicket") and keeps its spelling.
_FOREIGN = re.compile(r"[wW]|[cC](?![hH])")


def new_uz_letters(text: str) -> str:
    """Official 1995 Latin -> the 2027 alphabet: "Oʻzbekiston" -> "Özbekiston", "choy" -> "çoy"."""

    def word(m: re.Match[str]) -> str:
        w = m.group()
        return w if _FOREIGN.search(w) else _NEW_RE.sub(lambda x: _NEW_LETTERS[x.group()], w)

    return _WORD.sub(word, official_uz(text))


def uz_out(text: str) -> str:
    """Uzbek text as T-AI writes it: the official letters of the configured alphabet."""
    return new_uz_letters(text) if UZ_ALPHABET == "2027" else official_uz(text)


# Input in the 2027 letters is read as the current spelling, so places and words match either way.
_FROM_NEW = str.maketrans(
    {"Ö": "Oʻ", "ö": "oʻ", "Ğ": "Gʻ", "ğ": "gʻ", "Ş": "Sh", "ş": "sh", "Ç": "Ch", "ç": "ch"}
)


def from_new_uz_letters(text: str) -> str:
    return text.translate(_FROM_NEW)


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
