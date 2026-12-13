"""load.py — weekly actuals and the forecast, from a folder of CSV files."""
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as csv


def run(folder):
    source = Path(folder).expanduser()
    if not source.is_absolute():
        source = Path(__file__).resolve().parent.parent / source
    weeks = csv.ConvertOptions(column_types={"week": pa.string()})
    return {
        "actuals": csv.read_csv(source / "actuals.csv", convert_options=weeks),
        "forecast": csv.read_csv(source / "forecast.csv", convert_options=weeks),
    }
