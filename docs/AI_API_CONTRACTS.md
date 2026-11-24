# T-AI API contract

_`POST /api/v1/ai/interpret` · milestone AI-01/02 additions are backward-compatible._

Request: `{"text": "Toshkntdan samrqandga ertaga"}` (1–500 characters after trimming; rate limited).

New in the response:

```json
"understanding": {
  "original": "Toshkntdan samrqandga ertaga",
  "normalized": "Toshkntdan samrqandga ertaga",
  "corrected": "Toshkentdan Samarqandga ertaga",
  "language": "uz-Latn",
  "language_confidence": 1.0,
  "mixed_languages": [],
  "reply_language": "uz",
  "corrections": [
    {"original": "Toshkntdan", "corrected": "Toshkentdan", "location_id": "tashkent",
     "confidence": 0.909, "action": "auto", "role": "origin"},
    {"original": "samrqandga", "corrected": "Samarqandga", "location_id": "samarkand",
     "confidence": 0.924, "action": "auto", "role": "destination"}
  ],
  "suggested_text": null,
  "ambiguous": []
}
"intent": { …, "date_assumed": false }
```

* `confidence` is the matcher's score (0..1), not a calibrated probability.
* When `suggested_text` is set or `ambiguous` is non-empty, `needs_clarification` is `true`,
  `clarification` holds the question in the user's language, and no search is run. To confirm,
  send `suggested_text` (or the corrected text with a candidate's `replacement`) as the next
  request. `ambiguous[].candidates[]` = `{id, name, replacement}`.
* `intent.date_assumed` is `true` when no date was given; the explanation then starts with
  "You didn't give a date, so these are for today…".
* `engine` is always `rules` today. The external `anthropic` engine was removed.
