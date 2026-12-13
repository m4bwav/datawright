---
name: datawright
description: "Data engineering and data science on one machine: diff snapshots by key, process only new or changed rows, upsert, dedupe by key, fold spelling variants, profile or schema-check a CSV or JSON file, pick DuckDB or sqlite over Spark. Holds the bundled dw.py (diff, profile, check, schema-diff, upsert, dedupe, normalize, series, corr, range, lift, drift, split, sim, calibrate, rate, ratio, conformal, repeat): load it before hand-writing that code. Use on 'what changed since last pull', 'diff old.csv and new.csv by id', 'diff these two exports', 'profile this CSV', 'remove duplicate rows', 'fix inconsistent categories', 'is this column trustworthy', 'build a small pipeline', 'should I use Spark', 'fit a regression or model to assessor values, estimates or scores', 'find underpriced items', 'ratio study', 'are assessments fair or regressive', 'COD PRD PRB', 'prediction interval for a price', 'house price index from repeat sales', 'refresh datawright'. Not for charts (chartwright) or spreadsheet editing."
metadata:
  version: "0.1.0"
---

<!-- harvestwright: ap-pandera https://github.com/unionai-oss/pandera tier - 2026-12-04 -->

# datawright

`DW` below means `python "<this folder>/scripts/dw.py"` (`python3` on macOS and Linux). Python 3.10+, standard library only.

## Step 0: freshness

Read [evergreen.json](evergreen.json). If `contradiction` is set or today is on or after `next_due`, say so in one line, do the task, then refresh ([MAINTENANCE.md](MAINTENANCE.md)). Tool versions change; the rules below do not.

## Step 1: profile before trusting

Run `DW profile FILE [--min-rows 30]` on every input you did not make. It prints rows, nulls, distinct, min/max/median per column and marks columns with fewer non-null values than `--min-rows` as `thin`. A thin column is reported as thin, never as a pass or a fail: a median of six values is not a finding. Under a column, `warn` lines are prompts to look, not failures: placeholder values that mean missing (`-`, `..`, `unknown`, -99), numbers stored as text, spellings that differ only by case or spaces, near-zero variance (top value over 19 times the next; expected for rare 0/1 flags), values beyond 1.5 IQR, a pile-up at the exact max or min (capped or clipped), and skew too strong for a mean at this row count. Settle each before trusting the column; outlier counts on skewed columns include real values. A schema rule `max_null_share` (e.g. 0.05) fails a column whose empty share grows past it.

For a source you will pull again, save its expectations once: `DW profile FILE --schema-out schema.json` writes a draft (type, nullable, unique, min/max, allowed values when 20 or fewer), which you hand-edit (widen ranges, set `min` 0 for prices, set a bound to `null` to drop it). Then `DW check NEW --schema schema.json [--key id] [--json]` tests every rule at once and lists each failing column and rule with its row count and sample keys; exit 1 on any failure. Profile only describes, so a stray category or a negative price passes it unnoticed; check catches them. Thin columns report `thin`, not pass. Further rules: `pattern` (full-match regex) with `max_invalid_share`, `required: false` for a column that may be absent, and under `dataset` a `min_rows` and `fresh: {column, max_age_days}`. Patterns run on Python `re` with no timeout: avoid nested quantifiers like `(a+)+`, which can hang on long values. pandas users who want the heavy version: pandera or great-expectations.

Treat a schema others rely on as a versioned contract: give it a header (`id`, `version`, `status`, `owner`, `description`; check then warns on columns without a `description`), keep each superseded file beside the new one (`schema-1.2.0.json`) rather than overwriting it, and run `DW schema-diff OLD.json NEW.json` before publishing: it labels each change major, minor or patch, suggests the bump and exits 1 on a major one. Scheduled jobs name the exact schema version they check against, so a new version is adopted on purpose.

For a time column: `DW series FILE --time COL [--key id]` lists empty, unparsed, duplicate and out-of-order stamps, the median interval, gaps over twice it, mixed UTC offsets, the integer epoch unit, and long runs of one value (stuck sensor or filled gap); exit 1 on duplicates, unparsed or out-of-order rows. Localize source times, then store UTC; resample deliberately and fill a gap only for a stated reason.

Two fixes for what profile flags, each with a stated policy instead of a silent default. Duplicate keys: `DW dedupe FILE --key a,b [--keep first|last|merge] --out OUT` separates exact repeats (dropped) from conflicting rows (same key, different values) and lists the differing columns per key; `merge` fills the kept row's blanks from later rows and prints every filled cell. Keeping the first row is a choice, so say which one you used; when most keys conflict, the key is wrong, not the data. Spelling variants: `DW normalize FILE --cols a,b --out OUT --map-out map.csv` folds values that differ only by case or whitespace onto the most common spelling (ties never depend on row order) and saves `column,from,to,code`, codes by sorted label. Read the folded list before trusting it: one column can hold two real names that differ only by case (two albums 'Fade' and 'fade'). Edit the map by hand if needed, then rerun with `--map map.csv` on every later pull so codes stay stable; new spellings are folded and named.

