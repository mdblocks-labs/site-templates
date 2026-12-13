---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    accounts: Table
  out:
    accounts: Table
    watchlist: Table
    drivers: Table
    summary: Json
params:
  as_of:
    dtype: string
    default: "2026-12-01"
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: score.py
---

# score

Scores each account from 0 to 100 on five signals, weighted: usage against
the 30 days before (30%), share of seats active (20%), open support tickets
(15%), the last survey score (20%) and days since anyone logged in (15%). A
score of 70 or more is **Healthy**, 50 to 69 **Watch**, under 50 **At risk**.
Each account's `reason` is the signal that cost it the most points.

`accounts` holds every account with its score, band, reason and two layout
columns for the site's beeswarm (`swarm_y`, `size`); `watchlist` the Watch
and At risk accounts, soonest renewal first; `drivers` how many of those
each signal pulls down, and their MRR; `summary` the headline numbers.
`as_of` is the date renewals are counted from.
