"""Writes daily.csv: invented daily sales for Fernhill Coffee Co., a made-up
online coffee roaster, from 2025-11-01 to 2026-11-30. Sample data only.

Run from this folder: python3 generate.py
"""
import csv
import math
import random
from datetime import date, timedelta

random.seed(7)
START, END = date(2025, 11, 1), date(2026, 11, 30)
CHANNELS = {
    # channel: (orders a day at the start, average order value, sessions per order)
    "Web shop": (120, 38.0, 42.0),
    "Marketplace": (70, 31.0, None),
    "Wholesale": (9, 240.0, None),
}

rows = []
day = START
while day <= END:
    t = (day - START).days / 365
    for channel, (base, aov, sessions_per_order) in CHANNELS.items():
        growth = 1 + 0.22 * t if channel != "Marketplace" else 1 + 0.05 * t
        weekly = 1.18 if day.weekday() >= 5 and channel != "Wholesale" else 1.0
        if channel == "Wholesale" and day.weekday() >= 5:
            weekly = 0.55
        season = 1 + 0.12 * math.cos(2 * math.pi * (day.timetuple().tm_yday - 350) / 365)
        spike = 1.7 if day in (date(2025, 11, 28), date(2026, 11, 27)) else 1.0
        spike *= 1.3 if day in (date(2025, 12, 1), date(2026, 11, 30)) else 1.0
        orders = max(0, round(base * growth * weekly * season * spike * random.uniform(0.9, 1.1)))
        value = aov * (1 + 0.05 * t) * random.uniform(0.92, 1.08)
        if channel == "Web shop" and day.month == 11 and day.year == 2026:
            value *= 1.04  # a bundle launched in November
        revenue = round(orders * value, 2)
        new = round(orders * (0.34 if channel == "Web shop" else 0.22) * random.uniform(0.8, 1.2))
        if day.year == 2026 and day.month == 11 and channel == "Web shop":
            new = round(new * 1.25)  # the launch brought new buyers
        refund_share = 0.018 if channel != "Marketplace" else 0.031
        if day.year == 2026 and day.month == 11 and channel == "Marketplace":
            refund_share = 0.041  # a courier problem
        refunds = round(revenue * refund_share * random.uniform(0.5, 1.5), 2)
        sessions = round(orders * sessions_per_order * random.uniform(0.9, 1.1)) if sessions_per_order else ""
        if sessions and day.year == 2026 and day.month == 11:
            sessions = round(sessions * 1.07)  # more traffic, slightly lower conversion
        rows.append([day.isoformat(), channel, orders, f"{revenue:.2f}", new, f"{refunds:.2f}", sessions])
    day += timedelta(days=1)

with open("daily.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["date", "channel", "orders", "revenue", "new_customers", "refunds", "sessions"])
    out.writerows(rows)
print(f"wrote {len(rows)} rows")
