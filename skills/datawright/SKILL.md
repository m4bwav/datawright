---
name: datawright
description: "Data engineering and data science on one machine: compare dated snapshots of a table and process only new or changed rows (change data capture), upsert instead of rewriting, profile a CSV or JSON file before trusting it, refuse to judge thin samples, and pick light local tools (DuckDB, polars, delta-rs, sqlite, CSV) over cluster stacks. Load it before comparing two CSV or JSON files by a key, profiling a file, or loading rows into sqlite: it holds the bundled dw.py's path and flags (diff, profile, check, upsert), so do not hand-write that code. Use on 'what changed since last pull', 'diff old.csv and new.csv by id', 'diff these two exports', 'only process new rows', 'profile this CSV', 'validate this file against a schema', 'is this column trustworthy', 'build a small pipeline', 'should I use Spark', 'fit a regression or model to assessor values, estimates or scores', 'find underpriced items', 'refresh datawright'. Not for charts (chartwright) or spreadsheet editing."
metadata:
  version: "0.1.0"
---

<!-- harvestwright: ap-pandera https://github.com/unionai-oss/pandera tier - 2026-12-04 -->

# datawright

`DW` below means `python "<this folder>/scripts/dw.py"` (`python3` on macOS and Linux). Python 3.10+, standard library only.

## Step 0: freshness

Read [evergreen.json](evergreen.json). If `contradiction` is set or today is on or after `next_due`, say so in one line, do the task, then refresh ([MAINTENANCE.md](MAINTENANCE.md)). Tool versions change; the rules below do not.

## Step 1: profile before trusting

Run `DW profile FILE [--min-rows 30]` on every input you did not make. It prints rows, nulls, distinct, min/max/median per column and marks columns with fewer non-null values than `--min-rows` as `thin`. A thin column is reported as thin, never as a pass or a fail: a median of six values is not a finding.

For a source you will pull again, save its expectations once: `DW profile FILE --schema-out schema.json` writes a draft (type, nullable, unique, min/max, allowed values when 20 or fewer), which you hand-edit (widen ranges, set `min` 0 for prices, set a bound to `null` to drop it). Then `DW check NEW --schema schema.json [--key id] [--json]` tests every rule at once and lists each failing column and rule with its row count and sample keys; exit 1 on any failure. Profile only describes, so a stray category or a negative price passes it unnoticed; check catches them. Thin columns report `thin`, not pass. pandas users who want the heavy version: pandera or great-expectations.

## Step 2: change data capture between snapshots

When a source is pulled repeatedly (a county export, an API dump, a scrape):

1. Keep every snapshot, dated in the file name (`parcels-2026-12-04.csv`). Never overwrite the previous one.
2. Pick the key and the fields that matter. Cosmetic columns (fetch time, row order, formatting) stay out of the fingerprint or every run shows false changes.
3. `DW diff OLD NEW --key COL [--fields a,b] [--move 0.10] [--json]`. It fingerprints key plus fields, anti-joins, and reports new, dropped, changed and unchanged rows plus per-field appeared, gone and changed counts. `--move 0.10` ignores numeric wiggles under 10 percent. Exit 1 means changes, 0 none, 2 input error.
4. Process only the new and changed rows downstream.
5. Prove it before relying on it: a rerun of the same snapshot must report zero changes (numbers like `101` and `101.0` compare equal), and a planted change in a copy must be found. Report both results.

When the same thing arrives from several sources (one property on three listing sites, one parcel in two county exports), no key or hash of text fields will match: every source writes its own title, address line and even price basis. Match in two tiers: an exact hash for the same source re-sending a row, then a fingerprint of physical attributes that survive the trip (size within a tolerance, room or unit count, location), compared only within blocks keyed on those attributes. Text and price may support a match, never refuse one. When the kept record is removed (sold, delisted), let its hidden duplicates back in.

When enriching rows from an outside service (geocoding, an API per row): keep values a source already gave (its coordinates beat a geocode of its address text), take a coordinate pair both or neither, store a miss with its date and retry it later rather than caching it forever, and pace requests one queue per host with a capped `Retry-After` wait.

