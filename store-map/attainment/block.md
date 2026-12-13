---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    stores: Table
    sales: Table
  out:
    summary: Json
    stores: Table
    regions: Table
    monthly: Table
params:
  through:
    dtype: string
    default: "2026-11"
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: attainment.py
---

# attainment

Adds up each store's sales and target for the year to `through` (a
`YYYY-MM` month) and calls it **Behind** under 95% of target, **Near** from
95% to 100%, and **Ahead** at or above it. `recent` is the same share over
the last three months, so a store that is catching up or slipping shows.

`summary` holds the totals and counts; `stores` one row per store with its
place; `regions` one row per region, weakest first; `monthly` the whole
chain's sales and target per month.
