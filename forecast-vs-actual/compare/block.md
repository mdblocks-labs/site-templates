---
mdblocks: 1
kind: leaf
execution: transform
ports:
  in:
    actuals: Table
    forecast: Table
  out:
    weekly: Table
    accuracy: Json
    products: Table
    misses: Table
env:
  requires_python: ">=3.11"
  python:
    - "pyarrow>=16"
code:
  lang: python
  entry: compare.py
---

# compare

Adds up the products week by week and sets the actuals beside the forecast.
The total's 80% range is the forecast plus or minus the root of the summed
squares of the products' half-widths, which assumes their errors are
independent. `weekly` holds every week of either file; `accuracy` the
year-to-date figures over the weeks that have both; `products` each
product's total against its forecast; `misses` the weeks whose total fell
outside the range, latest first.
