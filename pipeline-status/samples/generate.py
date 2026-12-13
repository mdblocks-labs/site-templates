"""Writes pipelines.csv and runs.csv: the nightly data pipelines of Mapleway
Grocers, a made-up grocery chain, over the 14 nights to 12 December 2026.
Some runs fail, run late or need a retry. Sample data only.

Run from this folder: python3 generate.py
"""
import csv
import random
from datetime import date, timedelta

random.seed(12)
FIRST, NIGHTS = date(2026, 11, 29), 14

# name, team, start, deadline, typical minutes
PIPELINES = [
    ("orders_ingest", "Data platform", "00:30", "02:00", 22),
    ("inventory_snapshot", "Data platform", "00:45", "02:30", 35),
    ("supplier_feed", "Supply chain", "01:00", "03:00", 18),
    ("store_sales_daily", "Analytics", "01:30", "04:00", 41),
    ("price_changes", "Supply chain", "01:30", "03:30", 12),
    ("loyalty_events", "Data platform", "02:00", "04:00", 28),
    ("web_analytics", "Analytics", "02:00", "05:00", 47),
    ("customer_360", "Analytics", "03:00", "05:30", 54),
    ("demand_forecast", "Supply chain", "03:00", "04:30", 44),
    ("finance_ledger_export", "Finance", "04:00", "06:00", 16),
    ("promo_performance", "Analytics", "04:30", "07:00", 25),
    ("replenishment_orders", "Supply chain", "05:00", "06:30", 19),
]


def minutes(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def clock(total):
    return f"{total // 60 % 24:02d}:{total % 60:02d}"


runs = []
for name, team, start, deadline, typical in PIPELINES:
    for n in range(NIGHTS):
        night = FIRST + timedelta(days=n)
        took = max(3, round(random.gauss(typical, typical * 0.08)))
        attempts, status, error = 1, "succeeded", ""
        if name == "demand_forecast":  # a model that grows slower every night
            took = round(typical * (1 + 0.09 * n) + random.gauss(0, 2))
        if name == "web_analytics" and n in (2, 5, 9, 12):
            attempts = 2
        elif random.random() < 0.03:
            attempts = 2
        if name == "price_changes" and n == 7:
            continue  # the scheduler skipped this night: no run at all
        if name == "supplier_feed" and n >= NIGHTS - 3:
            status, error, took = "failed", f"Source file supplier_prices_{night.isoformat()}.csv not found", 1
        if name == "customer_360" and n == NIGHTS - 1:
            status, error, took = "failed", "Out of memory joining loyalty_events to orders", 38
        if name == "finance_ledger_export" and n == 4:
            status, error, took = "failed", "Lost the connection to the ledger database", 6
        if name == "store_sales_daily" and n == 9:
            took = typical * 4  # one slow night, upstream backfill
        if attempts > 1 and status == "succeeded":
            took += round(typical * 0.6)
        begin = minutes(start) + random.randint(0, 3)
        runs.append({
            "pipeline": name, "night": night.isoformat(), "started": clock(begin),
            "finished": clock(begin + took), "minutes": took, "attempts": attempts,
            "status": status, "error": error,
        })

with open("pipelines.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["pipeline", "team", "start", "deadline"])
    out.writerows([p[:4] for p in PIPELINES])
with open("runs.csv", "w", newline="") as f:
    out = csv.DictWriter(f, list(runs[0]))
    out.writeheader()
    out.writerows(runs)
print(f"wrote {len(PIPELINES)} pipelines and {len(runs)} runs")
