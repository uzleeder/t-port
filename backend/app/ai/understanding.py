"""T-AI understanding pipeline: original text -> normalised -> transliterated -> corrected -> intent.

The original message is kept unchanged. The parser reads the corrected text, and every
correction is reported with its confidence so the user can see (and undo) what T-AI changed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date

from app.ai import rules
from app.ai.intent import RawIntent
from app.ai.language import LanguageGuess, detect_language, normalize, transliterate_uz_cyrillic
from app.ai.places import Correction, PlaceMatcher
from app.services.catalog import LocationCatalog, _fold


@dataclass(slots=True)
class Understanding:
    original: str
    normalized: str
    corrected: str  # the text the parser read (automatic corrections applied)
    language: LanguageGuess
    corrections: list[Correction] = field(default_factory=list)
    suggested_text: str | None = None  # with medium-confidence corrections too: confirm first
    ambiguous: list[tuple[str, list[tuple[str, str]]]] = field(default_factory=list)
    unresolved: list[str] = field(default_factory=list)
    abroad: list[tuple[str, str | None]] = field(default_factory=list)  # (gazetteer id, role)
    intent: RawIntent | None = None

    @property
    def needs_confirmation(self) -> bool:
        return self.suggested_text is not None or bool(self.ambiguous)


def landmark_words() -> frozenset[str]:
    """Folded words (4+ letters) from the names and aliases of places and regions T-AI knows."""
    from app.ai.knowledge import PlaceKnowledge

    k = PlaceKnowledge.load()
    names: list[str] = []
    for p in k.places:
        names += [*p.aliases, *(t.name for t in p.text.values())]
    for r in k.regions.values():
        names += [r.name, r.name_uz, *r.aliases]
    return frozenset(w for n in names for w in re.findall(r"[\w']+", _fold(n)) if len(w) >= 4)


class Understander:
    def __init__(
        self,
        catalog: LocationCatalog,
        *,
        auto: float = 0.84,
        suggest: float = 0.72,
        protected: frozenset[str] | None = None,
    ) -> None:
        self.catalog = catalog
        if protected is None:
            protected = landmark_words()
        self.matcher = PlaceMatcher(catalog, auto=auto, suggest=suggest, protected=protected)

    def prepare(self, text: str) -> Understanding:
        """Language layer and place correction, without parsing."""
        normalized = normalize(text)
        language = detect_language(normalized)
        base = transliterate_uz_cyrillic(normalized) if language.code == "uz-Cyrl" else normalized
        result = self.matcher.correct(base)
        return Understanding(
            original=text,
            normalized=normalized,
            corrected=result.text,
            language=language,
            corrections=result.corrections,
            suggested_text=result.suggested_text,
            ambiguous=result.ambiguous,
            unresolved=result.unresolved,
            abroad=result.abroad,
        )

    def understand(self, text: str, today: date, *, confirm_suggestions: bool = False) -> Understanding:
        """Prepare and parse. ``confirm_suggestions`` parses as if the user said yes (benchmarks)."""
        u = self.prepare(text)
        source = u.suggested_text if confirm_suggestions and u.suggested_text else u.corrected
        u.intent = rules.parse(source, self.catalog, today)
        return u
