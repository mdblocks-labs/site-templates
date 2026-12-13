---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    pipelines: Table
    runs: Table
  out:
    summary: Json
    pipelines: Table
    nights: Table
    runtime: Table
    failures: Table
params:
  as_of:
    dtype: string
    default: "2026-12-12"
  nights:
    dtype: int
    default: 14
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: status.py
---

# status

Judges each pipeline over the `nights` nights up to `as_of`. A night's run
**Succeeded**, ran **Late** (finished after the pipeline's deadline),
**Failed**, or **Did not run**. A pipeline is **Failing** when its latest
night failed or did not run; it **Needs a look** when a run in the last
three nights was late, it needed a retry on three or more nights, or its
latest run took over half again its usual time; otherwise it is
**Healthy**.

`summary` counts pipelines by state and runs by outcome; `pipelines` holds
one row per pipeline, worst first, with the reason for its state; `nights`
one row per pipeline and night; `runtime` the run time, and its share of the time allowed (start to deadline), of the three
pipelines whose run time grew most; `failures` the failed and missing runs,
latest first.
