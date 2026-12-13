"""load.py — the accounts table, from a folder of CSV files."""
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as csv


def run(folder):
    source = Path(folder).expanduser()
    if not source.is_absolute():
        source = Path(__file__).resolve().parent.parent / source
    accounts = csv.read_csv(
        source / "accounts.csv",
        convert_options=csv.ConvertOptions(column_types={"renewal_date": pa.string()}),
    )
    return {"accounts": accounts}
