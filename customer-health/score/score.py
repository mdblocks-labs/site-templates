"""score.py — a health score per account, the watchlist and what drives it."""
import math
from collections import defaultdict
from datetime import date
from statistics import median

import pyarrow as pa

WEIGHTS = {"usage": 0.30, "adoption": 0.20, "support": 0.15, "survey": 0.20, "recency": 0.15}
DRIVERS = {"usage": "Falling usage", "adoption": "Low adoption", "support": "Support load",
           "survey": "Low survey score", "recency": "Gone quiet"}
# The beeswarm's geometry, in pixels: the plot is about 980 px wide for scores
# 0 to 100 and 280 px high. A narrower page draws the circles a little closer.
PX_PER_POINT, HALF_HEIGHT = 9.8, 134


def clamp(v):
    return max(0.0, min(1.0, v))


def signals(a):
    usage_change = a["active_users_30d"] / a["active_users_prev_30d"] - 1 if a["active_users_prev_30d"] else 0.0
    adoption = a["active_users_30d"] / a["seats"] if a["seats"] else 0.0
    parts = {
        "usage": clamp(0.8 + usage_change * 1.5),
        "adoption": clamp((adoption - 0.15) / 0.6),
        "support": clamp(1 - a["open_tickets"] / 6),
        "survey": clamp(a["nps"] / 10),
        "recency": clamp(1 - (a["days_since_login"] - 3) / 27),
    }
    words = {
        "usage": f"Usage down {-usage_change:.0%}" if usage_change < 0 else "Usage flat",
        "adoption": f"{adoption:.0%} of seats active",
        "support": f"{a['open_tickets']} open tickets",
        "survey": f"Survey score {a['nps']}/10",
        "recency": f"No login for {a['days_since_login']} days",
    }
    return usage_change, adoption, parts, words


def beeswarm(rows):
    """Places each circle as near the centre line as it can without overlap."""
    placed = []
    for row in sorted(rows, key=lambda r: -r["mrr"]):
        x, r = row["score"] * PX_PER_POINT, math.sqrt(row["size"] / math.pi)
        best = 0.0
        for step in range(0, 400):
            y = (step + 1) // 2 * (1 if step % 2 else -1)
            if all((x - px) ** 2 + (y - py) ** 2 >= (r + pr + 1) ** 2 for px, py, pr in placed):
                best = y
                break
        best = max(-HALF_HEIGHT, min(HALF_HEIGHT, best))
        placed.append((x, best, r))
        row["swarm_y"] = float(best)


def run(accounts, as_of):
    today = date.fromisoformat(as_of)
    rows = accounts.to_pylist()
    top_mrr = max(a["mrr"] for a in rows)
    for a in rows:
        usage_change, adoption, parts, words = signals(a)
        a["score"] = round(100 * sum(WEIGHTS[k] * v for k, v in parts.items()), 1)
        a["band"] = "Healthy" if a["score"] >= 70 else "Watch" if a["score"] >= 50 else "At risk"
        worst = max(parts, key=lambda k: WEIGHTS[k] * (1 - parts[k]))
        a["reason"], a["driver"] = words[worst], DRIVERS[worst]
        a["usage_change"], a["adoption"] = usage_change, adoption
        a["renewal_days"] = (date.fromisoformat(a["renewal_date"]) - today).days
        a["size"] = math.pi * (3 + 9 * math.sqrt(a["mrr"] / top_mrr)) ** 2
    beeswarm(rows)

    keep = ["account", "plan", "owner", "mrr", "score", "band", "reason", "driver", "usage_change",
            "adoption", "open_tickets", "nps", "days_since_login", "renewal_date", "renewal_days",
            "swarm_y", "size"]
    out = [{k: a[k] for k in keep} for a in sorted(rows, key=lambda a: a["score"])]
    watch = [a for a in out if a["band"] != "Healthy"]
    watch.sort(key=lambda a: (a["renewal_days"], -a["mrr"]))
    watchlist = [{k: a[k] for k in ["account", "band", "score", "mrr", "renewal_date", "renewal_days",
                                     "reason", "owner", "plan"]} for a in watch]

    drivers = defaultdict(lambda: {"accounts": 0, "mrr": 0})
    for a in watch:
        drivers[(a["driver"], a["band"])]["accounts"] += 1
        drivers[(a["driver"], a["band"])]["mrr"] += a["mrr"]
    driver_rows = [{"driver": d, "band": b, **v} for (d, b), v in sorted(drivers.items())]

    total_mrr = sum(a["mrr"] for a in out)
    risk = [a for a in out if a["band"] == "At risk"]
    soon = [a for a in watch if a["renewal_days"] <= 90]
    summary = {
        "as_of": as_of,
        "accounts": len(out),
        "mrr": total_mrr,
        "healthy": sum(a["band"] == "Healthy" for a in out),
        "watch": sum(a["band"] == "Watch" for a in out),
        "at_risk": len(risk),
        "at_risk_mrr": sum(a["mrr"] for a in risk),
        "at_risk_mrr_share": sum(a["mrr"] for a in risk) / total_mrr if total_mrr else None,
        "renewals_90d_flagged": len(soon),
        "renewals_90d_flagged_mrr": sum(a["mrr"] for a in soon),
        "median_score": median(a["score"] for a in out),
    }
    return {
        "accounts": pa.Table.from_pylist(out),
        "watchlist": pa.Table.from_pylist(watchlist),
        "drivers": pa.Table.from_pylist(driver_rows),
        "summary": summary,
    }
