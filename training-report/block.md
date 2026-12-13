---
mdblocks: 1
kind: composite
ports: {}
card:
  usage:
    - workflow
  title: Training report
  field: Machine learning / Text / Text classification
---

# training-report

**Is the model good enough to ship?** Reads a classifier's training history
and its predictions on held-out examples, and answers with one verdict: macro
F1 against a bar you set. Then the training curves with the best epoch,
precision and recall per class, the confusion matrix and the mistakes the
model was surest of. The [samples](samples/) are an invented run of Ticket
router, a made-up model that sorts support tickets into five queues.

```mdb-wire
import evaluate
import load

load.history -> evaluate.history
load.predictions -> evaluate.predictions
```

## Template guide

The site in [`site/`](site/) reads five outputs of `evaluate`. To use it on
another workflow, make that workflow produce outputs with these columns and
point `reads:` in `site/site.md`, the page and each `.vl.json` at them.

| Output | Type | Columns |
|---|---|---|
| `evaluate.metrics` | Json | an object: `test_rows`, `accuracy`, `macro_f1`, `weighted_f1`, `target_f1`, `passes` (bool), `baseline` (the most common class's share), `weakest_class`, `weakest_recall`, `best_epoch`, `best_val_loss`, `epochs` |
| `evaluate.curves` | Table | `epoch` (int), `split` (`Training` or `Validation`), `metric` (`loss` or `accuracy`), `value` |
| `evaluate.per_class` | Table | `class` (string), `precision`, `recall`, `f1` (fractions), `support` (count) |
| `evaluate.confusion` | Table | one row per actual and predicted pair, zeros included: `actual`, `predicted`, `count`, `share` (of the actual class) |
| `evaluate.mistakes` | Table | `id`, `text`, `actual`, `predicted`, `confidence` (0 to 1) |

A training block usually has the history and the predictions already: write
them as two tables with these columns and wire them into a copy of
[`evaluate/`](evaluate/). With no text per example, leave `text` empty; the
page shows the id. A model with no epochs, such as a gradient-boosted tree,
can send one row per boosting round instead.

Next steps a chat can offer:

- **Use my own run:** write `history.csv` and `predictions.csv` from your
  training script and set `folder` in a preset.
- **Change the bar:** set `target_f1`, or judge on the weakest class's recall
  instead of macro F1.
- **Compare two runs** side by side by reading each run's `metrics`.
