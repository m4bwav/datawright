# Paper notes

What papers say about price models, with the check made on each. Read this page when you choose a method or defend one; no command needs it. The commands they led to are in [models.md](models.md) and [prices.md](prices.md).

Contents: [Round 3](#round-3) · [Round 4](#round-4) · [Round 5](#round-5) · [Round 6](#round-6) · [Round 7](#round-7)

## Round 3

Round 3 paper notes (verified 2026-12-12): Mayer, Bourassa, Hoesli and Scognamiglio 2019 (123k Swiss sales): gradient boosting most accurate, robust regression least volatile when re-estimated: report stability across refits, not only error.

Pollestad et al. 2024 (JREFE) conformal uncertainty per AVM: matches the shipped `conformal`; nothing new.

Lorenz, Willwersch, Cajias and Fuerst 2023 (Real Estate Economics) XGBoost rents with model-agnostic explanation; for correlated inputs (size and rooms) prefer ALE over partial dependence (Krämer et al., Explainable AI in a Real Estate Context).

Montero, Mínguez and Fernández-Avilés 2018 (J. Geogr. Systems): semi-parametric spatial hedonic predicts best: same advice as `hedonic --area` ([prices.md](prices.md#hedonic)).

Geographically weighted forests: Georganos and Kalogirou 2022 (ISPRS IJGI 11(9):471), beside GWR; not built.

Nowak and Smith 2017 (J. Applied Econometrics): LASSO over listing-text word counts as hedonic covariates beats OLS out of sample; needs a listing-text source.

## Round 4

Round 4 paper notes (verified 2026-12-12): listing text as features: an LLM pulls structured fields (renovated, view, parking) from listing text into columns before the tree model; LightGBM normalized MAE 0.217 to 0.110 with text, 0.079 with categorized photos (Hossain, arXiv:2611.01615; an Oslo JRER 2025 study with GPT features into XGBoost on 9,842 sales agrees). Fit the extractor on training rows only and keep its output as plain columns so `hedonic` and `ratio` still apply.

LLM-elicited priors for small-sample regressions (Zou, arXiv:2611.27075): draws are 0.92-0.99 correlated so averaging does not help, helped 6 and hurt 4 of 18 problems; let the data set the prior scale.

Location vs feature effects: Geo-SMILE (arXiv:2611.31731) perturbs features and locations separately; cheap stand-in: refit with coordinates shuffled and compare.

Spatial lag plus boosting when residual Moran's I stays high: Geniaux, arXiv:2611.16592 (an x,y smooth term biases rho; use spatial CV).

Location embeddings from OSM hexagons (LEON, arXiv:2610.05497): heavy; try H3 neighbour counts first.

Stacked generalization: Birkeland et al. 2021 (Oslo, median APE 5.4%); a "Bjorgve et al. 2026" citation could not be found.

## Round 5

Round 5 paper notes (OpenAlex, abstracts read 2026-12-12): test the way the model will be used. Random cross-validation hides both failures that matter for prices: on 190,190 Taiwan sales LightGBM MAPE was 12.9% under random 5-fold but 34.1% leaving one station area out, the bias tracking the area's price level against the training mean (r = 0.89) (Huang, doi 10.3390/ijgi15120551); in the Dutch 2014-24 boom carrying last year's valuation forward beat XGBoost under a temporal hold-out (Westerhof, rs-11846787).

So: hold out whole areas with `split --key area` (stable per key, so an area never straddles train and test) or later periods by date, and always score the naive baselines (last value carried forward, area median) beside the model.

Thin markets: on 51,899 Newcastle/Sunderland sales an ensemble with features built only from earlier sales reached median APE 12.6% vs 20.6% hedonic, led by postcode and street price history (Obasse, W7225912095).

Specification: on 514,212 Quebec sales functional form was second-order (median error 17.6-19.2%), spatial and time controls first-order; score every model on the same holdout with one retransformation rule (Boucher, Zenodo 23933393).

Listing text as interpretable regressors: cosine similarity of description embeddings to 20 named reference texts (luxury, needs renovation...) raised adjusted R2 0.452 to 0.511, but listing language alone moved the scores: control for language (Boucher, Zenodo 23933370); sentiment pricing varies by segment (Krakow, doi 10.2478/remav-2026-0037).

Bayesian vs OLS intervals on Miami houses: about 0.939 coverage at 95% for all linear models (Huang, doi 10.54254/2753-8818/2026.pu37987): conformal stays the default.

Cross-market transfer of rent models: amenities transfer, context features need 1-10% local labels (Halac, doi 10.3390/app162311960).

Better inputs can help some homes and not others: check error by segment (Nguyen 2026, J. Housing and the Built Env., street and alley data).

Quality-adjusted municipal indices: SHARP-HPI (SSRN 7651200), beside `repeat`.

LLM underwriting audit (Bowen, JREFE doi 10.1007/s11146-026-10085-4): commercial LLMs recommended more denials and higher rates for Black applicants; a do-not-discriminate prompt helped only when race was explicit. Never use an LLM decision on people without a matched-pair audit.

## Round 6

Round 6 paper notes (university backfill, abstracts read 2026-12-16): several valuations of one home (AVMs, appraisals) combine best weighted by each source's expected error, not averaged or stacked: on 50,000+ Norwegian condo sales the uncertainty-weighted ensemble had the lowest error across size, type and location (Combining Home Valuations with Uncertainty-Weighted Ensembles, J. Real Estate Research, doi 10.1080/08965803.2026.2760116); get each source's error from its `conformal` width or holdout residuals.

Few sales, many model values: prediction-powered inference estimates a ratio-study statistic from the model's values on all parcels, corrected by the sales that exist, with valid intervals (Demystifying Prediction-Powered Inference, Harvard Data Science Review, doi 10.1162/99608f92.f95a1dd2).

To test whether two models fitted on the same data really differ, the infinitesimal jackknife gives their covariance (Statistical Science, doi 10.1214/24-sts959).

Views priced from synthetic 3D-tile window images raised Tokyo rent R2 0.62 to 0.71 under building-level holdout (Applied Geography, doi 10.1016/j.apgeog.2026.104110).

## Round 7

Round 7 paper notes (read in full 2026-12-24):

A pretrained model for tables beats a model made by hand on a few thousand sales, with latitude and longitude as plain columns (Location, location, location, Zenodo 23474127; TabPFN-3.5, whose weights are not free for commercial use). In the paper's later-year test it missed by 19.5% on average, others by 20.9 to 25.0%, and engineered location features added nothing; all were too low in a rising market. Tried with TabICLv2, which is open (code and weights BSD-3, `pip install tabicl`, `TabICLRegressor`): fitted on the latest 4,000 sales of eight places, it missed by less than boosted trees on the same rows in all eight once the trend was taken out ([models.md](models.md#before-fitting)): 7.1 to 23.5% against 8.2 to 26.9%, 1.5 points on average. Ten seconds on a processor, no tuning. Without the coordinates it was no better than a straight line in two of the six places tried. Use it as the model to beat before you build features; for districts with no sales at all it was no better than boosting in the paper.

Moran eigenvector filtering against `hedonic --area` (Real Estate 3(4):19, doi 10.3390/realestate3040019): it clears location out of the errors as promised, but on later sales of five places it missed by more in four (11.7 and 11.7, 9.5 and 8.9, 16.5 and 15.9, 18.5 and 16.6, 25.9 and 25.5%, `--area` second). The paper tested on random fifths of the same 2,635 lots, among their neighbours. Not built.
