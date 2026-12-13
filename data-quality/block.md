---
mdblocks: 1
kind: composite
ports: {}
card:
  usage:
    - workflow
  title: Data quality
  field: Data processing / Tables / Validation
---

# data-quality

**Can we trust this batch?** Checks a new batch of rows against rules you
write and against a batch you already trust, and answers with one verdict:
**Hold**, **Use with care** or **Ready**. Then each check and the rows that
fail it, missing values per column, and which columns drifted. The
[samples](samples/) are invented orders of Quayside Market, a made-up online
marketplace: October 2026 as the reference and the week of 23 November 2026,
with problems planted in it, as the batch to judge.

```mdb-wire
import load
import profile

load.current -> profile.current
load.reference -> profile.reference
load.rules -> profile.rules
```

## Template guide

The site in [`site/`](site/) reads four outputs of `profile`. To use it on
another workflow, make that workflow produce outputs with these columns and
point `reads:` in `site/site.md`, the page and each `.vl.json` at them.

| Output | Type | Columns |
|---|---|---|
| `profile.summary` | Json | an object: `verdict` (`Hold`, `Use with care` or `Ready`), `rows`, `reference_rows`, `columns`, `checks`, `passed`, `warned`, `failed`, `missing_columns`, `drifted` and `shifted` (lists of column names), `failed_checks` (list of check labels) |
| `profile.checks` | Table | one row per check, worst first: `check` (a label), `column`, `status` (`pass`, `warn` or `fail`), `failing_rows`, `failing_share` (fraction), `example` (a few failing values, as text) |
| `profile.columns` | Table | one row per column: `column`, `type` (`number`, `date` or `text`), `missing` and `missing_reference` (fractions), `distinct`, `min`, `max`, `psi` (null when not measured), `drift` (`stable`, `shift`, `drift` or null) |
| `profile.distributions` | Table | `column`, `bucket` (a label), `order` (the bucket's place), `batch` (`Reference` or `Current`), `share` (fraction) |

Any table can be judged: put [`profile/`](profile/) after the step that
produces it, with a rules file of your own. Without a reference batch,
`reference` can be last week's batch; drop the drift chart if there is none.

Next steps a chat can offer:

- **Check my own table:** write its rules in a `rules.json` like
  [the sample's](samples/rules.json), and wire the table into `profile`.
- **Stop a run on Hold:** add a step after `profile` that fails when
  `summary.verdict` is `Hold`, so nothing downstream uses a bad batch.
- **Keep a history** of each batch's verdict in a dataset, to see quality
  over time.
