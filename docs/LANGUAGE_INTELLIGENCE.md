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

Since AI-03 everything T-AI writes uses the reply language: questions, quick replies, validation
problems, trip notes and search explanations (`app/ai/messages.py`). Place names are shown in the
reply language when the catalogue has that spelling (Toshkent, Ташкент); a route is written
"Toshkent → Samarqand" so no grammatical case endings have to be generated.

## Uzbek alphabet (2026-11-25)

**Writing.** Uzbek is written in the alphabet of the 2026 law (OʻRQ-1184, signed 21 October 2026,
in force from April 2027): **Ö, Ğ, Ş, Ç** replace Oʻ, Gʻ, Sh, Ch; the tutuq stays (ʼ, U+02BC).
Texts are kept in the current official Latin (oʻ/gʻ with U+02BB, never ‘ or ') and converted
when shown, by `app/ai/language.py::uz_out` (T-AI replies) and `frontend/src/lib/uz-alphabet.ts`
(the website). Both use the same rules and are tested on the same cases. Words with a c (not
ch) or a w are foreign names and keep their spelling ("Demo Coach Lines", "AvtoTicket").
`TPORT_UZ_ALPHABET=1995` / `NEXT_PUBLIC_UZ_ALPHABET=1995` switch back to the current letters.

**Reading.** Input in any spelling is understood: Ö/Ş/Ç (2027), oʻ/sh/ch, o' or o` (normalised by
`normalize` and the catalogue's `_fold`), so "Şahrisabzga" and "Shahrisabzga" find the same city.

**Reply language.** The message's language decides (Uzbek, English or Russian). The page sends its
language as `ui_language`; it is used only when the message shows none (just "Samarqand").

**Coverage.** The T-AI page (chat, results, trip form), T-AI's replies, plans (the 120 guide
places translated in `app/data/region_guide_uz.json`, marked as not yet reviewed by a native
editor), cost breakdowns, provider cards (`app/providers/directory_i18n.py`) and the site's
existing Uzbek interface text. Not translated yet: the Explore pages' long place texts outside
T-AI, the search page, account pages and the provider directory page.

## Privacy

Nothing here leaves the server. The AI request log stores metadata only (engine, outcome,
latency, length), never the text.
