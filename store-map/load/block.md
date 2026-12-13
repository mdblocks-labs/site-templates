---
mdblocks: 1
kind: leaf
execution: io
ports:
  out:
    stores: Table
    sales: Table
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

Reads `stores.csv`, one row per store with its latitude and longitude, and
`sales.csv`, one row per store and month (`YYYY-MM`) with sales and target,
from `folder`. A relative `folder` is read from the workflow's folder. It is
an `io` step because it reads files no port declares, so it runs every time;
`attainment` after it is cached by content.
