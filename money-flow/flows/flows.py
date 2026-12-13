"""flows.py — where the money came from and where it went, as flows."""
from collections import defaultdict

import pyarrow as pa


def run(ledger, accounts):
    kinds = {a["account"]: (a["type"], a["group"]) for a in accounts.to_pylist()}
    entries = ledger.to_pylist()
    unknown = sorted({e["account"] for e in entries} - kinds.keys())
    if unknown:
        raise ValueError(f"accounts.csv lacks: {', '.join(unknown)}")

    by_account, by_month = defaultdict(float), defaultdict(lambda: defaultdict(float))
    for e in entries:
        kind, _ = kinds[e["account"]]
        by_account[e["account"]] += abs(e["amount"])
        by_month[e["date"][:7]][kind] += abs(e["amount"])

    income = {a: v for a, v in by_account.items() if kinds[a][0] == "income"}
    costs = {a: v for a, v in by_account.items() if kinds[a][0] == "cost"}
    groups = defaultdict(float)
    for a, v in costs.items():
        groups[kinds[a][1]] += v
    total_in, total_out = sum(income.values()), sum(costs.values())
    profit = total_in - total_out

    links = [{"source": a, "target": "Revenue", "amount": v, "kind": "income"}
             for a, v in sorted(income.items(), key=lambda kv: -kv[1])]
    if profit < 0:
        links.append({"source": "Shortfall", "target": "Revenue", "amount": -profit, "kind": "loss"})
    order = sorted(groups, key=lambda g: -groups[g])
    links += [{"source": "Revenue", "target": g, "amount": groups[g], "kind": "cost"} for g in order]
    if profit > 0:
        links.append({"source": "Revenue", "target": "Profit", "amount": profit, "kind": "profit"})
    for g in order:
        links += [{"source": g, "target": a, "amount": v, "kind": "cost"}
                  for a, v in sorted(costs.items(), key=lambda kv: -kv[1]) if kinds[a][1] == g]

    months = sorted(by_month)
    biggest = max(costs, key=lambda a: costs[a])
    totals = {
        "first_month": months[0], "last_month": months[-1],
        "income": total_in, "costs": total_out, "profit": profit,
        "margin": profit / total_in if total_in else None,
        "largest_group": order[0], "largest_group_share": groups[order[0]] / total_out,
        "largest_line": biggest, "largest_line_amount": costs[biggest],
    }
    monthly = [{"month": f"{m}-01", "income": by_month[m]["income"], "costs": by_month[m]["cost"],
                "profit": by_month[m]["income"] - by_month[m]["cost"]} for m in months]
    lines = [{"line": a, "group": kinds[a][1], "amount": v, "share": v / total_out,
              "per_month": v / len(months)} for a, v in sorted(costs.items(), key=lambda kv: -kv[1])]
    return {
        "links": pa.Table.from_pylist(links),
        "totals": totals,
        "monthly": pa.Table.from_pylist(monthly),
        "lines": pa.Table.from_pylist(lines),
    }
