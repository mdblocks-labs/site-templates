"""evaluate.py — how good the classifier is, and where it goes wrong."""
from collections import Counter

import pyarrow as pa


def run(history, predictions, target_f1):
    rows = predictions.to_pylist()
    classes = sorted({r["actual"] for r in rows} | {r["predicted"] for r in rows})
    pairs = Counter((r["actual"], r["predicted"]) for r in rows)
    support = Counter(r["actual"] for r in rows)
    called = Counter(r["predicted"] for r in rows)

    per_class = []
    for c in classes:
        hit = pairs[(c, c)]
        precision = hit / called[c] if called[c] else 0.0
        recall = hit / support[c] if support[c] else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class.append({"class": c, "precision": precision, "recall": recall, "f1": f1, "support": support[c]})
    per_class.sort(key=lambda r: -r["support"])

    confusion = [{"actual": a, "predicted": p, "count": pairs[(a, p)],
                  "share": pairs[(a, p)] / support[a] if support[a] else 0.0}
                 for a in classes for p in classes]

    wrong = [r for r in rows if r["actual"] != r["predicted"]]
    wrong.sort(key=lambda r: -r["confidence"])
    mistakes = [{k: r[k] for k in ("id", "text", "actual", "predicted", "confidence")} for r in wrong[:20]]

    epochs = history.to_pylist()
    best = min(epochs, key=lambda e: e["val_loss"])
    curves = []
    for e in epochs:
        for split, prefix in (("Training", "train"), ("Validation", "val")):
            curves.append({"epoch": e["epoch"], "split": split, "metric": "loss", "value": e[f"{prefix}_loss"]})
            curves.append({"epoch": e["epoch"], "split": split, "metric": "accuracy", "value": e[f"{prefix}_accuracy"]})

    total = len(rows)
    macro = sum(c["f1"] for c in per_class) / len(per_class)
    weakest = min(per_class, key=lambda c: c["recall"])
    metrics = {
        "test_rows": total,
        "accuracy": sum(pairs[(c, c)] for c in classes) / total,
        "macro_f1": macro,
        "weighted_f1": sum(c["f1"] * c["support"] for c in per_class) / total,
        "target_f1": target_f1,
        "passes": macro >= target_f1,
        "baseline": max(support.values()) / total,
        "weakest_class": weakest["class"],
        "weakest_recall": weakest["recall"],
        "best_epoch": best["epoch"],
        "best_val_loss": best["val_loss"],
        "epochs": len(epochs),
    }
    return {
        "curves": pa.Table.from_pylist(curves),
        "metrics": metrics,
        "per_class": pa.Table.from_pylist(per_class),
        "confusion": pa.Table.from_pylist(confusion),
        "mistakes": pa.Table.from_pylist(mistakes),
    }
