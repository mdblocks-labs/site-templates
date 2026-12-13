---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    ledger: Table
    accounts: Table
  out:
    links: Table
    totals: Json
    monthly: Table
    lines: Table
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: flows.py
---

# flows

Sums the ledger by account and turns it into flows: each income account into
**Revenue**, Revenue into each cost group and into **Profit** (or a
**Shortfall** into Revenue when costs are larger), and each group into its
accounts. `links` holds one row per flow, in the order the site stacks them;
`totals` the headline figures; `monthly` income, costs and profit per month;
`lines` each cost account with its share of all costs.
