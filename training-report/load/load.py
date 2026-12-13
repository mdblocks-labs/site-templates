"""load.py — a training run's history and its held-out predictions."""
from pathlib import Path

import pyarrow.csv as csv


def run(folder):
    source = Path(folder).expanduser()
    if not source.is_absolute():
        source = Path(__file__).resolve().parent.parent / source
    return {
        "history": csv.read_csv(source / "history.csv"),
        "predictions": csv.read_csv(source / "predictions.csv"),
    }
