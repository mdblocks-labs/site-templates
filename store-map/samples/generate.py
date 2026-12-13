"""Writes stores.csv and sales.csv: the stores of Wrenfield Garden Centres,
a made-up chain across Great Britain and Ireland, with monthly sales and
targets from January to November 2026. The towns are real; the stores,
sales and targets are invented. Sample data only.

Run from this folder: python3 generate.py
"""
import csv
import random

random.seed(46)
MONTHS = [f"2026-{m:02d}" for m in range(1, 12)]
# Garden centres sell most in spring and early summer.
SEASON = [0.55, 0.62, 0.95, 1.35, 1.55, 1.40, 1.15, 1.00, 0.90, 0.85, 0.95]

# town, region, latitude, longitude
TOWNS = [
    ("Glasgow", "Scotland", 55.86, -4.25), ("Edinburgh", "Scotland", 55.95, -3.19),
    ("Aberdeen", "Scotland", 57.15, -2.09), ("Dundee", "Scotland", 56.46, -2.97),
    ("Inverness", "Scotland", 57.48, -4.22), ("Stirling", "Scotland", 56.12, -3.94),
    ("Manchester", "North of England", 53.48, -2.24), ("Leeds", "North of England", 53.80, -1.55),
    ("Newcastle", "North of England", 54.98, -1.62), ("Liverpool", "North of England", 53.41, -2.98),
    ("Sheffield", "North of England", 53.38, -1.47), ("York", "North of England", 53.96, -1.08),
    ("Preston", "North of England", 53.76, -2.70), ("Hull", "North of England", 53.74, -0.33),
    ("Birmingham", "Midlands", 52.49, -1.89), ("Nottingham", "Midlands", 52.95, -1.15),
    ("Leicester", "Midlands", 52.64, -1.13), ("Coventry", "Midlands", 52.41, -1.51),
    ("Derby", "Midlands", 52.92, -1.48), ("Stoke-on-Trent", "Midlands", 53.00, -2.18),
    ("Lincoln", "Midlands", 53.23, -0.54),
    ("Cardiff", "Wales", 51.48, -3.18), ("Swansea", "Wales", 51.62, -3.94),
    ("Newport", "Wales", 51.58, -2.99), ("Wrexham", "Wales", 53.05, -2.99),
    ("Croydon", "South East", 51.37, -0.10), ("Enfield", "South East", 51.65, -0.08),
    ("Richmond", "South East", 51.46, -0.30), ("Brighton", "South East", 50.82, -0.14),
    ("Reading", "South East", 51.45, -0.98), ("Oxford", "South East", 51.75, -1.26),
    ("Canterbury", "South East", 51.28, 1.08), ("Guildford", "South East", 51.24, -0.57),
    ("Cambridge", "South East", 52.21, 0.12), ("Norwich", "South East", 52.63, 1.30),
    ("Bristol", "South West", 51.45, -2.59), ("Exeter", "South West", 50.72, -3.53),
    ("Plymouth", "South West", 50.38, -4.14), ("Bath", "South West", 51.38, -2.36),
    ("Bournemouth", "South West", 50.72, -1.88), ("Truro", "South West", 50.26, -5.05),
    ("Dublin", "Ireland", 53.35, -6.26), ("Cork", "Ireland", 51.90, -8.47),
    ("Galway", "Ireland", 53.27, -9.05), ("Limerick", "Ireland", 52.66, -8.63),
    ("Belfast", "Ireland", 54.60, -5.93),
]
# How each region does against target, and the stores that stand out.
REGION = {"Scotland": 1.00, "North of England": 1.01, "Midlands": 0.95, "Wales": 0.99,
          "South East": 1.02, "South West": 0.98, "Ireland": 1.05}
STANDOUT = {"Aberdeen": 0.84, "Birmingham": 0.92, "Plymouth": 0.87, "Richmond": 0.93, "Truro": 1.09, "Leicester": 0.85,
            "Galway": 1.12, "Newcastle": 0.95}
NEW = {"Inverness", "Lincoln", "Truro", "Limerick"}  # opened in 2025

stores, sales = [], []
for town, region, lat, lon in TOWNS:
    large = random.random() < 0.4
    base = random.uniform(150, 210) if large else random.uniform(70, 115)  # thousand £ a month
    stores.append({"store": f"Wrenfield {town}", "town": town, "region": region, "latitude": lat,
                   "longitude": lon, "size": "Large" if large else "Standard",
                   "opened": "2025" if town in NEW else str(random.randint(2004, 2022))})
    level = STANDOUT.get(town, REGION[region] + random.gauss(0, 0.025))
    for i, month in enumerate(MONTHS):
        target = base * SEASON[i] * 1000
        drift = (i - 5) * random.choice([-0.004, 0, 0.004])  # some stores slip, some catch up
        actual = target * (level + drift + random.gauss(0, 0.03))
        sales.append({"store": f"Wrenfield {town}", "month": month,
                      "sales": round(actual), "target": int(round(target, -2))})

for name, rows in (("stores.csv", stores), ("sales.csv", sales)):
    with open(name, "w", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]))
        out.writeheader()
        out.writerows(rows)
print(f"wrote {len(stores)} stores and {len(sales)} monthly rows")
