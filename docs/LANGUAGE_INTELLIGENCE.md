# Language intelligence

_Milestone AI-01/02 · `backend/app/ai/language.py`_

## Representations (all kept)

| Field | Meaning |
|---|---|
| `original` | exactly what the user typed (never modified, never logged) |
| `normalized` | NFC, one apostrophe character for oʻ/gʻ/ʼ/'/‘/’/` …, single spaces |
| `corrected` | normalised, Uzbek Cyrillic transliterated to Latin, confident place corrections applied — what the parser reads |
| `suggested_text` | `corrected` plus medium-confidence corrections — only used if the user confirms |

## Supported input

* Uzbek Latin (with or without oʻ/gʻ apostrophes), Uzbek Cyrillic, Russian, English, and mixtures
  (e.g. "Мне нужно поехать из Ташкента в Самарканд tomorrow").
* Uzbek Cyrillic is transliterated with the official alphabet (ў→oʻ, қ→q, ғ→gʻ, ҳ→h, е→ye at the
  start of a word or after a vowel). Russian stays Cyrillic: the catalogue has Russian names and
  the parser has Russian keywords.

## Language detection

Deterministic: script counts plus marker words per language (Uzbek-only letters ўқғҳ, Uzbek
case endings, common words). Returns `uz-Latn | uz-Cyrl | ru | en | unknown`, a confidence (share
of evidence), whether the message is mixed, and the reply language (`uz` for both Uzbek scripts,
`ru`, `en`). Benchmark accuracy: 100% on 40 hand-written cases (small set; see EVALUATION.md).

T-AI's confirmation questions use the reply language. Search explanations are still English-only;
localising them is milestone AI-03.

## Privacy

Nothing here leaves the server. The AI request log stores metadata only (engine, outcome,
latency, length), never the text.
