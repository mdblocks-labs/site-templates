"""load.py — the stores and their monthly sales against target."""
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as csv


def run(folder):
    source = Path(folder).expanduser()
    if not source.is_absolute():
        source = Path(__file__).resolve().parent.parent / source
    text = csv.ConvertOptions(column_types={"month": pa.string(), "opened": pa.string()})
    return {
        "stores": csv.read_csv(source / "stores.csv", convert_options=text),
        "sales": csv.read_csv(source / "sales.csv", convert_options=text),
    }
