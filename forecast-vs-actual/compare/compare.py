"""compare.py — actual sales against the forecast, week by week."""
import math
from collections import defaultdict

import pyarrow as pa

MISSES = pa.schema([("week", pa.string()), ("actual", pa.float64()), ("forecast", pa.float64()),
                    ("lower", pa.float64()), ("upper", pa.float64()), ("gap", pa.float64()),
                    ("side", pa.string())])


def run(actuals, forecast):
    actual: dict[str, float] = defaultdict(float)
    actual_by: dict[tuple[str, str], float] = {}
    for row in actuals.to_pylist():
        actual[row["week"]] += row["units"]
        actual_by[(row["week"], row["product"])] = float(row["units"])

    planned: dict[str, float] = defaultdict(float)
    low: dict[str, float] = defaultdict(float)
    high: dict[str, float] = defaultdict(float)
    sold: dict[str, float] = defaultdict(float)
    meant: dict[str, float] = defaultdict(float)
    errors: dict[str, list[float]] = defaultdict(list)
    for row in forecast.to_pylist():
        week, product, f = row["week"], row["product"], float(row["forecast"])
        planned[week] += f
        low[week] += (f - row["lower_80"]) ** 2
        high[week] += (row["upper_80"] - f) ** 2
        if (week, product) in actual_by:
            a = actual_by[(week, product)]
            sold[product] += a
            meant[product] += f
            errors[product].append(abs(a - f) / f if f else 0.0)

    def lower(week: str) -> float:
        return planned[week] - math.sqrt(low[week])

    def upper(week: str) -> float:
        return planned[week] + math.sqrt(high[week])

    weekly = [{
        "week": w,
        "actual": actual.get(w),
        "forecast": planned[w] if w in planned else None,
        "lower": lower(w) if w in planned else None,
        "upper": upper(w) if w in planned else None,
    } for w in sorted(set(actual) | set(planned))]

    both = sorted(w for w in actual if w in planned)
    if not both:
        raise ValueError("no week has both an actual and a forecast")
    inside = [w for w in both if lower(w) <= actual[w] <= upper(w)]
    ytd_a = sum(actual[w] for w in both)
    ytd_f = sum(planned[w] for w in both)
    remaining = sum(f for w, f in planned.items() if w > both[-1])
    accuracy = {
        "first_week": both[0], "last_week": both[-1], "weeks": len(both),
        "ytd_actual": ytd_a, "ytd_forecast": ytd_f, "ytd_change": (ytd_a - ytd_f) / ytd_f,
        "mape": sum(abs(actual[w] - planned[w]) / planned[w] for w in both) / len(both),
        "inside": len(inside),
        "remaining_forecast": remaining,
        "outlook": ytd_a + remaining,
        "plan": ytd_f + remaining,
    }
    products = [{
        "product": p, "actual": sold[p], "forecast": meant[p],
        "change": (sold[p] - meant[p]) / meant[p],
        "mape": sum(errors[p]) / len(errors[p]),
    } for p in sorted(sold, key=lambda p: -sold[p])]
    misses = [{
        "week": w, "actual": actual[w], "forecast": planned[w], "lower": lower(w), "upper": upper(w),
        "gap": actual[w] - planned[w], "side": "above" if actual[w] > upper(w) else "below",
    } for w in reversed(both) if w not in inside]
    return {
        "weekly": pa.Table.from_pylist(weekly),
        "accuracy": accuracy,
        "products": pa.Table.from_pylist(products),
        "misses": pa.Table.from_pylist(misses, schema=MISSES),
    }
