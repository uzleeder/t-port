"""T-AI language benchmark (milestone AI-01/02).

* ``language_cases.jsonl``: hand-written requests. ``source: owner-spec`` are the examples from
  the T-AI specification; ``source: author`` were written for this benchmark. They are test
  requests, not user data and not travel facts.
* ``synthetic.py``: seeded, reproducible misspellings of place names (labelled synthetic) and a
  list of everyday words that must never be "corrected" into a place.
* ``evaluate.py``: runs both through T-AI's language layer and parser and reports metrics.
  Run with ``python -m app.cli eval-t-ai``.
"""
