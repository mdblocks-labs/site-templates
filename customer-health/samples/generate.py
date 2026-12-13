"""Writes accounts.csv: invented customer accounts of Brightlane, a made-up
project-management app, as of 2026-12-01. Sample data only.

Run from this folder: python3 generate.py
"""
import csv
import random
from datetime import date, timedelta

random.seed(11)
AS_OF = date(2026, 12, 1)
FIRST = ["Harbor", "Pine", "Copper", "Northgate", "Willow", "Summit", "Bluebird", "Cedar", "Ironwood",
         "Maple", "Lumen", "Orchard", "Riverside", "Stonebridge", "Tandem", "Upland", "Vantage", "Wren",
         "Alder", "Beacon", "Cobalt", "Driftwood", "Ember", "Fable", "Granite"]
SECOND = ["Logistics", "Dental", "Studio", "Builders", "Foods", "Health", "Legal", "Labs", "Outfitters",
          "Media", "Partners", "Clinic", "Robotics", "Supply"]
OWNERS = ["Amara", "Ben", "Chloe", "Dev", "Elena"]
PLANS = [("Starter", 0.45, 90, 400, 3, 15), ("Growth", 0.4, 400, 2200, 12, 60), ("Enterprise", 0.15, 2500, 9000, 60, 300)]

names = random.sample([f"{a} {b}" for a in FIRST for b in SECOND], 214)
rows = []
for name in names:
    plan = random.choices(PLANS, weights=[p[1] for p in PLANS])[0]
    mrr = round(random.uniform(plan[2], plan[3]) / 10) * 10
    seats = random.randint(plan[4], plan[5])
    # A hidden "true" health: most accounts do well, about one in four struggles.
    health = random.uniform(0.1, 0.6) if random.random() < 0.22 else random.betavariate(9, 1.4)
    bad = 1 - health
    # Each struggling account has one main problem; the others drift a little.
    problem = random.choices(["usage", "adoption", "support", "survey", "quiet"], [35, 20, 15, 15, 15])[0]
    hit = lambda name, strong, mild: strong * bad if problem == name else mild * bad
    adoption = max(0.05, random.uniform(0.6, 0.95) * (1 - hit("adoption", 1.3, 0.35)))
    active_prev = max(1, round(seats * adoption))
    trend = random.gauss(0.04, 0.05) - hit("usage", 1.0, 0.3)
    active = max(0, min(seats, round(active_prev * (1 + trend))))
    tickets_open = max(0, round(random.gauss(0.5 + hit("support", 12, 4), 0.8)))
    tickets_90d = tickets_open + random.randint(0, 6)
    nps = max(0, min(10, round(random.gauss(8.7 - hit("survey", 12, 5), 0.9))))
    last_login = max(0, round(random.expovariate(1 / (1.5 + hit("quiet", 70, 14)))))
    renewal = AS_OF + timedelta(days=random.randint(5, 365))
    rows.append([name, plan[0], random.choice(OWNERS), mrr, seats, active, active_prev,
                 tickets_open, tickets_90d, nps, last_login, renewal.isoformat()])

with open("accounts.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["account", "plan", "owner", "mrr", "seats", "active_users_30d", "active_users_prev_30d",
                  "open_tickets", "tickets_90d", "nps", "days_since_login", "renewal_date"])
    out.writerows(rows)
print(f"wrote {len(rows)} rows")
