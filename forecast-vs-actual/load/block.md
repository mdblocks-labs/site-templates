---
mdblocks: 1
kind: leaf
execution: io
ports:
  out:
    actuals: Table
    forecast: Table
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

Reads `actuals.csv` (`week`, the Monday it starts, `product`, `units`) and
`forecast.csv` (`week`, `product`, `forecast`, `lower_80`, `upper_80`) from
`folder`. A relative `folder` is read from the workflow's folder. It is an
`io` step because it reads files no port declares, so it runs every time;
`compare` after it is cached by content.
