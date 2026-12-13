"""profile.py — rule checks, missing values and drift for one batch."""
import datetime
import math
import re
from collections import Counter

import pyarrow as pa

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHIFT, DRIFT = 0.1, 0.25


def plain(table, name):
    """A column's values, with dates as ISO text so rules can compare them."""
    return [v.isoformat() if isinstance(v, datetime.date) else v for v in table.column(name).to_pylist()]


def kind(values):
    present = [v for v in values if v is not None]
    if present and all(isinstance(v, (int, float)) for v in present):
        return "number"
    if present and all(isinstance(v, str) and DATE.match(v) for v in present):
        return "date"
    return "text"


def label(rule):
    c = rule["column"]
    return {
        "unique": f"No repeated {c}",
        "not_null": f"{c} is always set",
        "missing": f"{c} missing in under {rule.get('warn', 0):.0%} of rows",
        "between": f"{c} between {rule.get('min')} and {rule.get('max')}",
        "one_of": f"{c} is one of the known values",
    }[rule["check"]]


def check(rule, values):
    """The failing rows' values and the status of one rule."""
    present = [v for v in values if v is not None]
    if rule["check"] == "unique":
        seen = Counter(present)
        bad = [v for v, n in seen.items() if n > 1 for _ in range(n - 1)]
    elif rule["check"] in ("not_null", "missing"):
        bad = [None] * (len(values) - len(present))
    elif rule["check"] == "between":
        bad = [v for v in present if v < rule["min"] or v > rule["max"]]
    elif rule["check"] == "one_of":
        bad = [v for v in present if v not in rule["values"]]
    else:
        raise ValueError(f"unknown check {rule['check']!r} on {rule['column']}")
    share = len(bad) / len(values) if values else 0.0
    if rule["check"] == "missing":
        status = "fail" if share > rule.get("fail", 1) else "warn" if share > rule.get("warn", 1) else "pass"
    else:
        status = rule.get("severity", "fail") if bad else "pass"
    example = ", ".join(sorted({str(v) for v in bad if v is not None})[:3])
    return bad, share, status, example


def buckets(column, ref, cur):
    """Bucket labels and both batches' shares, for a drift figure."""
    ref_p, cur_p = [v for v in ref if v is not None], [v for v in cur if v is not None]
    if not ref_p or not cur_p:
        return None
    if kind(ref_p) == "number":
        ordered = sorted(ref_p)
        edges = sorted({ordered[int(len(ordered) * q / 10)] for q in range(1, 10)})
        whole = all(isinstance(v, int) for v in ref_p + cur_p)
        middle = [(f"{a}" if b == a + 1 else f"{a}–{b - 1}") if whole else f"{a:g} to {b:g}" for a, b in zip(edges, edges[1:])]
        names = [f"under {edges[0]:g}"] + middle + [f"{edges[-1]:g} or more"]

        def place(v):
            return sum(v >= e for e in edges)
        ref_n, cur_n = Counter(place(v) for v in ref_p), Counter(place(v) for v in cur_p)
        keys = list(range(len(names)))
    else:
        categories = sorted(set(ref_p) | set(cur_p))
        if len(categories) >= 20:
            return None
        names, keys = categories, categories
        ref_n, cur_n = Counter(ref_p), Counter(cur_p)
    rows, psi = [], 0.0
    for order, (key, name) in enumerate(zip(keys, names)):
        if not ref_n[key] and not cur_n[key]:
            continue
        r = max(ref_n[key] / len(ref_p), 1e-4)
        c = max(cur_n[key] / len(cur_p), 1e-4)
        psi += (c - r) * math.log(c / r)
        rows += [{"column": column, "bucket": name, "order": order, "batch": "Reference", "share": ref_n[key] / len(ref_p)},
                 {"column": column, "bucket": name, "order": order, "batch": "Current", "share": cur_n[key] / len(cur_p)}]
    return rows, psi


def run(current, reference, rules):
    n = current.num_rows
    checks = []
    for rule in rules:
        if rule["column"] not in current.column_names:
            raise ValueError(f"rules.json names {rule['column']!r}, which current.csv lacks")
        bad, share, status, example = check(rule, plain(current, rule["column"]))
        checks.append({"check": label(rule), "column": rule["column"], "status": status,
                       "failing_rows": len(bad), "failing_share": share, "example": example})

    columns, distributions = [], []
    for name in current.column_names:
        cur = plain(current, name)
        ref = plain(reference, name) if name in reference.column_names else []
        k = kind(cur)
        drift = buckets(name, ref, cur) if k != "date" else None
        psi = drift[1] if drift else None
        if drift:
            distributions += drift[0]
        numbers = [v for v in cur if isinstance(v, (int, float))]
        columns.append({
            "column": name, "type": k,
            "missing": sum(v is None for v in cur) / n if n else 0.0,
            "missing_reference": sum(v is None for v in ref) / len(ref) if ref else None,
            "distinct": len({v for v in cur if v is not None}),
            "min": min(numbers) if numbers else None,
            "max": max(numbers) if numbers else None,
            "psi": psi,
            "drift": None if psi is None else "drift" if psi > DRIFT else "shift" if psi > SHIFT else "stable",
        })

    failed = [c for c in checks if c["status"] == "fail"]
    warned = [c for c in checks if c["status"] == "warn"]
    drifted = [c for c in columns if c["drift"] == "drift"]
    verdict = "Hold" if failed else "Use with care" if warned or drifted else "Ready"
    summary = {
        "rows": n, "reference_rows": reference.num_rows, "columns": len(current.column_names),
        "checks": len(checks), "passed": len(checks) - len(failed) - len(warned),
        "warned": len(warned), "failed": len(failed),
        "missing_columns": sum(c["missing"] > 0 for c in columns),
        "drifted": [c["column"] for c in drifted],
        "shifted": [c["column"] for c in columns if c["drift"] == "shift"],
        "verdict": verdict,
        "failed_checks": [c["check"] for c in failed],
    }
    return {
        "summary": summary,
        "checks": pa.Table.from_pylist(sorted(checks, key=lambda c: ("fail", "warn", "pass").index(c["status"]))),
        "columns": pa.Table.from_pylist(columns),
        "distributions": pa.Table.from_pylist(distributions),
    }
