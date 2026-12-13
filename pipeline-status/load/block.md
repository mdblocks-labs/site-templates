---
mdblocks: 1
kind: leaf
execution: io
ports:
  out:
    pipelines: Table
    runs: Table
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

Reads `pipelines.csv`, one row per pipeline with its start time and the
time it must finish by, and `runs.csv`, one row per run, from `folder`.
Dates and times stay text (`YYYY-MM-DD`, `HH:MM`). A relative `folder` is
read from the workflow's folder. It is an `io` step because it reads files
no port declares, so it runs every time; `status` after it is cached by
content.
