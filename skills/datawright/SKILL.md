---
name: datawright
description: "Data engineering and data science on one machine: diff snapshots by key, process only new or changed rows, upsert, dedupe, profile or schema-check a CSV or JSON file, find rows about a topic, pick DuckDB or sqlite over Spark. Load it before hand-writing any of this, or splits, bins, drift, calibration or survival code: dw.py has them. Use on 'what changed since last pull', 'index all my run folders', 'diff old.csv and new.csv by id', 'which rows are about X', 'profile this CSV', 'remove duplicate rows', 'fix inconsistent categories', 'can I trust this column', 'build a small pipeline', 'fit a regression to these values or scores', 'find underpriced items', 'are assessments fair or regressive', 'prediction interval for a price', 'price index from repeat sales', 'is my faster query still right', 'unsmooth appraisal returns', 'days on market', 'churn survival curve', 'default probability from a credit spread', 'why is last month low', 'refresh datawright'. Not for charts (chartwright) or spreadsheet editing."
metadata:
  version: "0.44.0"
---

<!-- harvestwright: ap-pandera https://github.com/unionai-oss/pandera tier - 2026-12-04 -->

# datawright

`DW` below means `python "<this folder>/scripts/dw.py"` (`python3` on macOS and Linux). Python 3.10+, standard library only.

## Step 0: freshness

Read [evergreen.json](evergreen.json). If `contradiction` is set or today is on or after `next_due`, say so in one line, do the task, then refresh ([MAINTENANCE.md](MAINTENANCE.md)). Tool versions change; the rules below do not.

## Step 1: pick the command, read its notes

1. Find the task in the tables below. Do not write this code by hand: splits, bins, drift, calibration, survival and price indexes each have a trap that the command already avoids.
2. Run `DW about NAME` before you first use a command. It prints that command's notes: how to read the output, what it cannot see, what it was measured on. `DW NAME --help` has the options.
3. Exit codes: 0 fine, 1 there is something to look at (a changed row, a broken rule, a flag), 2 wrong input.

## Step 2: keep these rules, with or without a command

- **Profile first.** Run `DW profile FILE` on every input you did not make, and settle each `warn` line before you trust the column. With fewer than 30 values a column or a group is thin: report it as thin, never as a pass or a fail.
- **Keep every pull.** Put the date in the file name, never overwrite, and work only on what `DW diff` calls new or changed. Prove it: the same file twice gives zero changes, and a planted change is found.
- **A query written anew gives the old rows, or it is another query.** Faster, tidier, or moved from pandas to DuckDB or polars: keep the old result, run both on the whole input, and `DW same OLD NEW --key COL` must exit 0. A row count saw 141 of 424 slips.
- **Write by key** (`DW upsert`, `ON CONFLICT (key) DO UPDATE`, `MERGE`). A second run with the same input leaves the table as it was.
- **A model needs real outcomes** (sale prices, rents, conversions). Fitted to another model's estimates (assessor values, Zestimates, scores) it learns that formula again and says nothing about the market. With estimates only, use the ratio to the group median, and say that it measures the distance from the estimator, not value.
- **Score a model on rows it has not seen**, held out by unit, area or date the way it will be used, beside a simple baseline: the majority class, the group median, the last value. Every step that looks at the target runs inside the fold. With the target shuffled the score must fall to chance.
- **Use only what was known at the time.** A field filled in later, a revised figure or a row interpolated between two real ones gives the answer away.
- **Give a range with every number.** "Not shown" is not "no effect". When you scan many groups, correct for chance (`DW groups`).
- **The newest period is not all in yet.** Run `DW late` before you call it low.
- **A surprising number is more often a bug than a finding.** Look for duplicate rows, missing rows, a slipped unit and a changed definition first.
- **When people are judged,** report the error rates per group, test the inputs for a proxy, and never let a language model decide without an audit on matched pairs.

## Look at a file ([references/files.md](references/files.md))

| to | command |
|---|---|
| see rows, blanks, spread and warnings per column | `profile FILE` |
| find rows that hold the sum of other rows, before a SUM counts them twice | `totals FILE` |
| find rows whose columns contradict each other (an end before its start, a total that does not add up) | `rules FILE` |
| hold the next pull to saved expectations | `check NEW --schema S.json` |
| label a change of that schema, and see whether it breaks old files or the programs that read | `schema-diff OLD.json NEW.json --for readers` |
| find gaps, duplicates and stuck values in a time column | `series FILE --time COL` |
| tell a real drop in the newest month from rows still on their way | `late FILE --event COL --arrived COL` |
| keep one row per key | `dedupe FILE --key a,b` |
| fold spellings that differ by case or spaces | `normalize FILE --cols a,b` |
| list names that may be one thing spelled differently | `near FILE --cols name` |
| find facts that contradict each other (one customer, two cities) | `fd FILE --given a --determines c` |
| load a CSV file into DuckDB without losing rows or text | `duck FILE` |

## Compare, join and store pulls ([references/snapshots.md](references/snapshots.md))

