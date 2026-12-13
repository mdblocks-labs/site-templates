"""Writes reference.csv and current.csv: invented orders of Quayside Market,
a made-up online marketplace. The reference batch is October 2026; the
current batch is the week of 23 November 2026, with problems planted in it.
Sample data only.

Run from this folder: python3 generate.py
"""
import csv
import random
from datetime import date, timedelta

random.seed(23)
COUNTRIES = ["GB", "IE", "FR", "DE", "NL", "ES", "IT", "BE"]
PAYMENTS = ["card", "paypal", "bank_transfer", "gift_card"]
HEADER = ["order_id", "customer_id", "country", "order_date", "order_total", "items", "discount_pct",
          "payment_method", "delivery_days", "email"]


def order(n, day, late=0.0, new_payment=0.0):
    items = max(1, min(12, round(random.lognormvariate(0.7, 0.6))))
    total = round(items * random.lognormvariate(3.1, 0.45), 2)
    payment = "bnpl" if random.random() < new_payment else random.choices(PAYMENTS, [55, 25, 12, 8])[0]
    customer = f"C{random.randint(10000, 99999)}"
    return {
        "order_id": f"Q-{n}", "customer_id": customer,
        "country": random.choices(COUNTRIES, [40, 8, 14, 15, 9, 6, 5, 3])[0],
        "order_date": day.isoformat(), "order_total": f"{total:.2f}", "items": items,
        "discount_pct": random.choice([0, 0, 0, 0, 5, 10, 10, 15, 20, 25]),
        "payment_method": payment,
        "delivery_days": max(1, round(random.gauss(3.1 + late, 1.1))),
        "email": f"{customer.lower()}@example.com",
    }


reference = [order(500000 + i, date(2026, 10, 1) + timedelta(days=random.randint(0, 30))) for i in range(3000)]
current = [order(530000 + i, date(2026, 11, 23) + timedelta(days=random.randint(0, 6)), late=1.4, new_payment=0.08)
           for i in range(1200)]
# The trusted batch is not perfect either: a few gaps.
for row in random.sample(reference, 24):
    row["country"] = ""
for row in random.sample(reference, 9):
    row["email"] = ""
# The planted problems.
for row in random.sample(current, 72):
    row["country"] = ""
for row in random.sample(current, 14):
    row["email"] = ""
for row in random.sample(current, 14):
    row["order_total"] = f"{-float(row['order_total']):.2f}"
for row in random.sample(current, 3):
    row["discount_pct"] = random.choice([110, 150, 1000])
for row in random.sample(current, 5):
    row["order_date"] = "2026-12-03"
current += [dict(row) for row in random.sample(current, 9)]  # the same orders sent twice

for name, rows in (("reference.csv", reference), ("current.csv", current)):
    with open(name, "w", newline="") as f:
        out = csv.DictWriter(f, HEADER)
        out.writeheader()
        out.writerows(rows)
print(f"wrote {len(reference)} reference rows and {len(current)} current rows")
