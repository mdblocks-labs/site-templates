# mdBlocks site templates

Dashboard sites to start your own from. Each template is one workflow and
the site that shows its results, with small invented sample data committed
beside it.

| Template | The question its site answers | What it shows |
|---|---|---|
| [KPI overview](kpi-overview/) | How did this month go? | Six headline figures against last month with sparklines, revenue by day, by channel and by month, for an invented coffee roaster. |
| [Customer health](customer-health/) | Which customers might leave? | A health score per account in a beeswarm, a watchlist with the reason for each flag, and what drives the risk, for an invented software company. |
| [Money flow](money-flow/) | Where does the money go? | A Sankey diagram from income to costs and profit, the month-by-month result and the biggest lines, for an invented design studio. |
| [Forecast vs actual](forecast-vs-actual/) | Are we ahead of the forecast? | Weekly sales against the forecast and its 80% range, the year so far, each product and the weeks the forecast missed, for an invented bike shop. |
| [Training report](training-report/) | Is this model good enough? | Loss and accuracy curves, a verdict against a target score, per-class precision and recall, a confusion matrix and sample mistakes, for an invented ticket classifier. |
| [Data quality](data-quality/) | Can we trust this batch? | Rule checks with failing rows, missing values and drift against a trusted batch, and a verdict, for invented marketplace orders. |
| [Pipeline status](pipeline-status/) | Which pipelines need attention? | Each pipeline's state and why, 14 nights at a glance, run times creeping towards their deadline and failed runs, for an invented grocery chain. |
| [Store map](store-map/) | Which stores are behind target, and where? | Every store on a map of Great Britain and Ireland, coloured by how it stands against target and sized by sales, the stores furthest behind, each region and the chain month by month, for an invented garden-centre chain. |

## Try one

You need [mdBlocks](https://mdblocks.com) and [uv](https://docs.astral.sh/uv/).
From the repository root:

```sh
mdb run kpi-overview
mdb ui .
```

`mdb ui .` opens this folder in the mdBlocks app, where each workflow's
site sits beside its diagram. To write a site as a folder of files you can
host anywhere:

```sh
mdb site build kpi-overview -o build/kpi-overview
```

## Make it yours

Each workflow's `block.md` ends with a template guide: the outputs the site
reads, with their columns, and next steps to try, such as using your own
data. The sample data is invented; each `samples/generate.py` writes it
again.

## Map data

The outlines of Great Britain (without Shetland), Ireland and the Isle of Man in
[`store-map/site/map.vl.json`](store-map/site/map.vl.json) are made with
[Natural Earth](https://www.naturalearthdata.com/), which is in the public
domain. They were taken from the 1:50m countries file of
[world-atlas](https://github.com/topojson/world-atlas) 2.0.2 (Natural Earth
4.1.0 as TopoJSON) and simplified to about half a kilometre. world-atlas is
under the ISC licence:

```text
Copyright 2013-2019 Michael Bostock

Permission to use, copy, modify, and/or distribute this software for any purpose
with or without fee is hereby granted, provided that the above copyright notice
and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH
REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND
FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT,
INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS
OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER
TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF
THIS SOFTWARE.
```
