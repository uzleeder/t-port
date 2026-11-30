# Typo correction (place names)

_Milestone AI-01/02 · `backend/app/ai/places.py`_

Users should not need perfect spelling. T-AI corrects **place names** (the part of a travel
request that changes its meaning) and leaves everything else as typed.

## How a word is scored

1. **Skip** words shorter than 4 letters, numbers, and everyday travel words (`_COMMON`: oilam,
   bilan, kerak, poyezd, tomorrow, поезд, …). Exact place spellings are kept as they are.
2. **Split the ending.** Uzbek: -dan/-tan (from), -ga/-gacha/-ka/-qa (to), -da, -ning, -ni.
   Russian: -а, -у, -е, -ы, -ом, … Russian case forms of a known name (Бухару, Самарканда) are
   grammar, not typos: they are rewritten to the base name and not listed as corrections.
3. **Compare** each stem with every catalogue spelling (names, aliases, Cyrillic aliases and their
   Latin transliteration):
   * Damerau-Levenshtein (optimal string alignment) distance, where a neighbouring key on QWERTY or
     ЙЦУКЕН costs 0.5 instead of 1;
   * the same distance on a phonetic key (x/kh/h, q/k, oʻ/u, sh, ch, ye/e, vowel classes);
   * character trigram overlap.
   `similarity = 0.85 * max(edit, phonetic - 0.04) + 0.05 * trigram + 0.10 * edit`
4. **Context:** +0.04 when a travel-role ending or a preposition (from/to, из/в/до) shows the word
   is a place; +0.01 for main cities; −0.03 for districts; −0.05 for stems under 6 letters.
5. **Decide** with configurable thresholds (`TPORT_AI_CORRECTION_AUTO`, default 0.84;
   `TPORT_AI_CORRECTION_SUGGEST`, default 0.72):
   * ≥ auto: corrected, and shown to the user ("Toshkntdan → Toshkentdan");
   * between: **ask** — "Did you mean …?" / "… demoqchimisiz?" / "Вы имели в виду …?" with a
     one-tap Yes that re-sends the corrected request;
   * below: unchanged.
   If two *different* places score within 0.03, T-AI asks which one. A district named exactly like
   its city (Toshkent tumani vs Tashkent) is not treated as a rival: the city wins.

The user's ending is re-attached (Samrqandga → Samarqandga), so the role (origin/destination)
survives the correction.

## Why these numbers

Weights and thresholds were chosen by grid search on the benchmark (EVALUATION.md), maximising
automatic corrections subject to **zero wrong places** and **zero silent false positives**.
Tuning output for reference (weights edit/trigram, auto/suggest → route acc., synthetic resolved,
auto rate, wrong, false-positive rate):

| edit, tri | auto, suggest | routes | resolved | auto | wrong | FP (asked) |
|---|---|---|---|---|---|---|
| 0.60, 0.25 | 0.86, 0.72 | 97.5% | 82.2% | 15.5% | 0 | 0 |
| **0.85, 0.05** | **0.84, 0.72** | **100%** | **100%** | **82.5%** | **0** | **2.7%** |
| 0.90, 0.00 | 0.80, 0.70 | 100% | 95% | 90.8% | 0 | 6.8% |

The 2.7% are two everyday words (kartaga, do'stim) on which T-AI *asks* "did you mean Karmana /
Doʻstlik?" — never applied silently.

## Known gaps

* Two places written together without a space (`toshkentdansamarqandga`) are not split.
* Places outside the catalogue (Istanbul, Almaty …) are left alone: international geography is
  milestone AI-04.
* Only place names are corrected; other misspelled words (mehmonhona, poyez) are understood only
  if the parser already knows them. A trained word-level corrector is part of AI-08.
