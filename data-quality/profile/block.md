---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    current: Table
    reference: Table
    rules: Json
  out:
    summary: Json
    checks: Table
    columns: Table
    distributions: Table
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: profile.py
---

# profile

Runs each rule in `rules` over `current` and compares every column with
`reference`. A rule is `unique`, `not_null`, `missing` (with `warn` and
`fail` shares), `between` (`min` and `max`, numbers or `YYYY-MM-DD` dates) or
`one_of` (`values`); any failing row fails it unless the rule says
`"severity": "warn"`. Drift is the population stability index over the
reference's deciles for a number, or its categories for text with under 20
values: under 0.1 is stable, 0.1 to 0.25 a shift, above 0.25 a drift.

`summary` holds the verdict, **Hold** when a check fails, **Use with care**
when one warns or a column drifts, else **Ready**; `checks` one row per rule;
`columns` one row per column; `distributions` both batches' shares per bucket
for each column with a drift figure.
