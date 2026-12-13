---
mdblocks: 1
kind: composite
ports: {}
card:
  usage:
    - workflow
  title: KPI overview
  field: Data processing / Reports / Dashboards
---

# kpi-overview

**How did this month go, against last month?** A one-page overview of six
KPIs, each with its change and its days, then revenue by day, by channel and
over twelve months. The [samples](samples/) are invented daily sales of
Fernhill Coffee Co., a made-up online coffee roaster, for November 2026
against October 2026.

```mdb-wire
import kpis
import load

load.daily -> kpis.daily
```

## Template guide

The site in [`site/`](site/) reads four tables from `kpis`. To use it on
another workflow, make that workflow produce tables with these names' columns
and point `reads:` in `site/site.md`, the page and each `.vl.json` at them.
Column names matter; their order does not.

| Output | Type | Columns |
|---|---|---|
| `kpis.summary` | Table | one row per KPI: `metric` (string id), `label` (string), `unit` (`currency`, `count` or `percent`, a percent as a fraction), `good` (`up` or `down`: which change is good), `current` and `previous` (numbers), `change` (fraction, null when `previous` is 0), `difference` (`current` − `previous`, shown in points for a percent), `period` and `previous_period` (`YYYY-MM`) |
| `kpis.daily_values` | Table | `metric` (the ids in `summary`), `date` (`YYYY-MM-DD`), `day` (day of the month), `period` (`current` or `previous`), `month` (`YYYY-MM`), `value` (number) |
| `kpis.channels` | Table | `channel` (string), `current` and `previous` (revenue), `change` (fraction), `share` (fraction of this month's revenue), `period` and `previous_period` (`YYYY-MM`) |
| `kpis.monthly` | Table | `month` (`YYYY-MM-01`), `channel` (string), `revenue` (number) |

The page draws whatever KPIs `summary` lists, in its order, so six is not
fixed. Channels may be any segment: regions, plans or products. The currency
is set once at the top of the page's script (`CURRENCY`).

If the workflow has raw rows rather than these tables, copy [`kpis/`](kpis/)
beside them: it needs one row per day and segment with `date`, `channel`,
`orders`, `revenue`, `new_customers`, `refunds` and `sessions`.

Next steps a chat can offer:

- **Use my own data:** put a `daily.csv` with the columns above in a folder and
  set `folder` in a preset, or wire your own source into `kpis.daily`.
- **Change the KPIs:** add a row to `KPIS` in `kpis/kpis.py` and a line to
  `ratios()`; the page draws it with no change.
- **Compare with the same month last year** instead of the month before.
