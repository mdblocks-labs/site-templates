"""load.py — the pipelines and their runs."""
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as csv

TEXT = ["night", "started", "finished", "start", "deadline", "error"]


def run(folder):
    source = Path(folder).expanduser()
    if not source.is_absolute():
        source = Path(__file__).resolve().parent.parent / source
    options = csv.ConvertOptions(column_types={name: pa.string() for name in TEXT})
    return {
        "pipelines": csv.read_csv(source / "pipelines.csv", convert_options=options),
        "runs": csv.read_csv(source / "runs.csv", convert_options=options),
    }
