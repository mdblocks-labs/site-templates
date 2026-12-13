"""load.py — the batch to judge, a batch to compare it with, and the rules."""
import json
from pathlib import Path

import pyarrow.csv as csv


def run(folder):
    source = Path(folder).expanduser()
    if not source.is_absolute():
        source = Path(__file__).resolve().parent.parent / source
    options = csv.ConvertOptions(strings_can_be_null=True)
    return {
        "current": csv.read_csv(source / "current.csv", convert_options=options),
        "reference": csv.read_csv(source / "reference.csv", convert_options=options),
        "rules": json.loads((source / "rules.json").read_text(encoding="utf-8")),
    }
