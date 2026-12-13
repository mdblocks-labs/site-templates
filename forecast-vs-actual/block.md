---
mdblocks: 1
kind: composite
ports: {}
card:
  usage:
    - workflow
  title: Forecast vs actual
  field: Data processing / Reports / Dashboards
---

# forecast-vs-actual

**Are we on track against the forecast?** Sets weekly actuals beside the
forecast and its 80% range: how far the year runs ahead or behind, how large
the weekly error is, how often the actuals stayed inside the range, which
products drift, and the weeks that fell outside it. The [samples](samples/)
are invented weekly unit sales of Larkspur Bikes, a made-up e-bike maker,
for 2025 and 2026 to the week of 23 November, and the forecast for 2026 it
made in January.

```mdb-wire
import compare
import load

load.actuals -> compare.actuals
load.forecast -> compare.forecast
```

## Template guide

The site in [`site/`](site/) reads four outputs of `compare`. To use it on
another workflow, make that workflow produce outputs with these columns and
point `reads:` in `site/site.md`, the page and each `.vl.json` at them.

| Output | Type | Columns |
|---|---|---|
| `compare.weekly` | Table | one row per period: `week` (`YYYY-MM-DD`, the period's first day), `actual`, `forecast`, `lower`, `upper` (numbers; null where a period has none) |
| `compare.accuracy` | Json | an object: `first_week`, `last_week`, `weeks` (periods with both), `ytd_actual`, `ytd_forecast`, `ytd_change` (fraction), `mape` (mean absolute percentage error, a fraction), `inside` (periods inside the range), `remaining_forecast`, `outlook` (actuals so far plus the rest of the forecast), `plan` (the whole forecast) |
| `compare.products` | Table | `product` (string), `actual`, `forecast`, `change` (fraction), `mape` (fraction) |
| `compare.misses` | Table | the periods outside the range, latest first: `week`, `actual`, `forecast`, `lower`, `upper`, `gap` (`actual` − `forecast`), `side` (`above` or `below`) |

Periods need not be weeks: days or months work, with the page's wording and
the charts' axis formats changed. The unit is set once at the top of the
page's script (`UNIT`); for money, change `count()` there to a currency
format. If the forecast has no range, give `lower` and `upper` the forecast's
value and the range draws as a line.

Next steps a chat can offer:

- **Use my own data:** export `actuals.csv` and `forecast.csv` with the
  columns of [the samples](samples/) and set `folder` in a preset.
- **Add a forecast block** that makes `forecast.csv` from the actuals, so the
  range updates every week.
- **Break it down** by region or channel as well as by product.
