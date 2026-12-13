---
mdblocks: 1
kind: composite
ports: {}
card:
  usage:
    - workflow
  title: Customer health
  field: Data processing / Reports / Dashboards
---

# customer-health

**Which customers are at risk, and why?** Scores every account from 0 to 100
on usage, adoption, support load, survey score and recent logins, then shows
all of them on one beeswarm, the accounts to call before they renew, and
which signal pulls the most revenue down. The [samples](samples/) are 214
invented accounts of Brightlane, a made-up project-management app, as of
1 December 2026.

```mdb-wire
import load
import score

load.accounts -> score.accounts
```

## Template guide

The site in [`site/`](site/) reads four outputs of `score`. To use it on
another workflow, make that workflow produce outputs with these columns and
point `reads:` in `site/site.md`, the page and each `.vl.json` at them.

| Output | Type | Columns |
|---|---|---|
| `score.accounts` | Table | one row per account: `account`, `plan`, `owner` (strings), `mrr` (number), `score` (0 to 100, one decimal), `band` (`Healthy`, `Watch` or `At risk`), `reason` (string), `swarm_y` and `size` (the beeswarm's layout: copy `beeswarm()` from `score/score.py`) |
| `score.watchlist` | Table | the accounts to act on, in the order to show them: `account`, `band`, `score`, `mrr`, `renewal_date` (`YYYY-MM-DD`), `renewal_days`, `reason`, `owner` |
| `score.drivers` | Table | `driver` (string), `band`, `accounts` (count), `mrr` (number) |
| `score.summary` | Json | an object: `as_of`, `accounts`, `mrr`, `healthy`, `watch`, `at_risk`, `at_risk_mrr`, `at_risk_mrr_share` (fraction), `renewals_90d_flagged`, `renewals_90d_flagged_mrr`, `median_score` |

The bands, their names and their colours are fixed in the page and in
`beeswarm.vl.json` and `drivers.vl.json`; rename them in all three. If the
workflow already has its own score, keep it and compute only `band`, `reason`
and the layout columns. The currency is set once at the top of the page's
script (`CURRENCY`).

Next steps a chat can offer:

- **Use my own data:** export accounts as `accounts.csv` with the columns of
  [the sample](samples/accounts.csv) and set `folder` in a preset.
- **Tune the score:** change `WEIGHTS` or the band limits in `score/score.py`.
- **Add a signal**, such as invoices paid late, as a new entry in `signals()`.
