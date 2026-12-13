---
mdblocks: 1
kind: composite
ports: {}
card:
  usage:
    - workflow
  title: Money flow
  field: Data processing / Reports / Dashboards
---

# money-flow

**Where did the money come from, and where did it go?** Sums a year of
bookkeeping entries by account and draws them as one flow: income streams
into revenue, revenue into cost groups and profit, each group into its
accounts. Then income against costs month by month, and the largest cost
lines. The [samples](samples/) are invented books of Tidewater Studio, a
made-up design and software studio, for December 2025 to November 2026.

```mdb-wire
import flows
import load

load.ledger -> flows.ledger
load.accounts -> flows.accounts
```

## Template guide

The site in [`site/`](site/) reads four outputs of `flows`. To use it on
another workflow, make that workflow produce outputs with these columns and
point `reads:` in `site/site.md`, the page and each `.vl.json` at them.

| Output | Type | Columns |
|---|---|---|
| `flows.links` | Table | one row per flow: `source` and `target` (node names), `amount` (positive number), `kind` (`income`, `cost`, `profit` or `loss`: the flow's colour). The page lays the flow out itself: a node with nothing flowing in is the first column, and each flow moves one column right. Rows are stacked in the order given |
| `flows.totals` | Json | an object: `first_month` and `last_month` (`YYYY-MM`), `income`, `costs`, `profit`, `margin` (fraction), `largest_group`, `largest_group_share` (fraction), `largest_line`, `largest_line_amount` |
| `flows.monthly` | Table | `month` (`YYYY-MM-01`), `income`, `costs`, `profit` |
| `flows.lines` | Table | `line` (string), `group` (string), `amount`, `share` (fraction of all costs), `per_month` |

Any `source, target, amount` table draws as a flow: a budget by department,
energy by source and use, a funnel of visitors to orders. Keep `kind` to one
of the four colours, or give every row `cost`. The currency is set once at
the top of the page's script (`CURRENCY`).

Next steps a chat can offer:

- **Use my own books:** export the ledger as `ledger.csv` (`date`, `account`,
  `amount`) with an `accounts.csv` that gives each account its `type` and
  `group`, and set `folder` in a preset.
- **Compare with last year:** read two years and add the previous year's
  amount to `lines`.
- **Show one month** by filtering the ledger before `flows`.
