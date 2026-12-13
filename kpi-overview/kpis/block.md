---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    daily: Table
  out:
    summary: Table
    daily_values: Table
    channels: Table
    monthly: Table
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: kpis.py
---

# kpis

Compares the latest month in `daily` with the month before it. `summary` holds
one row per KPI with both months' values and the change; `daily_values` each
KPI's value per day of both months; `channels` revenue per channel in both
months; `monthly` revenue per channel for the last twelve months.
