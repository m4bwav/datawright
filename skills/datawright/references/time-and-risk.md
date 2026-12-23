# Dates, waiting times, risk and estimates

Counts around a date, time until something happens, and numbers that start as a range. `DW` is `python "<the skill's folder>/scripts/dw.py"`; `DW about NAME` prints one section of this page.

Contents: [shift](#shift) · [survival](#survival) · [hazard](#hazard) · [sim](#sim) · [calibrate](#calibrate) · [rate](#rate) · [Is more data worth it](#is-more-data-worth-it)

## shift

Did the number of rows change at a date (sales after a rule, visits after a launch, crashes after a release): `DW shift FILE --date sold --event 2022-08-01 [--announced 2021-12-13] [--window 6] [--from DATE --until DATE] [--count N]` sets the months after the event against the same season a year before, then asks how often that ratio swung as far at every earlier date.

Do not run `compare` on monthly counts for this: with no change at all it called 26 to 55% of months a change in three public series, because season and slow swings look like an effect. `shift` flagged 0 to 25% of the same months, real breaks such as 2008 and 2020 among them, and still caught a planted 30% drop in 26 to 100%. "No change shown" is therefore no proof.

Give `--announced` when people knew beforehand, so the rush before the deadline is not the yardstick, and `--from` when early dates are bad or sparse. The first and newest month are left out unless `--from` or `--until` says they are whole.

A month to compare that has no row, an unreadable total or the same row twice stops the run; `--as-is` says the file is right. A `! check the file` line names months, compared or earlier, whose rows look unlike the others: look at them before quoting the verdict.

It names a change, never its cause: run it again on a group the event could not touch. Pick the source by who moves first (Hahn, Omerovic and Waltl 2026, Austrian homes): new listings show sellers at once, deeds are the full count of deals but come late, so listings alone miss a rule that hits buyers.

## survival

Time-to-event rows (days on market, months to sale or default, churn) where some rows have not happened yet are censored: the median of the finished rows alone is biased low. `DW survival FILE --time days --event sold [--group col] [--curve]` gives the Kaplan-Meier (1958) median with a Brookmeyer-Crowley CI from Greenwood log-log bands, and a log-rank test when `--group` has two values.

Held-out synthetic exponential times (true median 27.7, 30% censored): KM 23.8 (CI 20.3 to 27.3), events-only 16.6; CI coverage over 300 seeds 94.7%.

For covariates (price cut, size) a Cox (1972) model is the next step; not built, use lifelines if installed.

## hazard

A credit spread (loan, bond, CMBS tranche) implies a hazard: `DW hazard --spread 200 --bps --recovery 0.4 --years 1,3,5` gives lambda = s/(1-R) and P(event by T) = 1-exp(-lambda T); 200 bp at R 0.40 is lambda 0.0333 and 15.35% over 5 years. It is risk-neutral (the spread also prices liquidity and risk premia), so it overstates the real-world rate; use it to compare or rank, and `survival` when you have observed outcomes.

## sim

Bounds before a point estimate: write each unknown as a 90% range (lo, hi) first, so the first number said does not anchor the rest.

`DW sim RANGES.csv --expr "rent*12*(1-vac)/cap - cost" [--over 0] [--seed S]` runs a Monte Carlo over those ranges (lognormal, normal, uniform, beta, binary) and prints percentiles, P(result > X) and the formula at input means beside the simulated mean: a gap there is the flaw of averages. Exit 1 when a second seed moves the tails past `--tol`; raise `--n`.

## calibrate

`DW calibrate FILE` scores past estimates: lo,hi,actual rows give the hit rate against 90% with an exact binomial p; p,outcome rows give the Brier score. Fix overconfidence before trusting anyone's ranges.

## rate

`DW rate --hits H --misses M [--prior-lo L --prior-hi U]` gives a beta interval for a rate seen only a few times, instead of calling it thin.

## Is more data worth it

Value of information before more data: name the decision, estimate chance of being wrong times the cost of being wrong, and stop collecting once a lookup costs more than that (Hubbard and Seiersen; book rule, unverified).
