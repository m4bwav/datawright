# Fit and judge a model

What to settle before a fit, how to score one honestly, and how to compare groups. `DW` is `python "<the skill's folder>/scripts/dw.py"`; `DW about NAME` prints one section of this page.

Contents: [Before fitting](#before-fitting) · [Score a model](#score-a-model) · [split](#split) · [corr](#corr) · [bins](#bins) · [range](#range) · [drift](#drift) · [lift](#lift) · [compare](#compare) · [groups](#groups) · [level](#level) · [conformal](#conformal) · [order](#order) · [top](#top)

## Before fitting

A regression or hedonic model learns whatever its target is. Fit it to another model's estimates (assessor values, Zestimates, scores) and it relearns that formula, with no market signal.

Before fitting, ask what the target is: real outcomes (sale prices, rents, conversions) or estimates.

With estimates only, use a simple robust baseline instead, such as the ratio to the group median (neighbourhood, zone, size band), and say that it measures deviation from the estimator, not value. Apply the minimum sample of 30 rows to every group.

For each input, ask whether it is known at decision time; a field filled in later leaks the answer.

Check selective labels: outcomes often exist only for rows an earlier decision approved, so compare the missing-target share split by that decision before trusting any fit (Provost and Fawcett, Data Science for Business; O'Neil, Weapons of Math Destruction).

A proxy is a column correlated with a protected group column; dropping one column does not remove a proxy encoded jointly by several, so test the group column against the remaining inputs (Thampi, Interpretable AI).

Write a short datasheet for each new dataset: source, who is in and out, how labels were made, known gaps.

- Say first whether the goal is prediction or cause. For cause, do not control for anything the treatment changes (mediators, later outcomes) or for a common effect of treatment and outcome (a collider); do not drop a predictor only for being correlated with another.
- Point in time: train each row only on what was public at its decision date. Use the date a value became available, not the date it describes; keep the first-published figure, not a later revision (macro data, assessments, listings are revised); and an LLM asked about a past date may already know the outcome (Wu and Yang, arXiv:2612.13003, survey).
- Filled-in rows know the future: a yearly figure spread over months by a straight line (or a forecast appended to history) was drawn with the next real point in hand. Repeating the last step explains 0.84 of the step variance on random walks filled that way, and nothing (-0.99) on the same walks as measured. Train and score only on rows someone observed, or carry the last known value forward; long runs of equal steps or equal growth are the sign.
- Missing values in a modelled column: compare rows with and without them before dropping any, never fill with the mean or zero silently, and report how many rows each fit used.
- Model choice for a table of a few thousand to tens of thousands of rows: start with gradient-boosted trees (XGBoost, LightGBM, scikit-learn HistGradientBoosting), not a neural net; on 45 medium tabular benchmarks trees won, because nets are hurt by uninformative columns and smooth over the irregular jumps tabular targets have (Grinsztajn et al., arXiv:2207.08815).

Trees and other models that average known prices cannot carry a trend past the last sale they saw. On eight places in a time-ordered test, boosted trees with the sale date as a column missed by 7.7 to 28.1% and priced one town 18% too low; with the trend of a straight-line fit taken out of the log prices first and added back after, the miss fell in seven of the eight (that town: 20.6 to 13.5%).

## Score a model

- Report every score beside a baseline: the majority class or the median, and a one-feature model where possible.
- Never judge a model on the rows it was fit on. Use 5- or 10-fold cross-validation, report the mean error with its standard error, and take the simplest model within one standard error of the best. Compare models only on the same rows.
- Every step that looks at the target (feature selection, target encoding, tuning, imputation fitted on the data) runs inside each fold, never before the split. When the same key appears in several snapshots, keep all its rows in one fold; for time-ordered data, train on the past and test on the future.
- Leak test: rerun the whole pipeline with the target shuffled. The cross-validated score must fall to chance; if it does not, something leaks.
- More columns than rows: use a regularised model, choose its penalty by inner cross-validation, and report error only from nested cross-validation.
- Listings and other reposted records: key the split on the unit (address, or rounded lat/lon plus beds and size), not the post id, because a repost of the same unit gets a new id and leaks across a random split. Remove reposts first with `DW dedupe` on that key. Report a location-only baseline (nearest neighbours or kriging on lat/lon) beside the full model, and for text features an ablation: text alone, structured alone, both. In Atlanta Craigslist rents, text alone gave RMSE 288 and text plus location and size 228 (Zhou et al., ISPRS IJGI 2019, doi 10.3390/ijgi8080349).
- Forecasting change over time (land value, gentrification): train on earlier years, test on later ones, and beat a persistence baseline (last change carried forward) before claiming skill; a transformer on Fulton County assessor parcels was judged that way (Forecasting Atlanta Gentrification with Transformers, thesis 2022). Assessed land value is an estimate, so label gentrification from it only with the caveat above.
- For classifiers, report error rates per group (false positives and false negatives) on held-out rows and name which label is the favourable one.
- A fit on averages of groups or bins says little about single rows. Distance from the centre explained 74% of the density of rings 1 km wide (middle one of 40 US metros) and 22% of the differences between single tracts. Give the share on the rows beside it.
- A surprising number (a huge lift, a group far from the rest) is more often a bug than a finding: check for duplicate rows, missing rows and a changed definition before writing it up. Top groups on thin counts fall back toward the middle on the next pull.
- Which inputs a price model leans on: permutation importance on held-out rows (scikit-learn `permutation_importance`) or SHAP values from the tree model; correlated inputs split credit between them, so drop or group them before reading the ranking (PLOS One 2025, LightGBM + SAR + SHAP AVM comparison). Where it misprices: put the absolute ratio error in a column and run `DW groups` over the candidate segments (Antipov and Pokryshevskaya 2012 used a tree on the error for this).
- Comparing forecasters or models on a leaderboard (arXiv:2611.31619): report the smallest difference the comparison can detect (at 80% power) next to the gaps between neighbours, count independent sources (datasets, not series) as the sample, correct for the number of pairs compared, state tie-breaks and report tiers (the leader plus every entry not separated from it), and record run settings (history length, aggregation, sampling). A rank gap smaller than that resolution is a tie.

## split

Set test rows aside before exploring, stably: `DW split FILE --key id --test 0.2 [--seed S] --out-train A --out-test B` hashes seed plus key, so new rows never move an old key and repeated keys stay together. Stop tuning once the test score is seen, and give it a 95% interval (Geron, Hands-On Machine Learning).

## corr

Prune near-duplicate predictors with `DW corr FILE [--min 0.9] [--perm 999]`: pairs at |r| >= min with the column a greedy filter drops, and a warning where Pearson and Spearman differ by over 0.1 (curve or outliers). It serves prediction, not cause. Do not bin continuous columns before modelling; binning throws away information.

Pearson and Spearman miss a curve that turns (deaths over the months of a year) and every column that holds words. Two options look for those:

- `DW corr FILE --to price` ranks every column, categories too, by the share of the order of price that it explains alone. It names the columns that say nothing. Start here when you ask what a number depends on.
- `DW corr FILE --shape` lists the pairs of a table that the plain command does not show: curves, a category that goes with a number, two categories. Tables of codes give long lists, since a name and its code go together; name the columns with `--cols`.

Both cut the numbers into 3 to 8 bins with equal counts, test the shared information of the bins against chance (chi-square, on the smaller of G and Pearson's X2) and correct for the number of pairs. At least 60 rows; of more than 5,000 a sample is used. Look at the pair with `DW bins` before you believe it.

- A share says what a column explains alone. Two columns that say the same both stand high, and neither need be a cause.
- `*` marks two columns that both drift down the file, or a category that comes in blocks beside a number that drifts, as rows in the order of time or place do. Of 600 pairs of random walks that know nothing of each other 259 were called related, and all 259 had the mark. Compare the changes from row to row there.
- With 60 rows only plain shapes show: a U was found in 46 of 89 tables, in 83 with 200 rows. A curve that rises, falls and rises again needs 1,000 rows and more (41 of 89).

## bins

Before fitting a straight-line term, look at the shape: `DW bins FILE --x COL --y COL [--bins 10] [--by COL]` gives the mean (or the rate, for a 0/1 target) per quantile bin of X with 95% intervals beside the overall slope, and exits 1 when bins clearly run against that slope (a rise then fall).

In 1994 Atlanta lending, FHA loans rose and conventional loans fell as a tract's Black share grew, then both trends reversed past a threshold; a linear term reports one averaged slope (Non-linearity in race and FHA mortgage lending, Managerial Finance 2000, doi 10.1108/03074350010766503).

Use `--by` for each loan type or county. It is a diagnostic: model the shape with splines or trees, do not feed the bins in.

## range

Flag predictions for inputs outside the range the model was trained on: `DW range TRAIN NEW [--key id]` lists NEW values past TRAIN's min or max and categories TRAIN never had (exit 1).

## drift

Before reusing a model on a new pull: `DW drift OLD NEW` (PSI per column, new categories, empty share; PSI over 0.2 is a convention, not a test; Thampi, Geron).

A column can keep its name and change its meaning: sales, then sales less returns. No warning is no proof that it did not. On 78 public columns `drift` spoke for 47 when every value lost 0 to 40%, and for 29 when a third of the rows lost half. Ask the source for the definition of the column and since when it holds.

## lift

Ranked or scored output: `DW lift FILE --score COL --label COL [--benefit TP,FP,FN,TN] [--budget N] [--deploy-rate R]` gives base rate, majority accuracy, AUC, lift by depth and, with costs, the best cut-off and the best within budget. Choose the cut-off from costs, not 0.5; use the class rate expected in use, not a balanced file's (Provost and Fawcett).

## compare

Comparing two groups (an A/B split, before/after, two zones): `DW compare FILE --group COL --value COL [--ratio 50:50] [--key unit] [--stat median]`. `--ratio` parts follow the group names in alphabetical order.

It first tests the group sizes against the planned split (sample ratio mismatch, p < 0.001) and counts keys found in both groups; either one makes the result untrustworthy (exit 1), so find the cause before reading any difference.

Then it gives the difference, a bootstrap 95% interval, a permutation p and Cohen's d (difference in pooled standard deviations: the size, which p is not). A non-significant result is "inconclusive", never "no effect".

Fix the smallest difference worth acting on before looking, do not stop the moment p dips under 0.05, and do not pool periods run at different splits.

## groups

Scanning many groups or columns for hits (underpriced zones, unusual parcels): `DW groups FILE --group COL --value COL [--min-rows 30] [--fdr 0.10]`. It tests each group's median against the overall median with an exact sign test, corrects across groups (Benjamini-Hochberg), gives each a bootstrap standard error, never tests thin groups, and prints how many hits chance alone would give at p < 0.05.

Report flagged groups with their q-values; a raw ratio past a cut-off is not a finding.

The sign test is cautious: in an independent check a 25 percent shift in 60 rows was missed on 3 of 9 seeds, so an unflagged group is "not shown", never "no difference". It also reports rows skipped for a non-numeric value or empty group.

## level

A group median to compare rows with (a price against its neighbourhood, a duration against its kind of job), when the groups nest: `DW level FILE --value COL --levels city,area,block [--key unit] [--relative] [--out OUT.csv]` before picking the level. It predicts every row from the others with the median at each level, with the finest group of `--min-rows` (30) or more, and with a blend in which a group of n rows weighs n/(n+k), then names the broadest level that misses at most 2% more than the best and by no more than a standard error, or the blend when that is clearly better.

Thirty rows is a rule for calling one group different, not for choosing a level: on 29,536 Cook County home sales it missed by 40.7% on average, the neighbourhood median by 36.5%, the block median by 40.8%.

`--relative` for prices, rents and durations (a miss is then exp of the mean absolute log error, minus 1); `--key` for a unit that appears more than once; read the `!` lines. `--out` adds what the advice expects for each row, from other rows only. It knows nothing of size or date, so give it a value per square foot or per unit, and one period.

The same holds for a model: fit it per area, per region and on everything, and compare on the same held-out rows (Krämer et al. 2023, 1.2 million German homes: the best training level differed by method).

## conformal

A range around each prediction, not one test score: hold calibration rows out of fitting, then `DW conformal CAL.csv --target price --pred yhat [--new NEW.csv --out OUT.csv] [--relative] [--by tier]` (split conformal; Angelopoulos and Bates, arXiv:2107.07511). Coverage is guaranteed only on average and only for rows like the calibration rows (same period, no drift); `--by` checks each group and exit 1 marks one under target.

With a quantile model, pass `--lo Q05 --hi Q95` instead of `--pred` (conformalized quantile regression, arXiv:1905.03222): bands keep their per-row width, so wide where the model is unsure. On a synthetic heteroscedastic test with a too-narrow quantile model, CQR gave narrower bands on average than `--pred` (6.8 vs 8.0) and evened tier coverage (high 74% to 81%, low 100% to 97.5%); widening by a constant cannot fully fix a band that is wrong by a factor, so check `--by`.

Coverage that differs by area: add `--lat lat --lon lon [--bandwidth 2]` (km) to weight calibration rows by distance (spatially weighted conformal, arXiv:2312.06531): on a held-out synthetic city where one side's prices were noisier, area coverage went from 75.6/97.0/100% to 88.9/90.4/91.5%; rows with fewer than 1/alpha effective neighbours are flagged.

When neighbours miss the same way, add `--near [30]` to `--lat`, `--lon` and `--pred` instead: each prediction is moved by the median error of its nearest calibration rows (`moved` in `--out`) and its range follows how much they disagree. The idea is Sen and Saha's (arXiv:2610.10168), who fit a covariance; the median did as well on house prices, and was 2 to 4% behind their way on the yearly PM2.5 and ozone of 839 and 1,169 stations. Take `--near 10` for such a smooth field; the interval score fell by 17 and 33% there.

Tried on twelve cases of sold homes chosen afterwards (six places, a model without location and boosted trees with it, 80% ranges): the interval score fell in 11, by 11% on average, and the worst twelfth of a town was covered 12 points better. The gain is small where the model knows the place well (mostly 2 to 7%). It does not cure a moving market (60% held where prices had run on, 45% before), and `--bandwidth 2` gave lone homes endless ranges. The two printed lines, the average half-width and the usual miss with and without, say whether it is worth it on your rows.

A warning names a value that many calibration rows share and that is far off for all of them: 82 houses sold in one deal, each recorded at the 10.5 million of the whole, spoiled the ranges of a city. Take such rows out before the fit too.

Prices that move, or segments that miss: add `--per-group --date sale_date --feedback 0.1` (for prices with `--relative`). Each `--by` group then gets its own width, recalibrated every month on its latest `--window` rows that were known by then (all rows of the oldest date in it count, so a month-dated file uses whole months; `--lag` days old, 60 by default; rows of `--new` count once their target is known), and a group that keeps missing is widened (Vochozka and Vrbka 2026, doi 10.2139/ssrn.7460013).

On Cook County IL sales of 2021-24 against the 2019 assessment, all with `--relative`, bands meant to hold 90% held 85.7% overall and 63.7% of the cheapest fifth with one fixed width, 89.2% and at least 88.6% in every fifth this way; the interval score fell by 16%. `--per-group` alone does not survive a moving market (80.9%). Group by predicted price, never by the sale price, which is unknown when the band is needed. The worst month is printed: after a price shock it stays under target until the new sales are published.

Use `--relative` for prices: a fixed plus-or-minus band covered 69-78% of high-end homes against 89-91% for the relative band in a synthetic test.

Clustered data (sales grouped by subdivision, tract or building): split train and calibration by whole clusters, never by row, or bands are too narrow for unseen clusters; for a region with no training sales no outside data gives a guarantee: hand-check a simple random audit of 10-100 homes there and calibrate on those (GeoUniCP, arXiv:2612.12519).

An LLM or agent value always gets a conformal band from real sales: agent committees gave intervals about 30% too narrow and overvalued on 631,866 Quebec sales (Boucher 2026, Zenodo 23933434).

## order

Which homes, bids or sites of a ranked list are really ahead: `DW order CAL.csv --new LIST.csv --target price --pred yhat [--wrong 0.2] [--relative] [--key id] [--out OUT.csv]`. `CAL.csv` holds rows the model never saw, with the real value. All pairs among those whose prediction lies in the range of the list show how often the one predicted higher was in fact lower, by lead. A pair of the list is settled when its lead is one at which that happens in at most `--wrong` of the cases; each row gets the ranks it could have (`rank_best` to `rank_worst`) and the chance that it is ahead of the next. Exit 1 when no pair is settled: then the order says nothing, and price, a visit or a coin decides.

Do not compare ranges instead. Two 80% ranges that do not overlap are a much harder test than two rows in the right order: on lists of 20 homes from five places that left 82% of the pairs open, against 53% here, with 10% of the settled ones the wrong way round. The top 20 of 400 settled 32%, 20 rows from the middle none. The real rank lay inside the printed ranks for 86% of the homes.

The method follows Conformal ordering (arXiv:2610.40340) but for one thing. The paper holds the share of wrong pairs over all it settles; far pairs are so safe that the close ones it lets through were wrong in 21 to 39% of cases. Here every lead has to pass by itself; the closest tenth of the settled pairs was wrong in 18%, in 22% on top-20 lists. In single cases it was 40% (one model without location), so leave some slack.

It needs calibration rows like the list: 200 or more, from the same months, and `--relative` for prices. A list picked by something else than the prediction (only homes a seller cut in price) breaks it. `--wrong` is per pair: across 190 pairs some will be wrong.

## top

Who belongs on a list of the highest (or `--lowest`) rates, scores or medians when each is an estimate with a published error: `DW top FILE --value rate --se se` (or `--margin moe`, or `--low ci_low --high ci_high`) `[--level 90] [--size 25] [--key county] [--out OUT.csv]`. `--size` is a share or a number of rows. `--level` is what the margin or interval was printed at: 95 by default, but the American Community Survey prints 90. `order` needs past rows with the real value; this needs only the error.

When you work out the margin of a share yourself (people in poverty over people counted), divide the margin of the count by the base. The survey handbook also subtracts the margin of the base, and in some small areas nearly nothing is left: one tract got 2.6 points where the Census Bureau's replicate estimates give 12.3. Over 9,583 tracts of Georgia and Texas (2020-2024) the handbook's margin was under half the true one in 0.4% of tracts, the plain division never, and its median was 1.02 times the truth.

The top of such a list fills up with the rows known least, because they swing most. Each estimate is pulled to the mean by its own error, and `chance` says how likely the row is among the real top `--size`. Of the 50 US counties with the most low-weight births it left about 30, with 5% for the one in first place; seven years later 10 of the 16 rows it had at 80% or more were still on the list, and 5 of the 17 under 50%. Say how many of a list hold ("about 30 of the 50"), and name rows at 80% or more. The order stays that of the estimate: picking the same number by chance gave no better list.

Tested against the later value of the same places, on 17 lists of US counties and census tracts (survey years that do not overlap), a third and a tenth of each, highest and lowest: listed rows at 50% or more were on the later list in 64 to 76% of cases, those under 50% in 34 to 47%. The mean chance read 9 to 17 points above the share that was still there: places change in five to eight years, and the later figure has an error too. So it says who is on the list now, not who stays.

It assumes one bell curve of real values. Where the highest values also carry the largest errors, the command says so: small rural counties do have more fatal crashes and child deaths, and there rows under 50% stayed on the list as often as the others or more often. Do not use the chances then. Two kinds in one file (pitchers among batters) break it too: run them apart. Exit 1 means that the values differ no more than their errors would make them, and the list says nothing.