Facts stored once per row in a flat export (a product name on every order line, a customer's city on every order) drift apart. `DW fd FILE --given a[,b] --determines c` lists each key with more than one value of `c` (exit 1 when any). `DW fd FILE --scan` lists single-column dependencies that hold with repeated keys: on a few hundred rows some are coincidence, so read them as candidates and confirm each with `--given/--determines` on a larger file. History tables (type 2) are not checked yet: one open row per key and no overlapping valid-from/valid-to periods are the rules.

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

For each input, ask whether it is known at decision time; a field filled in later leaks the answer. Check selective labels: outcomes often exist only for rows an earlier decision approved, so compare the missing-target share split by that decision before trusting any fit (Provost and Fawcett, Data Science for Business; O'Neil, Weapons of Math Destruction). A proxy is a column correlated with a protected group column; dropping one column does not remove a proxy encoded jointly by several, so test the group column against the remaining inputs (Thampi, Interpretable AI). Write a short datasheet for each new dataset: source, who is in and out, how labels were made, known gaps.

## Step 4b: assess honestly

- Say first whether the goal is prediction or cause. For cause, do not control for anything the treatment changes (mediators, later outcomes) or for a common effect of treatment and outcome (a collider); do not drop a predictor only for being correlated with another.
- Report every score beside a baseline: the majority class or the median, and a one-feature model where possible.
- Set test rows aside before exploring, stably: `DW split FILE --key id --test 0.2 [--seed S] --out-train A --out-test B` hashes seed plus key, so new rows never move an old key and repeated keys stay together. Stop tuning once the test score is seen, and give it a 95% interval (Geron, Hands-On Machine Learning).
- Never judge a model on the rows it was fit on. Use 5- or 10-fold cross-validation, report the mean error with its standard error, and take the simplest model within one standard error of the best. Compare models only on the same rows.
- Every step that looks at the target (feature selection, target encoding, tuning, imputation fitted on the data) runs inside each fold, never before the split. When the same key appears in several snapshots, keep all its rows in one fold; for time-ordered data, train on the past and test on the future.
- Leak test: rerun the whole pipeline with the target shuffled. The cross-validated score must fall to chance; if it does not, something leaks.
- More columns than rows: use a regularised model, choose its penalty by inner cross-validation, and report error only from nested cross-validation.
- Missing values in a modelled column: compare rows with and without them before dropping any, never fill with the mean or zero silently, and report how many rows each fit used.
- Flag predictions for inputs outside the range the model was trained on: `DW range TRAIN NEW [--key id]` lists NEW values past TRAIN's min or max and categories TRAIN never had (exit 1).
- Prune near-duplicate predictors with `DW corr FILE [--min 0.9] [--perm 999]`: pairs at |r| >= min with the column a greedy filter drops, and a warning where Pearson and Spearman differ by over 0.1 (curve or outliers). It serves prediction, not cause. Do not bin continuous columns before modelling; binning throws away information.
- Ranked or scored output: `DW lift FILE --score COL --label COL [--benefit TP,FP,FN,TN] [--budget N] [--deploy-rate R]` gives base rate, majority accuracy, AUC, lift by depth and, with costs, the best cut-off and the best within budget. Choose the cut-off from costs, not 0.5; use the class rate expected in use, not a balanced file's (Provost and Fawcett).
- Before reusing a model on a new pull: `DW drift OLD NEW` (PSI per column, new categories, empty share; PSI over 0.2 is a convention, not a test; Thampi, Geron).
- For classifiers, report error rates per group (false positives and false negatives) on held-out rows and name which label is the favourable one.
- Comparing two groups (an A/B split, before/after, two zones): `DW compare FILE --group COL --value COL [--ratio 50:50] [--key unit] [--stat median]`. `--ratio` parts follow the group names in alphabetical order. It first tests the group sizes against the planned split (sample ratio mismatch, p < 0.001) and counts keys found in both groups; either one makes the result untrustworthy (exit 1), so find the cause before reading any difference. Then it gives the difference, a bootstrap 95% interval, a permutation p and Cohen's d (difference in pooled standard deviations: the size, which p is not). A non-significant result is "inconclusive", never "no effect". Fix the smallest difference worth acting on before looking, do not stop the moment p dips under 0.05, and do not pool periods run at different splits.
- A surprising number (a huge lift, a group far from the rest) is more often a bug than a finding: check for duplicate rows, missing rows and a changed definition before writing it up. Top groups on thin counts fall back toward the middle on the next pull.
- Scanning many groups or columns for hits (underpriced zones, unusual parcels): `DW groups FILE --group COL --value COL [--min-rows 30] [--fdr 0.10]`. It tests each group's median against the overall median with an exact sign test, corrects across groups (Benjamini-Hochberg), gives each a bootstrap standard error, never tests thin groups, and prints how many hits chance alone would give at p < 0.05. Report flagged groups with their q-values; a raw ratio past a cut-off is not a finding. The sign test is cautious: in an independent check a 25 percent shift in 60 rows was missed on 3 of 9 seeds, so an unflagged group is "not shown", never "no difference". It also reports rows skipped for a non-numeric value or empty group.

- Assessed or estimated values against real sale prices (an assessor roll, an AVM, your own model): `DW ratio FILE --value AV --price SALE [--by class] [--log-trim]` runs an IAAO ratio study (Standard on Ratio Studies, 2026): median level (0.90-1.10), COD (5-15 for homes; under 5 suggests sales chasing), PRB (within +-0.05) and VEI (within +-10%, 20+ sales) for vertical equity, with the standard's 90% VEI confidence interval (`--conf`); a VEI outside +-10% fails only when the whole interval is outside, with PRD shown but being retired by IAAO. Ratios are trimmed at 1.5 IQR first; say so. Exit 1 on any flag. Negative PRB or VEI means cheap homes are over-assessed relative to dear ones.
- A range around each prediction, not one test score: hold calibration rows out of fitting, then `DW conformal CAL.csv --target price --pred yhat [--new NEW.csv --out OUT.csv] [--relative] [--by tier]` (split conformal; Angelopoulos and Bates, arXiv:2107.07511). Coverage is guaranteed only on average and only for rows like the calibration rows (same period, no drift); `--by` checks each group and exit 1 marks one under target. With a quantile model, pass `--lo Q05 --hi Q95` instead of `--pred` (conformalized quantile regression, arXiv:1905.03222): bands keep their per-row width, so wide where the model is unsure. On a synthetic heteroscedastic test with a too-narrow quantile model, CQR gave narrower bands on average than `--pred` (6.8 vs 8.0) and evened tier coverage (high 74% to 81%, low 100% to 97.5%); widening by a constant cannot fully fix a band that is wrong by a factor, so check `--by`. Use `--relative` for prices: a fixed plus-or-minus band covered 69-78% of high-end homes against 89-91% for the relative band in a synthetic test.
- A market's price trend: `DW repeat SALES.csv --id parcel --date date --price price [--by-period quarter] [--weighted]` builds a repeat-sales index (Bailey-Muth-Nourse; `--weighted` adds Case-Shiller weights that trust long gaps less). Holding the home fixed removes mix shift: on a synthetic market where pricey homes sold late, a median-price index was off by up to 13.5 points, the repeat-sales index by 2.0. Homes improved between sales still bias it up; periods touched by under `--min-pairs` pairs are flagged (exit 1).
- Comparing forecasters or models on a leaderboard (arXiv:2611.31619): report the smallest difference the comparison can detect (at 80% power) next to the gaps between neighbours, count independent sources (datasets, not series) as the sample, correct for the number of pairs compared, state tie-breaks and report tiers (the leader plus every entry not separated from it), and record run settings (history length, aggregation, sampling). A rank gap smaller than that resolution is a tie.

- Model choice for a table of a few thousand to tens of thousands of rows: start with gradient-boosted trees (XGBoost, LightGBM, scikit-learn HistGradientBoosting), not a neural net; on 45 medium tabular benchmarks trees won, because nets are hurt by uninformative columns and smooth over the irregular jumps tabular targets have (Grinsztajn et al., arXiv:2207.08815).
- Point in time: train each row only on what was public at its decision date. Use the date a value became available, not the date it describes; keep the first-published figure, not a later revision (macro data, assessments, listings are revised); and an LLM asked about a past date may already know the outcome (Wu and Yang, arXiv:2612.13003, survey).

## Step 4c: estimates from ranges

- Bounds before a point estimate: write each unknown as a 90% range (lo, hi) first, so the first number said does not anchor the rest.
- `DW sim RANGES.csv --expr "rent*12*(1-vac)/cap - cost" [--over 0] [--seed S]` runs a Monte Carlo over those ranges (lognormal, normal, uniform, beta, binary) and prints percentiles, P(result > X) and the formula at input means beside the simulated mean: a gap there is the flaw of averages. Exit 1 when a second seed moves the tails past `--tol`; raise `--n`.
- `DW calibrate FILE` scores past estimates: lo,hi,actual rows give the hit rate against 90% with an exact binomial p; p,outcome rows give the Brier score. Fix overconfidence before trusting anyone's ranges.
- `DW rate --hits H --misses M [--prior-lo L --prior-hi U]` gives a beta interval for a rate seen only a few times, instead of calling it thin.
- Value of information before more data: name the decision, estimate chance of being wrong times the cost of being wrong, and stop collecting once a lookup costs more than that (Hubbard and Seiersen; book rule, unverified).

## Step 5: light tools first

For one machine and data that fits on its disk, use, in order of weight: CSV or JSON with `dw.py`; sqlite; DuckDB (SQL over CSV, Parquet, JSON in place); polars (dataframes, lazy queries); delta-rs (`deltalake` package: versioned tables with merge and time travel, no JVM). Spark, Kubernetes or a warehouse only when data or concurrency outgrow one machine; say why if you pick one. Current versions are in [RESEARCH.md](RESEARCH.md); check them before pinning.

## Report

Say what was run, the counts, which checks proved the run (no-change rerun, planted change), which columns or groups were thin, and which `warn` lines you settled and how.

## While working: capture learnings

Corrections, repeated errors, workarounds and environment facts go to [LEARNINGS.md](LEARNINGS.md) at once.
