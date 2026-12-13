"""attainment.py — each store's sales against target, and where it is."""
from collections import defaultdict
from dataclasses import asdict, dataclass

import pyarrow as pa

BEHIND, AHEAD = 0.95, 1.0


@dataclass
class Store:
    store: str
    town: str
    region: str
    latitude: float
    longitude: float
    size: str
    sales: float
    target: float
    attainment: float
    gap: float
    recent: float
    status: str


def status(share: float) -> str:
    return "Behind" if share < BEHIND else "Ahead" if share >= AHEAD else "Near"


def run(stores, sales, through):
    rows = [r for r in sales.to_pylist() if r["month"] <= through]
    if not rows:
        raise ValueError(f"no sales up to {through}")
    months = sorted({r["month"] for r in rows})
    recent = set(months[-3:])
    total: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
    chain: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for r in rows:
        t = total[r["store"]]
        t[0] += r["sales"]
        t[1] += r["target"]
        if r["month"] in recent:
            t[2] += r["sales"]
            t[3] += r["target"]
        chain[r["month"]][0] += r["sales"]
        chain[r["month"]][1] += r["target"]

    out: list[Store] = []
    for s in stores.to_pylist():
        if s["store"] not in total:
            raise ValueError(f"{s['store']} has no sales up to {through}")
        got, aim, got3, aim3 = total[s["store"]]
        out.append(Store(s["store"], s["town"], s["region"], s["latitude"], s["longitude"], s["size"],
                         got, aim, got / aim, got - aim, got3 / aim3, status(got / aim)))
    out.sort(key=lambda r: r.attainment)

    regions: dict[str, list[Store]] = defaultdict(list)
    for r in out:
        regions[r.region].append(r)
    region_rows = []
    for name, members in regions.items():
        got = sum(r.sales for r in members)
        aim = sum(r.target for r in members)
        region_rows.append({"region": name, "stores": len(members),
                            "behind": sum(r.status == "Behind" for r in members),
                            "sales": got, "target": aim, "attainment": got / aim, "gap": got - aim})
    region_rows.sort(key=lambda r: r["attainment"])
    weakest, strongest = region_rows[0], region_rows[-1]

    got = sum(r.sales for r in out)
    aim = sum(r.target for r in out)
    summary = {
        "first_month": months[0], "through": months[-1], "stores": len(out),
        "sales": got, "target": aim, "attainment": got / aim, "gap": got - aim,
        "behind": sum(r.status == "Behind" for r in out),
        "near": sum(r.status == "Near" for r in out),
        "ahead": sum(r.status == "Ahead" for r in out),
        "shortfall": sum(r.gap for r in out if r.status == "Behind"),
        "weakest_region": weakest["region"], "weakest_attainment": weakest["attainment"],
        "strongest_region": strongest["region"], "strongest_attainment": strongest["attainment"],
    }
    return {
        "summary": summary,
        "stores": pa.Table.from_pylist([asdict(r) for r in out]),
        "regions": pa.Table.from_pylist(region_rows),
        "monthly": pa.Table.from_pylist([{"month": m, "sales": chain[m][0], "target": chain[m][1]} for m in months]),
    }
