# datawright

<!-- harvestwright: ap-pandera https://github.com/unionai-oss/pandera tier - 2026-12-04 -->

![A lamp-lit workshop desk at night: a laptop between two glowing floating tables of rows, changed cells highlighted orange, with a stream of coloured data points flowing from one table to the other](https://raw.githubusercontent.com/m4bwav/datawright/main/.github/images/banner.jpg)

Data engineering and data science that fits on one machine, for AI coding agents.

Agents doing data work tend to make the same mistakes: they rewrite a whole table when ten rows changed, report a median of six values as a finding, fit a model to another model's estimates and call it market value, and reach for Spark to read a 40 MB CSV. datawright is a skill, plus a small standard-library script, that steers them away from those.

## What you get

- **Change data capture.** Compare dated snapshots, process only new or changed rows, and prove it with a no-change rerun and a planted change.
- **Upserts** by key with idempotent reruns instead of table rewrites.
- **Profiling with thin-data flags.** A statistic needs a minimum sample before it counts; thin columns are reported as thin, never as a pass or a fail.
- **Proof after a step.** `same` holds a rewritten query to the rows of the old one, `tally` a summary to the sums of its source, and `rules` names the rows whose columns contradict each other.
- **Late rows.** `late` tells a real drop in the newest month from rows that are still on their way. It gives the share that is in, the count to expect, and every month at the same age.
- **What a number depends on.** `corr FILE --to price` ranks every column by what it says about one, curves and categories included.
- **Model sanity.** A regression needs real outcomes (sales, rents, conversions), not another model's estimates.
- **Estimates from ranges.** `sim` runs a Monte Carlo over 90% ranges and shows the flaw of averages; `calibrate` scores past ranges and probabilities; `rate` gives an interval for a rate seen a few times.
- **Light tools first.** DuckDB, polars, delta-rs, sqlite and CSV before Spark.

## Install

New to this? Start with [Getting started](https://github.com/m4bwav/datawright/wiki/Getting-Started): it walks through installing Python and the plugin, step by step per OS.

```
claude plugin marketplace add m4bwav/datawright
claude plugin install datawright@datawright
```

Google Antigravity: `agy plugin install https://github.com/m4bwav/datawright`.

The script needs [Python 3.10 or later](https://github.com/m4bwav/datawright/wiki/Install-Python) and nothing else. Other agents (Copilot, Codex, Cursor, Gemini CLI) can read `skills/datawright/SKILL.md` and run the script directly.

### As a Python package

Install the same script as the command `dw`, with no dependencies, straight from this repository. It is not on PyPI, so do not install a package of that name from there:

```
pip install git+https://github.com/m4bwav/datawright
dw diff old.csv new.csv --key id
```

From Python: `from datawright_py import dw` and `dw.main(["profile", "data.csv"])`. The package is built from this repository, so its version always matches the plugin's.

## Try it

```
python skills/datawright/scripts/dw.py diff old.csv new.json --key id [--fields price,owner] [--move 0.10] [--json]
python skills/datawright/scripts/dw.py same old-result.csv new-result.csv --key id [--tol 1e-6] [--json]
python skills/datawright/scripts/dw.py rules orders.csv [--schema schema.json]
python skills/datawright/scripts/dw.py tally orders.csv monthly.csv --by date=month --per month --sum amount=revenue [--count n] [--limit 0.01]
python skills/datawright/scripts/dw.py profile data.csv [--min-rows 30] [--schema-out schema.json]
python skills/datawright/scripts/dw.py check new.csv --schema schema.json [--key id] [--json]
python skills/datawright/scripts/dw.py schema-diff schema-1.0.0.json schema-1.1.0.json [--for files|readers|both] [--json]
python skills/datawright/scripts/dw.py upsert new.csv store.db --table items --key id [--delete] [--keep-filled] [--json]
python skills/datawright/scripts/dw.py versions add history.db pulls/items-*.csv --table items --key id [--track price] [--ignore fetched]
python skills/datawright/scripts/dw.py versions join history.db sales.csv --key id --date sold --out joined.csv
python skills/datawright/scripts/dw.py dedupe data.csv --key date,location [--keep first|last|merge] --out clean.csv
python skills/datawright/scripts/dw.py normalize data.csv --cols location --out clean.csv --map-out map.csv [--map map.csv]
python skills/datawright/scripts/dw.py duck export.csv [--header yes|no] [--json]
python skills/datawright/scripts/dw.py near suppliers.csv --cols name[,address] [--min 0.6] --out pairs.csv
python skills/datawright/scripts/dw.py groups sales.csv --group zone --value ratio [--min-rows 30] [--fdr 0.10]
python skills/datawright/scripts/dw.py level sales.csv --value ppsf --levels city,area,block [--key home] [--relative]
python skills/datawright/scripts/dw.py join parcels.csv zones.csv --key zone --expect many-to-one
python skills/datawright/scripts/dw.py peers prices.csv --by model,size --source shop --value price [--far 5]
python skills/datawright/scripts/dw.py usual visits.csv --time month --value visits [--by site]
python skills/datawright/scripts/dw.py shift sales.csv --date sold --event 2022-08-01 [--announced 2021-12-13] [--window 6]
python skills/datawright/scripts/dw.py compare ab.csv --group arm --value spend --key user [--ratio 50:50]
python skills/datawright/scripts/dw.py series readings.csv --time ts [--key sensor]
python skills/datawright/scripts/dw.py totals cases.csv [--value cases] [--by county,sex]
python skills/datawright/scripts/dw.py late deeds.csv --event signed --arrived recorded [--by month] [--enough 0.95]
python skills/datawright/scripts/dw.py corr features.csv [--min 0.9] [--perm 999]
python skills/datawright/scripts/dw.py corr sales.csv --to price     # which columns say something about price, curves and categories too
python skills/datawright/scripts/dw.py bins loans.csv --x black_share --y approved --by loan_type
python skills/datawright/scripts/dw.py find reviews.csv --text title,body "the zipper broke after a few weeks of use"
python skills/datawright/scripts/dw.py order past-sales.csv --new shortlist.csv --target price --pred yhat --relative --key id
python skills/datawright/scripts/dw.py top counties.csv --value rate --low ci_low --high ci_high --size 25 --key county
python skills/datawright/scripts/dw.py range train.csv new.csv [--key id]
python skills/datawright/scripts/dw.py lift scored.csv --score p --label bought [--benefit 10,-2,0,0] [--budget 500]
python skills/datawright/scripts/dw.py drift old.csv new.csv [--cols a,b]
python skills/datawright/scripts/dw.py split data.csv --key id --test 0.2 --out-train train.csv --out-test test.csv
python skills/datawright/scripts/dw.py sim ranges.csv --expr "rent*12*(1-vac)/cap - cost" --over 0
python skills/datawright/scripts/dw.py calibrate past-estimates.csv
python skills/datawright/scripts/dw.py rate --hits 0 --misses 20
python skills/datawright/scripts/dw.py --encoding cp1252 profile export.csv
python skills/datawright/scripts/dw.py about bins
```

`about NAME` prints a command's notes: how to read its output, what it cannot see and what it was measured on. `about` alone lists them all. The same notes are the pages in [skills/datawright/references](skills/datawright/references), one per kind of task.

`diff` exits 0 with no changes, 1 with changes and 2 on bad input, so a pipeline can branch on it; `same` exits 1 when a rewritten query gives other rows than the old one, `tally` when a table does not add up to its source; `check` exits 1 when any schema rule fails (rules between columns such as `start <= end`, which `rules` finds for you; column rules include `pattern`, `required`, and dataset rules `min_rows` and `fresh`); `schema-diff` exits 1 when a schema change is major (`--for readers`: when it can break a program written for the old schema); `late` exits 1 while a finished period is not all in. Numbers compare by value, so `101` and `101.0` are the same.

## Keeping current

The skill is an [evergreen](https://github.com/m4bwav/evergreen-protocol) unit: it re-checks its research (DuckDB, polars, delta-rs releases and practice) on a schedule and records what it learns in `RESEARCH.md` and `LEARNINGS.md`.

More in the [wiki](https://github.com/m4bwav/datawright/wiki).

## Tests

```
python -m unittest discover -s tests
```

## Licence

MIT. Banner made with Z-Image Turbo; prompt, seed and workflow are in [.github/images](.github/images).
