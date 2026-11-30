"""Typo-tolerant place-name correction for T-AI.

Hybrid and deterministic, using several signals (never edit distance alone):

1. candidate generation from the location catalogue (names, Latin and Cyrillic aliases, and
   Uzbek-Cyrillic aliases transliterated to Latin);
2. Uzbek and Russian case endings stripped before matching (Toshkntdan -> toshknt + dan);
3. Damerau-Levenshtein (optimal string alignment) distance, with cheaper substitutions for
   neighbouring keyboard keys (QWERTY and Russian ЙЦУКЕН);
4. character trigram similarity;
5. a phonetic key for Uzbek/Russian/English spelling variants (x/kh/h, q/k, o'/u, sh, ch, ...);
6. geographical context: a travel-role ending (-dan "from", -ga "to") or a preposition
   (from/to, из/в/до) next to the word raises confidence; common words are never "places".

Each correction carries a confidence. At or above ``auto`` it is applied (and shown to the
user); between ``suggest`` and ``auto`` T-AI asks "did you mean …?"; below ``suggest`` nothing is
changed. When two different places score almost the same, T-AI asks instead of choosing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache

from app.ai.language import UZ_FROM, UZ_TO, transliterate_uz_cyrillic
from app.data.gazetteer import PLACES as ABROAD
from app.data.gazetteer import spellings as abroad_spellings
from app.services.catalog import LocationCatalog, _fold

# Words that look like place names to a fuzzy matcher but are everyday travel words.
_COMMON = {
    # Uzbek
    "bola", "bolalar", "katta", "kattalar", "oilam", "oila", "bilan", "blan", "ertaga", "bugun",
    "indinga", "kerak", "kere", "boraman", "bormoqchiman", "borishim", "borish", "qanday",
    "qachon", "chipta", "bilet", "poyezd", "poyez", "avtobus", "taksi", "samolyot", "sayohat",
    "marshrut", "mehmonxona", "mehmonhona", "kunga", "uchun", "bormi", "ketadi", "arzon", "rejamni",
    "saqla", "lekin", "budjetni", "tushir", "dollarga", "dollar", "sum", "so'm", "kishi", "kun",
    "kecha", "hafta", "oyda", "yaqin", "qayerda", "boring", "tuzib", "bering", "menga", "biz",
    "bizga", "qilmoqchiman", "qilmoqchimiz", "safar", "safarga", "yo'l", "yo'lga", "uyga",
    # everyday verbs and question words, folded (no apostrophes): "ko'rish" is not Forish
    "korish", "korishim", "korishga", "korsat", "korsating", "kormoqchiman", "mumkin", "nima",
    "nimalar", "nimalarni", "qilish", "borsam", "bormoqchimiz", "yolga", "rejasi", "rejani", "kunlik",
    "byudjet", "byudjeti", "tezroq", "eng",
    # English
    "train", "trains", "flight", "flights", "plane", "family", "tomorrow", "today", "travel",
    "trip", "from", "with", "want", "cheap", "cheapest", "fastest", "morning", "evening", "night",
    "days", "week", "hotel", "budget", "children", "child", "adults", "adult", "please", "there",
    "taxi", "buses", "about", "around", "between", "where", "which",
    # Russian
    "поезд", "поездом", "автобус", "такси", "завтра", "сегодня", "послезавтра", "билет", "билеты",
    "поехать", "нужно", "хочу", "семьей", "семьёй", "дешево", "дёшево", "самолет", "самолёт",
    "добраться", "сколько", "стоит", "найди", "когда",
}  # fmt: skip

# Everyday nouns that take travel endings (bozorga = to the bazaar) but are not place names.
_EVERYDAY_NOUNS = {
    "bozor", "uy", "uyim", "ish", "ishxona", "maktab", "do'kon", "dokon", "vokzal", "aeroport", "bekat",
    "metro", "dacha", "tog'", "tog", "dengiz", "kino", "kinoteatr", "shifoxona", "kasalxona", "universitet",
    "restoran", "mehmonxona", "muzey", "park", "markaz", "shahar", "qishloq", "home", "work", "school",
    "airport", "station", "market", "hotel", "museum", "centre", "center", "city", "вокзал", "аэропорт",
    "рынок", "гостиница", "музей", "центр", "город", "дом", "работа",
}  # fmt: skip

_UZ_SUFFIXES = ("gacha", "dagi", "ning", "dan", "tan", "ga", "ka", "qa", "da", "ni")
_RU_SUFFIXES = ("ом", "ой", "ем", "ы", "и", "а", "у", "е", "я", "ю")
_FROM_WORDS = {"from", "из", "от", "dan"}
_TO_WORDS = {"to", "в", "во", "до", "into", "gacha"}

_KEYBOARD_ROWS = ("qwertyuiop", "asdfghjkl", "zxcvbnm", "йцукенгшщзхъ", "фывапролджэ", "ячсмитьбю")


def _neighbours() -> dict[str, set[str]]:
    near: dict[str, set[str]] = {}
    for r, row in enumerate(_KEYBOARD_ROWS):
        block = _KEYBOARD_ROWS[r - r % 3 : r - r % 3 + 3]  # the same keyboard
        for c, ch in enumerate(row):
            s = near.setdefault(ch, set())
            for dr in (-1, 0, 1):
                rr = r % 3 + dr
                if 0 <= rr < len(block):
                    for dc in (-1, 0, 1):
                        cc = c + dc
                        if (dr, dc) != (0, 0) and 0 <= cc < len(block[rr]):
                            s.add(block[rr][cc])
    return near


_NEAR = _neighbours()


def _sub_cost(a: str, b: str) -> float:
    if a == b:
        return 0.0
    return 0.5 if b in _NEAR.get(a, ()) else 1.0


@lru_cache(maxsize=65536)
def distance(a: str, b: str) -> float:
    """Optimal-string-alignment Damerau-Levenshtein distance with keyboard-aware substitution."""
    la, lb = len(a), len(b)
    d = [[0.0] * (lb + 1) for _ in range(la + 1)]
    for i in range(la + 1):
        d[i][0] = float(i)
    for j in range(lb + 1):
        d[0][j] = float(j)
    for i in range(1, la + 1):
        for j in range(1, lb + 1):
            d[i][j] = min(
                d[i - 1][j] + 1,
                d[i][j - 1] + 1,
                d[i - 1][j - 1] + _sub_cost(a[i - 1], b[j - 1]),
            )
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[la][lb]


def _trigrams(s: str) -> set[str]:
    s = f"  {s} "
    return {s[i : i + 3] for i in range(len(s) - 2)}


_PHON = (
    ("o'", "u"), ("g'", "g"), ("kh", "h"), ("x", "h"), ("q", "k"), ("sh", "s"), ("ch", "c"),
    ("ts", "s"), ("ye", "e"), ("yo", "o"), ("yu", "u"), ("ya", "a"), ("y", "i"), ("w", "v"),
    ("j", "z"), ("dzh", "z"),
)  # fmt: skip


@lru_cache(maxsize=65536)
def phonetic(s: str) -> str:
    """A rough sound key: Toshkent ~ Tashkent, Buxoro ~ Bukhoro, Qo'qon ~ Kokand-like stems."""
    for a, b in _PHON:
        s = s.replace(a, b)
    s = s.replace("'", "")
    s = re.sub(r"[aeiou]", lambda m: "a" if m.group() in "ao" else "i" if m.group() in "ei" else "u", s)
    return re.sub(r"(.)\1+", r"\1", s)


