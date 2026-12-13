---
mdblocks: 1
kind: leaf
execution: io
ports:
  out:
    daily: Table
params:
  folder:
    dtype: string
    default: "samples"
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: load.py
---

# load

Reads `daily.csv` from `folder` into `daily`: one row per day and channel,
with `date` (`YYYY-MM-DD`), `channel`, `orders`, `revenue`, `new_customers`,
`refunds` and `sessions` (empty where a channel has no sessions). A relative
`folder` is read from the workflow's folder. It is an `io` step because it
reads a file no port declares, so it runs every time; `kpis` after it is
cached by content.
