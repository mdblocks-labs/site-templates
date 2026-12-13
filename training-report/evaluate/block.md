---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    history: Table
    predictions: Table
  out:
    curves: Table
    metrics: Json
    per_class: Table
    confusion: Table
    mistakes: Table
params:
  target_f1:
    dtype: float
    default: 0.85
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: evaluate.py
---

# evaluate

Scores the held-out predictions and reads the training history. `metrics`
holds accuracy, macro and weighted F1, whether macro F1 reaches `target_f1`,
the weakest class by recall, the epoch with the lowest validation loss and
the share of the most common class, which a model that always guesses it
would score. `curves` is the history in long form; `per_class` precision,
recall, F1 and support per class; `confusion` every actual and predicted
pair with its count and its share of the actual class; `mistakes` the twenty
wrong predictions the model was surest of.