def similarity(token: str, key: str) -> float:
    """0..1: how likely ``token`` is a misspelling of ``key``."""
    if token == key:
        return 1.0
    longest = max(len(token), len(key))
    edit = 1 - distance(token, key) / longest
    pa, pb = phonetic(token), phonetic(key)
    phon = 1 - distance(pa, pb) / max(len(pa), len(pb), 1)
    ta, tb = _trigrams(token), _trigrams(key)
    tri = len(ta & tb) / len(ta | tb)
    # Weights tuned on the T-AI benchmark (docs/TYPO_CORRECTION.md): edit/phonetic dominate,
    # trigrams break ties between similar-length candidates.
    return max(0.0, min(1.0, 0.85 * max(edit, phon - 0.04) + 0.05 * tri + 0.10 * edit))


@dataclass(frozen=True, slots=True)
class PlaceKey:
    key: str  # folded spelling used for matching
    display: str  # the spelling written back into the corrected text
    location_id: str
    is_city: bool


@dataclass(frozen=True, slots=True)
class Correction:
    original: str  # the word as the user typed it
    corrected: str  # the word written back (place spelling + original ending)
    location_id: str
    confidence: float
    action: str  # "auto" (applied) | "suggest" (ask first)
    role: str | None  # "origin" | "destination" | None


