# datawright

An agent plugin for data engineering and data science that fits on one machine.

- **Change data capture**: compare dated snapshots, process only new or changed rows, prove it with a no-change rerun and a planted change.
- **Upserts** by key with idempotent reruns instead of table rewrites.
- **Profiling** with thin-data flags: a statistic needs a minimum sample before it counts.
- **Model sanity**: regressions need real outcomes, not another model's estimates.
- **Light tools first**: DuckDB, polars, delta-rs, sqlite, CSV before Spark.

## CLI

```
python skills/datawright/scripts/dw.py diff old.csv new.json --key id [--fields price,owner] [--move 0.10] [--json]
python skills/datawright/scripts/dw.py profile data.csv [--min-rows 30]
```

Python 3.10+, standard library only. `diff` exits 0 with no changes, 1 with changes, 2 on bad input.

## Tests

```
python -m unittest discover -s tests
```
