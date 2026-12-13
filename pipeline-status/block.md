---
mdblocks: 1
kind: composite
ports: {}
card:
  usage:
    - workflow
  title: Pipeline status
  field: Data processing / Reports / Dashboards
---

# pipeline-status

**Which pipelines need attention this morning?** Reads a log of nightly
pipeline runs and sorts every pipeline into **Failing**, **Needs a look** or
**Healthy**, with the reason, then shows the last 14 nights at a glance, the
run times that are creeping up and the runs that failed. The
[samples](samples/) are the invented nightly pipelines of Mapleway Grocers,
a made-up grocery chain, up to 12 December 2026.

```mdb-wire
import load
import status

load.pipelines -> status.pipelines
load.runs -> status.runs
```

## Template guide

The site in [`site/`](site/) reads five outputs of `status`. To use it on
another workflow, make that workflow produce outputs with these columns and
point `reads:` in `site/site.md`, the page and each `.vl.json` at them.

| Output | Type | Columns |
|---|---|---|
| `status.summary` | Json | an object: `as_of` and `first_night` (`YYYY-MM-DD`), `nights`, `pipelines`, `failing`, `needs_a_look`, `healthy`, `runs_expected`, `on_time`, `late`, `failed`, `did_not_run`, `retried`, `attention` (list of pipeline names) |
| `status.pipelines` | Table | one row per pipeline, worst first: `pipeline`, `team`, `state` (`Failing`, `Needs a look` or `Healthy`), `reason`, `last_outcome`, `last_finished`, `start` and `deadline` (`HH:MM`), `on_time` (fraction), `usual_minutes`, `last_minutes` |
| `status.nights` | Table | one row per pipeline and night: `pipeline`, `order` (its row in `pipelines`), `night`, `outcome` (`Succeeded`, `Late`, `Failed` or `Did not run`), `attempts`, `minutes`, `finished`, `deadline` |
| `status.runtime` | Table | `pipeline`, `night`, `minutes`, `allowed` (minutes from start to deadline), `share` (`minutes / allowed`) |
| `status.failures` | Table | latest first: `night`, `pipeline`, `team`, `outcome`, `error` |

Your own run log needs one row per run with the columns of
[`samples/runs.csv`](samples/runs.csv); a scheduler's history export
usually has them under other names.

Next steps a chat can offer:

- **Use my scheduler's history:** export the last two weeks of runs, rename
  the columns to match `runs.csv`, and point `load`'s `folder` at it.
- **Change what counts as a problem:** the thresholds (three nights, three
  retries, half again the usual time) are in [`status/status.py`](status/status.py).
- **Post the morning summary:** add a step that writes `summary.attention`
  and each reason to a chat channel.
