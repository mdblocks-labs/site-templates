---
mdblocks: 1
kind: leaf
execution: io
ports:
  out:
    history: Table
    predictions: Table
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

Reads `history.csv` (one row per epoch: `epoch`, `train_loss`, `val_loss`,
`train_accuracy`, `val_accuracy`) and `predictions.csv` (one row per held-out
example: `id`, `text`, `actual`, `predicted`, `confidence`) from `folder`. A
relative `folder` is read from the workflow's folder. It is an `io` step
because it reads files no port declares, so it runs every time; `evaluate`
after it is cached by content.
