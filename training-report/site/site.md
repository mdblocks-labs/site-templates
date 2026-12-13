---
mdblocks: 1
title: Model report
reads:
  - evaluate.metrics
  - evaluate.curves
  - evaluate.per_class
  - evaluate.confusion
  - evaluate.mistakes
---

# Model report

The question this page answers: **is the model good enough to ship?** A
verdict leads: macro F1 against the bar. Then accuracy against always
guessing the commonest class, the weakest class and the best epoch; the
training curves; precision and recall per class; the confusion matrix; and
the mistakes the model was surest of.
