"""Interface for an optional, UzLeeder-hosted interpreter model.

T-AI uses no external AI inference APIs. By default the deterministic parser (``rules.py``)
interprets messages after the language layer (``language.py`` / ``places.py``) has normalised and
corrected them. A model that UzLeeder trains and serves itself can be plugged in here later: it
receives only the user's text, today's date and the allowed locations, must return a
``RawIntent``, and its output is re-validated by ``validate_intent``. Any failure raises
``InterpreterError`` and T-AI falls back to the deterministic parser.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Protocol

from app.ai.intent import RawIntent
from app.domain.models import Location


class InterpreterError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True, slots=True)
class LLMResult:
    intent: RawIntent
    model: str
    input_tokens: int | None
    output_tokens: int | None


class Interpreter(Protocol):
    """A locally served model that maps text to ``RawIntent`` (never to prices or schedules)."""

    engine: str

    async def interpret(self, text: str, today: date, locations: list[Location]) -> LLMResult: ...