| to | command |
|---|---|
| see what changed since the last pull | `diff OLD NEW --key COL` |
| prove that a rewritten query still gives the old rows | `same OLD NEW --key COL` |
| prove that a table built from another adds up to it, or see which past months a new pull moved | `tally A B --by COL --sum COL` |
| know what a join does to the row count | `join LEFT RIGHT --key COL` |
| find the source whose numbers are in another unit | `peers FILE --by a,b --source COL --value COL` |
| insert or update rows in sqlite, and delete when the file is the whole table | `upsert FILE DB --table T --key COL` |
| keep every version of a row, and see what held on a date | `versions add DB PULL... --table T --key COL`, then `versions at`, `versions join`, `versions check` |
| ask questions across many dated runs | `index build DB --root RUNS --key COL`, then `index new`, `history`, `seen` |
| find the rows about a topic | `find FILE --text title,body "a sentence the row might hold"` |

These commands say when a pull looks cut short: check that before you report rows as deleted. The same page says how to match one thing across several sources and how to fill rows in from a service.

**Bulk public snapshots (hundreds of GB of Parquet on S3 or HTTP, such as OpenAlex) are mirrored, not queried remotely,** then cut once into small files on a fast disk. Before you pull, cut or count one, read [references/bulk-snapshots.md](references/bulk-snapshots.md): download and memory limits, what `Allocation failure` means, the bad row that aborts a whole `COPY`, what the records, dates and names really are, rows newer than the dump.

## Fit and judge a model ([references/models.md](references/models.md))

| to | command |
|---|---|
| set test rows aside for good | `split FILE --key id` |
| see the shape of Y over X before a straight line | `bins FILE --x COL --y COL` |
| drop predictors that say the same | `corr FILE` |
| learn which columns say something about one, curves and categories too | `corr FILE --to COL`, all pairs: `--shape` |
| flag inputs the model never saw | `range TRAIN NEW` |
| see whether the inputs moved since | `drift OLD NEW` |
| pick the cut-off of a score by cost | `lift FILE --score COL --label COL` |
| compare two groups (an A/B test, before and after) | `compare FILE --group COL --value COL` |
| find the groups that stand out among many | `groups FILE --group COL --value COL` |
| choose the level for a group median (city, area, block) | `level FILE --value COL --levels a,b,c` |
| put a range around each prediction | `conformal CAL.csv --target COL --pred COL` |
| see which rows of a ranked list are really ahead | `order CAL.csv --new LIST.csv --target COL --pred COL` |
| see who really belongs on a top list of survey or rate figures with a margin of error | `top FILE --value COL --margin COL` |

Read "Before fitting" and "Score a model" on that page before you train anything.

## Prices, values and markets ([references/prices.md](references/prices.md))

| to | command |
|---|---|
| test whether assessments or model values are fair | `ratio FILE --value COL --price COL` |
| make a regressive model less so | `debias-weights TRAIN.csv --price COL` |
| build a price index from homes sold twice | `repeat SALES.csv --id COL --date COL --price COL` |
| build one from sales and one assessment roll | `spar SALES.csv --price COL --value COL --date COL` |
| price attributes, find homes priced low, test for location | `hedonic SALES.csv --target COL --x a,b` |
| undo the smoothing in appraisal returns | `unsmooth FILE --col COL` |

What papers found on price models: [references/paper-notes.md](references/paper-notes.md).

## Dates, waiting times, risk and estimates ([references/time-and-risk.md](references/time-and-risk.md))

| to | command |
|---|---|
| know whether the newest number is out of the ordinary | `usual FILE --time COL --value COL` |
| test whether a count changed at a date | `shift FILE --date COL --event DATE` |
| measure the time to an event when some rows are still open | `survival FILE --time COL --event COL` |
| turn a credit spread into a default probability | `hazard --spread 200 --bps` |
| run a formula over 90% ranges | `sim RANGES.csv --expr "a*b"` |
| score past ranges and probabilities | `calibrate FILE` |
| put an interval on a rate seen a few times | `rate --hits H --misses M` |

## Light tools first

For one machine and data that fits on its disk, use, in order of weight: CSV or JSON with `dw.py`; sqlite; DuckDB (SQL over CSV, Parquet, JSON in place; `duck` first for a CSV); polars (dataframes, lazy queries); delta-rs (`deltalake` package: versioned tables with merge and time travel, no JVM). Spark, Kubernetes or a warehouse only when data or concurrency outgrow one machine; say why if you pick one. Current versions are in [RESEARCH.md](RESEARCH.md); check them before pinning.

## Report

Say what was run, the counts, which checks proved the run (no-change rerun, planted change), which columns or groups were thin, and which `warn` lines you settled and how.

## While working: capture learnings

Corrections, repeated errors, workarounds and environment facts go to [LEARNINGS.md](LEARNINGS.md) at once.

## Maintenance

Evergreen unit: state in [evergreen.json](evergreen.json), findings in [RESEARCH.md](RESEARCH.md), changes in [CHANGELOG.md](CHANGELOG.md), lessons in [LEARNINGS.md](LEARNINGS.md), test runs in [TESTS.md](TESTS.md). How to refresh: [MAINTENANCE.md](MAINTENANCE.md).
