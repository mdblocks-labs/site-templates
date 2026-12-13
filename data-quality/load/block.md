---
mdblocks: 1
kind: leaf
execution: io
ports:
  out:
    current: Table
    reference: Table
    rules: Json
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

Reads `current.csv`, the batch to judge, `reference.csv`, a batch you
trust, and `rules.json`, the checks, from `folder`. An empty cell reads as
missing. A relative `folder` is read from the workflow's folder. It is an
`io` step because it reads files no port declares, so it runs every time;
`profile` after it is cached by content.
