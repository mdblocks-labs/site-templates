"""load.py — the daily sales table, from a folder of CSV files."""
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as csv


def run(folder):
    source = Path(folder).expanduser()
    if not source.is_absolute():
        source = Path(__file__).resolve().parent.parent / source
    daily = csv.read_csv(
        source / "daily.csv",
        convert_options=csv.ConvertOptions(column_types={"date": pa.string(), "sessions": pa.float64()}),
    )
    return {"daily": daily}