@dataclass(slots=True)
class CorrectionResult:
    text: str  # text with automatic corrections applied
    corrections: list[Correction] = field(default_factory=list)
    suggested_text: str | None = None  # text with suggestions applied too, to confirm with the user
    # word -> [(location id, replacement word with the user's ending)]
    ambiguous: list[tuple[str, list[tuple[str, str]]]] = field(default_factory=list)
    # Capitalised words used like a place ("Istambulga", "to Almaty") that match no known place.
    unresolved: list[str] = field(default_factory=list)
    # Places outside Uzbekistan (app/data/gazetteer.py): (place id, role). Recognised, not searchable.
    abroad: list[tuple[str, str | None]] = field(default_factory=list)

    @property
    def needs_confirmation(self) -> bool:
        return any(c.action == "suggest" for c in self.corrections)


class PlaceMatcher:
    def __init__(
        self,
        catalog: LocationCatalog,
        *,
        auto: float = 0.84,
        suggest: float = 0.72,
        protected: frozenset[str] = frozenset(),
    ) -> None:
        """``protected``: folded words never corrected (words of known landmark names, e.g. Kalon)."""
        self.auto, self.suggest = auto, suggest
        self._protected = protected
        keys: dict[tuple[str, str], PlaceKey] = {}
        for loc in catalog.search(None):
            if loc.id.startswith("region-"):
                continue  # regions are matched by their cities/districts; "viloyati" etc. confuse
            is_city = not loc.id.startswith(("district-", "city-"))
            spellings = [loc.name, *loc.aliases]
            for s in list(spellings):
                if re.search(r"[Ѐ-ӿ]", s):
                    spellings.append(transliterate_uz_cyrillic(s))
            for s in spellings:
                base = re.sub(r"\s+(tumani|shahri|viloyati)$", "", s, flags=re.I)
                k = _fold(base)
                if len(k) >= 4 and " " not in k:
                    keys.setdefault((k, loc.id), PlaceKey(k, base, loc.id, is_city))
        # Places abroad: recognised (and corrected) like Uzbek places, reported separately.
        for place in ABROAD:
            for s in abroad_spellings(place):
                for variant in {s, transliterate_uz_cyrillic(s)}:
                    k = _fold(variant)
                    if len(k) >= 4 and " " not in k:
                        keys.setdefault((k, place.id), PlaceKey(k, place.names["en"], place.id, True))
        self._keys = list(keys.values())
        self._exact: dict[str, set[str]] = {}
        self._loc_keys: dict[str, set[str]] = {}
        self._display: dict[str, str] = {}
        for pk in self._keys:
            self._display.setdefault(pk.key, pk.display)
            self._exact.setdefault(pk.key, set()).add(pk.location_id)
            self._loc_keys.setdefault(pk.location_id, set()).add(pk.key)

    # -- helpers ----------------------------------------------------------------------------
    def _stems(self, word: str) -> list[tuple[str, str]]:
        """(stem, ending) splits of a folded word, the whole word first."""
        out = [(word, "")]
        cyr = bool(re.search(r"[Ѐ-ӿ]", word))
        for suf in _RU_SUFFIXES if cyr else _UZ_SUFFIXES:
            if word.endswith(suf) and len(word) - len(suf) >= 4:
                out.append((word[: -len(suf)], suf))
        return out

    def _role(self, ending: str, prev: str | None) -> str | None:
        if ending in UZ_FROM or prev in _FROM_WORDS:
            return "origin"
        if ending in UZ_TO or prev in _TO_WORDS:
            return "destination"
        return None

    def exact_ids(self, word: str) -> set[str]:
        """Location ids whose exact spelling is the word or the word without its ending."""
        out: set[str] = set()
        for stem, ending in self._stems(_fold(word)):
            out |= self._exact.get(stem, set())
            if ending in _RU_SUFFIXES:  # Russian cases of names ending in -а/-я: Бухару, Бухары -> Бухара
                out |= self._exact.get(stem + "а", set()) | self._exact.get(stem + "я", set())
        return out

    def declined_base(self, word: str) -> str | None:
        """For a Russian case form of a known name (Бухару, Самарканда), its base spelling."""
        folded = _fold(word)
        if folded in self._exact:
            return None
        for stem, ending in self._stems(folded):
            if stem in self._exact:
                return self._display[stem] if ending in _RU_SUFFIXES else None
            if ending in _RU_SUFFIXES:
                for v in ("а", "я"):
                    if stem + v in self._exact:
                        return self._display[stem + v]
        return None

    def is_known(self, word: str) -> bool:
        """True when the word (or the word without its ending) is an exact place spelling."""
        return bool(self.exact_ids(word))

    # -- main ---------------------------------------------------------------------------------
    def correct(self, text: str) -> CorrectionResult:
        tokens = list(re.finditer(r"[\w']+", text))
        auto_text, suggest_text = text, text
        shift_a = shift_s = 0
        result = CorrectionResult(text)
        prev: str | None = None
        for m in tokens:
            word = m.group()
            folded = _fold(word)
            here_prev, prev = prev, folded
            if len(folded) < 4 or folded in _COMMON or folded.isdigit():
                continue
            if folded in self._protected or any(st in self._protected for st, _ in self._stems(folded)):
                continue  # part of a landmark T-AI knows (Poi Kalon, Rishtan Ceramics): not a typo
            if self.is_known(word):
                for pid in self.exact_ids(word):
                    if pid.startswith("intl-"):
                        ending = next((e for st, e in self._stems(folded) if st in self._exact), "")
                        result.abroad.append((pid, self._role(ending, here_prev)))
                base = self.declined_base(word)
                if base:  # grammar, not a typo: the parser reads the base form; list no correction
                    start, end = m.span()
                    auto_text = auto_text[: start + shift_a] + base + auto_text[end + shift_a :]
                    shift_a += len(base) - len(word)
                    # The suggestion shown to the user keeps their grammar ("из Ташкента"); when
                    # they confirm it, this step runs again on the confirmed text.
                continue
            best: tuple[float, PlaceKey, str] | None = None
            per_location: dict[str, tuple[float, PlaceKey]] = {}
            for stem, ending in self._stems(folded):
                if stem in _COMMON:
                    continue
                for pk in self._keys:
                    if abs(len(pk.key) - len(stem)) > 3:
                        continue
                    score = similarity(stem, pk.key)
                    if self._role(ending, here_prev):
                        score += 0.04  # a travel-role ending or preposition: geographical context
                    if pk.is_city:
                        score += 0.01  # main cities have transport; prefer them on near-ties
                    else:
                        score -= 0.03  # small districts: need stronger evidence than cities
                    if len(stem) < 6:
                        score -= 0.05  # short words are risky
                    score = min(score, 0.99)
                    if score > per_location.get(pk.location_id, (0.0, pk))[0]:
                        per_location[pk.location_id] = (score, pk)
                    if best is None or score > best[0]:
                        best = (score, pk, ending)
            if best is None or best[0] < self.suggest:
                if word[:1].isupper():
                    for stem, ending in self._stems(folded):
                        if _fold(stem) in _EVERYDAY_NOUNS:
                            break
                        if (
                            ending
                            and self._role(ending, here_prev)
                            or not ending
                            and self._role("", here_prev)
                        ):
                            result.unresolved.append(word[: len(word) - len(ending)] if ending else word)
                            break
                continue
            score, pk, ending = best
            # A district named after its city (Toshkent tumani, Samarqand tumani) is not a real
            # rival for a travel request: the city wins. Other near-ties are asked about.
            rivals = sorted(
                (
                    (s, lid)
                    for lid, (s, rk) in per_location.items()
                    if lid != pk.location_id
                    and not (pk.is_city and not rk.is_city and rk.key in self._loc_keys[pk.location_id])
                ),
                reverse=True,
            )
            if rivals and score - rivals[0][0] < 0.03:  # two places fit almost equally: ask
                other = per_location[rivals[0][1]][1]
                result.ambiguous.append(
                    (
                        word,
                        [
                            (
                                k.location_id,
                                _restore_case(word, k.display + _ending_after(k.display, ending, word)),
                            )
                            for k in (pk, other)
                        ],
                    )
                )
                continue
            replacement = _restore_case(word, pk.display + _ending_after(pk.display, ending, word))
            action = "auto" if score >= self.auto else "suggest"
            if pk.location_id.startswith("intl-") and action == "auto":
                result.abroad.append((pk.location_id, self._role(ending, here_prev)))
            result.corrections.append(
                Correction(
                    word, replacement, pk.location_id, round(score, 3), action, self._role(ending, here_prev)
                )
            )
            start, end = m.span()
            suggest_text = suggest_text[: start + shift_s] + replacement + suggest_text[end + shift_s :]
            shift_s += len(replacement) - len(word)
            if action == "auto":
                auto_text = auto_text[: start + shift_a] + replacement + auto_text[end + shift_a :]
                shift_a += len(replacement) - len(word)
        result.text = auto_text
        if result.needs_confirmation:
            result.suggested_text = suggest_text
        return result


def _ending_after(display: str, ending: str, original: str) -> str:
    """The user's case ending, re-attached as they typed it (keeps -dan/-ga, Russian -а …)."""
    if not ending:
        return ""
    return original[-len(ending) :]


def _restore_case(original: str, replacement: str) -> str:
    """Place names are written with their capital letter; all-caps input stays all-caps."""
    if original.isupper() and len(original) > 1:
        return replacement.upper()
    return replacement[:1].upper() + replacement[1:]
