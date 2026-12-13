"""Writes ledger.csv and accounts.csv: twelve months of invented bookkeeping
for Tidewater Studio, a made-up design and software studio, December 2025 to
November 2026. Sample data only.

Run from this folder: python3 generate.py
"""
import csv
import random
from datetime import date

random.seed(5)
# account: (type, group, yearly amount, entries a month, monthly growth)
ACCOUNTS = {
    "Client projects": ("income", "Income", 1_450_000, 6, 0.004),
    "Retainers": ("income", "Income", 620_000, 3, 0.002),
    "Software licences": ("income", "Income", 280_000, 4, 0.03),
    "Workshops": ("income", "Income", 95_000, 1, 0.0),
    "Salaries": ("cost", "People", 1_050_000, 1, 0.003),
    "Contractors": ("cost", "People", 260_000, 4, 0.0),
    "Benefits": ("cost", "People", 140_000, 1, 0.003),
    "Rent": ("cost", "Office", 168_000, 1, 0.0),
    "Utilities": ("cost", "Office", 22_000, 1, 0.0),
    "Software": ("cost", "Tools", 74_000, 5, 0.01),
    "Cloud hosting": ("cost", "Tools", 58_000, 1, 0.025),
    "Hardware": ("cost", "Tools", 41_000, 1, 0.0),
    "Marketing": ("cost", "Growth", 96_000, 3, 0.0),
    "Travel": ("cost", "Growth", 52_000, 3, 0.0),
    "Events": ("cost", "Growth", 38_000, 1, 0.0),
    "Accounting and legal": ("cost", "Other", 36_000, 1, 0.0),
    "Insurance": ("cost", "Other", 24_000, 1, 0.0),
}
MONTHS = [date(2025, 12, 1)] + [date(2026, m, 1) for m in range(1, 12)]

rows = []
for i, month in enumerate(MONTHS):
    for account, (kind, group, yearly, entries, growth) in ACCOUNTS.items():
        lumpy = 0.55 if account in ("Client projects", "Events", "Hardware", "Workshops") else 0.12
        total = yearly / 12 * (1 + growth * (i - 5.5)) * random.uniform(1 - lumpy, 1 + lumpy)
        if account == "Events" and month.month not in (3, 6, 10):
            continue
        if account == "Events":
            total = yearly / 3 * random.uniform(0.8, 1.2)
        splits = sorted(random.random() for _ in range(entries - 1))
        shares = [b - a for a, b in zip([0] + splits, splits + [1])]
        for share in shares:
            day = random.randint(1, 28)
            amount = round(total * share, 2)
            rows.append([month.replace(day=day).isoformat(), account,
                         f"{amount if kind == 'income' else -amount:.2f}"])

rows.sort()
with open("ledger.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["date", "account", "amount"])
    out.writerows(rows)
with open("accounts.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["account", "type", "group"])
    for account, (kind, group, *_rest) in ACCOUNTS.items():
        out.writerow([account, kind, group])
print(f"wrote {len(rows)} ledger rows")
