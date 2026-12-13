"""kpis.py — this month against last month, from daily sales rows."""
from collections import defaultdict
from datetime import date

import pyarrow as pa

# id, label, unit, which direction is good
KPIS = [
    ("revenue", "Revenue", "currency", "up"),
    ("orders", "Orders", "count", "up"),
    ("aov", "Average order value", "currency", "up"),
    ("new_customers", "New customers", "count", "up"),
    ("conversion", "Web conversion", "percent", "up"),
    ("refund_rate", "Refund rate", "percent", "down"),
]


def ratios(t):
    """Each KPI from summed totals."""
    return {
        "revenue": t["revenue"],
        "orders": t["orders"],
        "aov": t["revenue"] / t["orders"] if t["orders"] else None,
        "new_customers": t["new_customers"],
        "conversion": t["web_orders"] / t["sessions"] if t["sessions"] else None,
        "refund_rate": t["refunds"] / t["revenue"] if t["revenue"] else None,
    }


def add(total, row):
    for key in ("revenue", "orders", "new_customers", "refunds"):
        total[key] += row[key] or 0
    if row["sessions"]:
        total["sessions"] += row["sessions"]
        total["web_orders"] += row["orders"]


def blank():
    return defaultdict(float)


def run(daily):
    rows = daily.to_pylist()
    for row in rows:
        row["day"] = date.fromisoformat(row["date"])
    months = sorted({(r["day"].year, r["day"].month) for r in rows})
    if len(months) < 2:
        raise ValueError("daily needs at least two months of rows")
    current, previous = months[-1], months[-2]
    label = lambda m: f"{m[0]}-{m[1]:02d}"

    by_month, by_day = defaultdict(blank), defaultdict(blank)
    by_channel = defaultdict(blank)
    for row in rows:
        month = (row["day"].year, row["day"].month)
        add(by_month[month], row)
        if month in (current, previous):
            add(by_day[row["day"]], row)
            by_channel[(month, row["channel"])]["revenue"] += row["revenue"]

    now, then = ratios(by_month[current]), ratios(by_month[previous])
    summary = []
    for kpi, name, unit, good in KPIS:
        a, b = now[kpi], then[kpi]
        summary.append({
            "metric": kpi, "label": name, "unit": unit, "good": good,
            "current": a, "previous": b,
            "change": (a - b) / b if a is not None and b else None,
            "difference": a - b if a is not None and b is not None else None,
            "period": label(current), "previous_period": label(previous),
        })

    daily_values = []
    for day, total in sorted(by_day.items()):
        month = (day.year, day.month)
        period = "current" if month == current else "previous"
        for kpi, value in ratios(total).items():
            daily_values.append({
                "metric": kpi, "date": day.isoformat(), "day": day.day,
                "period": period, "month": label(month), "value": value,
            })

    channels = []
    for channel in sorted({r["channel"] for r in rows}):
        a = by_channel[(current, channel)]["revenue"]
        b = by_channel[(previous, channel)]["revenue"]
        channels.append({
            "channel": channel, "current": a, "previous": b,
            "change": (a - b) / b if b else None,
            "share": a / now["revenue"] if now["revenue"] else None,
            "period": label(current), "previous_period": label(previous),
        })

    last12 = months[-12:]
    revenue = defaultdict(float)
    for row in rows:
        month = (row["day"].year, row["day"].month)
        if month in last12:
            revenue[(month, row["channel"])] += row["revenue"]
    monthly = [
        {"month": f"{m[0]}-{m[1]:02d}-01", "channel": c, "revenue": v}
        for (m, c), v in sorted(revenue.items())
    ]

    return {
        "summary": pa.Table.from_pylist(summary),
        "daily_values": pa.Table.from_pylist(daily_values),
        "channels": pa.Table.from_pylist(channels),
        "monthly": pa.Table.from_pylist(monthly),
    }