Before joining two tables, run `DW join LEFT RIGHT --key COL [--expect many-to-one]`. It prints duplicate and empty keys per side, keys on one side only, and the inner and left join row counts, so a lookup table with a repeated key cannot silently multiply rows. A file that is not UTF-8 (many Windows exports are cp1252): put `--encoding cp1252` before the command name; the error names the byte offset.

## Step 3: upsert, do not rewrite

Write changes into the stored table by key (`INSERT ... ON CONFLICT (key) DO UPDATE` in sqlite or DuckDB, `MERGE` in delta-rs or DuckDB). A rerun with the same input must leave the table identical: idempotent. For CSV or JSON into sqlite, `DW upsert FILE DB --table T --key COL` does it: it creates the table, adds new columns, refuses duplicate or empty keys, and reports inserted / updated / unchanged (a rerun shows 0 / 0 / all). Rewriting the whole table each run hides deletes, loses history and costs the most.

## Step 4: models need real outcomes

A regression or hedonic model learns whatever its target is. Fit it to another model's estimates (assessor values, Zestimates, scores) and it relearns that formula, with no market signal. Before fitting, ask what the target is: real outcomes (sale prices, rents, conversions) or estimates. With estimates only, use a simple robust baseline instead, such as the ratio to the group median (neighbourhood, zone, size band), and say that it measures deviation from the estimator, not value. Apply Step 1's minimum sample to every group.

## Step 4b: assess honestly

- Say first whether the goal is prediction or cause. For cause, do not control for anything the treatment changes (mediators, later outcomes) or for a common effect of treatment and outcome (a collider); do not drop a predictor only for being correlated with another.
- Never judge a model on the rows it was fit on. Use 5- or 10-fold cross-validation, report the mean error with its standard error, and take the simplest model within one standard error of the best. Compare models only on the same rows.
- Every step that looks at the target (feature selection, target encoding, tuning, imputation fitted on the data) runs inside each fold, never before the split. When the same key appears in several snapshots, keep all its rows in one fold; for time-ordered data, train on the past and test on the future.
- Leak test: rerun the whole pipeline with the target shuffled. The cross-validated score must fall to chance; if it does not, something leaks.
- More columns than rows: use a regularised model, choose its penalty by inner cross-validation, and report error only from nested cross-validation.
- Missing values in a modelled column: compare rows with and without them before dropping any, never fill with the mean or zero silently, and report how many rows each fit used.
- Flag predictions for inputs outside the range the model was trained on.
- Scanning many groups or columns for hits (underpriced zones, unusual parcels): `DW groups FILE --group COL --value COL [--min-rows 30] [--fdr 0.10]`. It tests each group's median against the overall median with an exact sign test, corrects across groups (Benjamini-Hochberg), gives each a bootstrap standard error, never tests thin groups, and prints how many hits chance alone would give at p < 0.05. Report flagged groups with their q-values; a raw ratio past a cut-off is not a finding. The sign test is cautious: in an independent check a 25 percent shift in 60 rows was missed on 3 of 9 seeds, so an unflagged group is "not shown", never "no difference". It also reports rows skipped for a non-numeric value or empty group.

## Step 5: light tools first

For one machine and data that fits on its disk, use, in order of weight: CSV or JSON with `dw.py`; sqlite; DuckDB (SQL over CSV, Parquet, JSON in place); polars (dataframes, lazy queries); delta-rs (`deltalake` package: versioned tables with merge and time travel, no JVM). Spark, Kubernetes or a warehouse only when data or concurrency outgrow one machine; say why if you pick one. Current versions are in [RESEARCH.md](RESEARCH.md); check them before pinning.

## Report

Say what was run, the counts, which checks proved the run (no-change rerun, planted change), and which columns or groups were thin.

## While working: capture learnings

Corrections, repeated errors, workarounds and environment facts go to [LEARNINGS.md](LEARNINGS.md) at once.
