"""Writes actuals.csv and forecast.csv: invented weekly unit sales of
Larkspur Bikes, a made-up e-bike maker, from January 2025 to the week of
23 November 2026, and the forecast for 2026 it made in January.
Sample data only.

Run from this folder: python3 generate.py
"""
import csv
import math
import random
from datetime import date, timedelta

random.seed(3)
FIRST, LAST_ACTUAL, LAST_FORECAST = date(2025, 1, 6), date(2026, 11, 23), date(2026, 12, 28)
FORECAST_FROM = date(2026, 1, 5)
# product: (units a week at the start, growth the forecast assumed, growth that happened)
PRODUCTS = {"City": (260, 0.10, 0.16), "Cargo": (95, 0.12, 0.31), "Trail": (140, 0.08, -0.04)}


def season(day):
    """A spring and summer peak, a quiet winter, a pre-Christmas bump."""
    t = day.timetuple().tm_yday / 365
    bump = 0.25 * math.exp(-((t - 0.93) / 0.025) ** 2)
    return 1 + 0.45 * math.sin(2 * math.pi * (t - 0.2)) + bump


actuals, forecast = [], []
week = FIRST
while week <= LAST_FORECAST:
    for product, (base, assumed, real) in PRODUCTS.items():
        expected = base * season(week)
        if week.year == 2026:
            plan = expected * (1 + assumed)
            spread = plan * (0.075 + 0.0008 * (week - FORECAST_FROM).days / 7)
            forecast.append([week.isoformat(), product, round(plan), round(plan - 1.28 * spread), round(plan + 1.28 * spread)])
        if week <= LAST_ACTUAL:
            growth = 1 + real if week.year == 2026 else 1
            noise = random.gauss(1, 0.09)
            if week == date(2026, 6, 15) and product == "City":
                noise *= 0.55  # a supplier delay
            actuals.append([week.isoformat(), product, max(0, round(expected * growth * noise))])
    week += timedelta(days=7)

with open("actuals.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["week", "product", "units"])
    out.writerows(actuals)
with open("forecast.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["week", "product", "forecast", "lower_80", "upper_80"])
    out.writerows(forecast)
print(f"wrote {len(actuals)} actual rows and {len(forecast)} forecast rows")
