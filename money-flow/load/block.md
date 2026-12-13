---
mdblocks: 1
kind: leaf
execution: io
ports:
  out:
    ledger: Table
    accounts: Table
params:
  folder:
    dtype: string
    default: "samples"
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: load.py
---

# load

Reads `ledger.csv` (one row per entry: `date`, `account`, `amount`, income
positive and costs negative) and `accounts.csv` (each account's `type`,
`income` or `cost`, and its `group`) from `folder`. A relative `folder` is
read from the workflow's folder. It is an `io` step because it reads files no
port declares, so it runs every time; `flows` after it is cached by content.
