# Prices, values and markets

Assessments against sales, price indexes, and what one more room is worth. `DW` is `python "<the skill's folder>/scripts/dw.py"`; `DW about NAME` prints one section of this page. Which level to take a median at is [level](models.md#level); a range around each price is [conformal](models.md#conformal).

Contents: [ratio](#ratio) · [debias-weights](#debias-weights) · [repeat](#repeat) · [spar](#spar) · [hedonic](#hedonic) · [unsmooth](#unsmooth)

## ratio

Assessed or estimated values against real sale prices (an assessor roll, an AVM, your own model): `DW ratio FILE --value AV --price SALE [--by class] [--log-trim]` runs an IAAO ratio study (Standard on Ratio Studies, 2026): median level (0.90-1.10), COD (5-15 for homes; under 5 suggests sales chasing), PRB (within +-0.05) and VEI (within +-10%, 20+ sales) for vertical equity, with PRD (0.98-1.03) shown but being retired by IAAO. Ratios are trimmed at 1.5 IQR first; say so. Negative PRB or VEI means cheap homes are over-assessed relative to dear ones.

A number from a sample is an indicator, not proof (the standard, 11.2), so each comes with an interval (`--conf`, 90%). `!` marks a range that the whole interval misses, and only that gives exit 1. `?` marks what is not settled: a number outside its range whose interval still reaches it, or too few sales for an interval at that confidence. Do not report it as a failure, and do not report the group as fair; it needs more sales. A group with 0 or 1 usable sales is counted apart, neither a miss nor a pass; when no group in the file has 2, the exit code is 2. On samples of 10 to 200 sales drawn from 51 Philadelphia tracts, the bare numbers called 17.9% of the ranges missed that a tract keeps, the intervals 1.3%. The price: of the ranges a tract clearly misses, 41.3% are not proven at these sizes (18.1% by the bare numbers); most of those show as `?`.

The intervals hold a little less than the 90% they aim at. On samples from the same tracts they held the tract's own number this often: median 87 to 92%, COD 85 to 88%, PRB 87 to 97%, PRD 86 to 88%, VEI 61 to 81%. The error of the PRB and the PRD comes from redrawing the sales 100 times and trimming each draw anew. The standard's PRB interval (Table 10.2; `prb_ci_plain` with `--json`) is narrower: it takes one spread for cheap and dear homes and the trim as given, and held 75 to 79%. The VEI interval is the standard's own (Appendix E). It is worst at 50 sales, because up to 50 the VEI compares halves of the sales and above that quarters: do not set the VEI of a small group beside that of a large one.

With `--by`, add `--tiers 10` before naming a group under-assessed: it compares each group with all sales in the same sale-price decile, because in a regressive roll every group of dear homes reads low against the overall median. The gap to those sales also gets the standard's order-statistic 95% interval.

`--quantile` adds quantile regressions of the ratio on log price at q10, q50 and q90 (Quintos, quantile regression for assessment equity): a roll whose ratios spread wider for cheap homes passed PRB and VEI on a held-out synthetic test but showed q10 +0.07 and q90 -0.11 per doubling of price. Newer regressivity measures (arXiv:2312.05996, K-segment and deviation-weighted) are not built; compare them with PRB, VEI and these slopes before adding one.

Sparse areas (few sales) borrow strength from neighbours and other periods in spatio-temporal models (O'Donovan, Finley and Sweeney, arXiv:2511.12625); report them with wider bands, not the county's. In Davidson County TN (2026) all five tracts flagged 11-14% low against the county median had intervals spanning zero against their price peers.

## debias-weights

Your own model reads regressive (PRB below -0.05): refit with `DW debias-weights TRAIN.csv --price sale --rho 1 --out W.csv` as sample weights on log price (w = 1 + rho(log P - mean)^2, the separable surrogate in Fair Property Tax, arXiv:2611.27009, used by the Cook County Assessor), pick rho by chronological CV trading PRB against log RMSE, then rerun `ratio`. On a held-out synthetic model with a noisy input, PRB went from -0.164 to -0.067 at rho 1 (-0.017 at 3) for a 2.3% (5.1%) rise in log RMSE; the paper reports -0.088 to -0.045 for +3.1%.

## repeat

A market's price trend: `DW repeat SALES.csv --id parcel --date date --price price [--by-period quarter] [--weighted]` builds a repeat-sales index (Bailey-Muth-Nourse; `--weighted` weighs each pair by how noisy its gap length is, after Case-Shiller).

Holding the home fixed removes mix shift: on a synthetic market where pricey homes sold late, a median-price index was off by up to 13.5 points, the repeat-sales index by 2.0. Homes improved between sales still bias it up; periods touched by under `--min-pairs` pairs are flagged (exit 1).

Every change prints with its standard error, and a closing line says how much of the swing between periods is that error: quote a single change only when it is more than twice its error. For 1,500 real homes a quarterly index was 53% error, a yearly one 12%.

One index for a whole city leans toward the areas that trade most. When areas move apart, add `--by AREA --lat lat --lon lon` to `repeat`: one index per area, each step of a thin area (under `--min-half` 40 pairs at either end) taken together with its nearest areas.

Add `--weights SIZES.csv` (the area column and `weight`: homes standing, or their value) for a total that represents the stock, printed beside the pooled index (Contat and Larson 2024). Which weights are right depends on the question, so name them with the number.

On held-out Cook County sales (846 neighbourhoods, yearly) the area index cut the median error on the price change of homes left out from 0.177 to 0.147 in logs, and leaving out four in five homes in the slower areas moved the total by 0.007 on average against 0.025 for the pooled index. Across 169 Connecticut towns, which move together, the area index predicted homes no better than the pooled one.

An area whose every step is shared has no index of its own; without coordinates a thin area takes the market's, and an own index for areas with 200 pairs or more, the market for the rest, already gave about three quarters of the gain. Use yearly periods for more than about 100 areas.

Drop homes resold within a year and pairs moving over 30% a year first, as the paper does: flips and rebuilds are not price change.

## spar

A price trend from sales and one assessment roll, when few homes sold twice or the file holds only each home's last sale (most county parcel layers): `DW spar SALES.csv --price price --value assessed --date date [--id parcel] [--by AREA] [--by-period year]`. The assessed value stands in for an earlier sale, so every sale counts and a change in which homes sell washes out (sale price appraisal ratio: Clapp and Giaccotto 1992; de Haan and others 2009).

With `--by`, an area is pulled toward the market where it has few sales (`--shrink 10`: half at 10 sales a period).

On held-out Philadelphia deeds of 2010 to 2025 (321 tracts) its median error on the price change of homes left out was 0.152 in logs, against 0.193 for `repeat`, 0.167 for `repeat --by`, 0.177 for `spar` without `--by` and 0.178 for the plain median price, by market or by area; with only the last sale of each home, where `repeat` cannot run, 0.158 against 0.193 for the area's median price. Those numbers rest on cleaned sales: homes resold within 12 months, moving over 30% a year or outside 0.25x to 10x were dropped. The command does not do that; uncleaned, the errors were 0.336 (`spar --by`), 0.350 (`spar`) and 0.414 (`repeat`).

Every value must come from the same roll: values from several rolls hide the growth (`--id` catches it only where homes sold twice). Homes rebuilt or enlarged after the roll read as growth, so distrust an area far above the rest and drop new buildings and vacant lots first.

A small area that truly outruns the market is understated; `--shrink 0` shows it alone, with more noise. The standard error is too small with 3 to 5 sales a period, and when the mix of areas sold shifts under a roll that is uneven between areas.

A roll set from the sale prices themselves gives a flat index: it warns when the values copy the prices, but not when they follow them loosely (5% noise is enough to hide it), so ask how the roll was made; prices and values both rounded to 25,000 can set the warning off wrongly.

## hedonic

Prices against attributes: `DW hedonic SALES.csv --target price --x sqft,beds,age [--cat zone] [--lat lat --lon lon --area] [--key id] [--out OUT.csv]` fits log price by least squares (Rosen 1974). Each coefficient is the implicit price of one more unit, with the rest held fixed; each row's pricing error (actual against fitted) ranks homes priced low for what they have.

With coordinates it tests the errors and their ranks for Moran's I over 8 nearest neighbours (Anselin and Bera 1998) and exits 1 when location is still in them. A low error may then only mean a cheaper area, and the standard errors are too small, up to 6 times for land size and age.

`--area` takes the area out: the fit also sees the average attributes of the 16 nearest homes, and each error is taken against their median error. It prints how far off homes it has not seen are with and without this; decide by that line. On three townships the typical miss fell from 26% to 20%, as good as the assessor's own neighbourhood codes.

Add such a code with `--cat` if there is one; the step then helps less often. Use the home's id as `--key`.

A home on the cheap side of a sharp border still looks like a bargain, and so does a sale between relatives: of the sales 30% or more under, 39% were warranty deeds, against 76% near the fitted price.

A yardstick for the coefficients, from the means of 242 studies (Boucher, Zenodo 23933423, a working paper): with size and price in logs 0.65 for living area (a next study between 0.09 and 1.21) and 0.09 for the lot (-0.30 to 0.47); a bath 5.9%, a bed at the same area 3.0%, a year of age -0.24%, any of which can have the other sign in one market. A number far outside points at the file (units, a mix of types, a lot in acres) before it points at the market.

## unsmooth

Appraisal-based return series (assessed values or appraised indexes over time) are smoothed: they understate volatility and lag turns. `DW unsmooth FILE --col ret [--a 0.6]` applies Geltner's (1993) reverse filter, r = (r* - a r*_prev)/(1 - a), with a estimated from lag-1 autocorrelation unless given.

On a held-out synthetic series smoothed at a = 0.6 the raw SD was 0.038 against a true 0.079; unsmoothed gave 0.069. The estimate of a is noisy on short series (one tuning seed overshot by 30%); give `--a` when the appraisal lag is known.

Returns that undo each other (lag-1 well below zero) are random error from thin data, not smoothing: it then says how large that error is and exits 2. Do not unsmooth an index built from sales: house prices have real momentum, which looks the same.
