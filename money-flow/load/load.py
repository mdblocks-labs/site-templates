"""load.py — the ledger and its chart of accounts, from a folder of CSV files."""
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as csv


def run(folder):
    source = Path(folder).expanduser()
    if not source.is_absolute():
        source = Path(__file__).resolve().parent.parent / source
    ledger = csv.read_csv(
        source / "ledger.csv",
        convert_options=csv.ConvertOptions(column_types={"date": pa.string(), "amount": pa.float64()}),
    )
    return {"ledger": ledger, "accounts": csv.read_csv(source / "accounts.csv")}
