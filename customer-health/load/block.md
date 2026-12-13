---
mdblocks: 1
kind: leaf
execution: io
ports:
  out:
    accounts: Table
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

Reads `accounts.csv` from `folder` into `accounts`: one row per customer
account. A relative `folder` is read from the workflow's folder. It is an
`io` step because it reads a file no port declares, so it runs every time;
`score` after it is cached by content.
