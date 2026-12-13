---
mdblocks: 1
kind: composite
ports: {}
card:
  usage:
    - workflow
  title: Store map
  field: Data processing / Reports / Dashboards
---

# store-map

**Which stores are behind target, and where?** Adds up each store's sales
against its target for the year so far, marks it **Behind**, **Near** or
**Ahead**, and puts every store on a map, sized by sales. Then the stores
furthest behind, each region and the chain month by month. The
[samples](samples/) are the invented stores of Wrenfield Garden Centres, a
made-up chain in real towns across Great Britain and Ireland, from January
to November 2026.

```mdb-wire
import load
import attainment

load.stores -> attainment.stores
load.sales -> attainment.sales
```

## Template guide

The site in [`site/`](site/) reads four outputs of `attainment`. To use it
on another workflow, make that workflow produce outputs with these columns
and point `reads:` in `site/site.md`, the page and each `.vl.json` at them.

| Output | Type | Columns |
|---|---|---|
| `attainment.summary` | Json | an object: `first_month` and `through` (`YYYY-MM`), `stores`, `sales`, `target`, `attainment` (fraction), `gap`, `behind`, `near`, `ahead`, `shortfall` (the behind stores' gaps added up), `weakest_region`, `weakest_attainment`, `strongest_region`, `strongest_attainment` |
| `attainment.stores` | Table | one row per store, furthest behind first: `store`, `town`, `region`, `latitude`, `longitude`, `size`, `sales`, `target`, `attainment`, `gap`, `recent` (the last three months' attainment), `status` (`Behind`, `Near` or `Ahead`) |
| `attainment.regions` | Table | one row per region, weakest first: `region`, `stores`, `behind`, `sales`, `target`, `attainment`, `gap` |
| `attainment.monthly` | Table | `month` (`YYYY-MM`), `sales`, `target` for the whole chain |

The map's outlines of Great Britain and Ireland are written into
[`site/map.vl.json`](site/map.vl.json) from Natural Earth (see the
library's README). For stores elsewhere, replace that layer's `values` with
outlines of your own region as GeoJSON.

Next steps a chat can offer:

- **Map my own stores:** export each store's latitude and longitude and its
  monthly sales and targets as the two CSV files, and point `load`'s
  `folder` at them.
- **Change the thresholds:** Behind and Ahead are set at 95% and 100% in
  [`attainment/attainment.py`](attainment/attainment.py).
- **Map another region:** swap the outlines in `site/map.vl.json` for your
  country's, from Natural Earth.
