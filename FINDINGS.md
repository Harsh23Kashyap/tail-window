# Tail Window: calibration first, scheduler claims later

The support-and-fit guards avoid many poor multi-quantile fits, but they do not establish a better general tail predictor. The strongest simple control—empirical training survival—has the lowest average held-out calibration error in this authored suite.

## Actual collection

Frozen at5e10627 before observations; first results committed93a66f3 before the unchanged fresh collection349e2cb. Five authored sample families,12seeds, training sizes256and2000:120windows and375,360saved training/held-out observations. Both collections pass an independent checker that regenerates samples, recalculates all quantiles, fits, guards, held-out counts and aggregate metrics without importing the collector. All three output JSON files are byte-identical. All120windows pass the seconds/milliseconds diagnostics;2,400prediction transformations and12priority-pair conversions checked.

Primary loss is mean squared error between predicted survival and held-out empirical survival at four training-window thresholds. It is not per-observation Brier score, a serving latency measurement, or a population generalization estimate.

| Predictor | Mean calibration squared error |
|---|---:|
| Empirical training survival |0.00007976153971354166|
| Guarded multi-quantile, Eq9 fallback |0.0000906015420474214|
| Paper Eq9 two-quantile |0.00009077608106845529|
| Always multi-quantile |0.0001363396606094294|
| Appendix literal numerator diagnostic |0.0008935650654729435|

Against Eq9, guarded lowers average loss by only1.7453902103389058e-7:15windows improve,9worsen,96tie. It accepts24/120windows, all24from the2000sample exponential and shifted-exponential groups. No256sample window is accepted, as required by the frozen support guard.

Against the stronger unguarded multi-quantile fit, guards lower loss by4.573811856200801e-5:68improve,28worsen,24tie. Against empirical survival, guarded is worse on average by1.0840002333879739e-5:53improve and67worsen. These stronger-control and negative results must stay prominent.

A high fit R² does not guarantee a held-out win: the2000sample exponential group's guarded mean loss1.983184990438647e-5 exceeds Eq9's1.7996846268444825e-5. Quantized observations are all rejected, yet their2000sample unguarded fit group beats the fallback. The guard therefore sacrifices useful fits as well as avoiding bad ones. No post-outcome adjustment or rerun tuned these decisions.

## What this extends

The contribution is a source-separated calibration receipt: show the observations, tail support, model assumptions, acceptance/fallback, held-out score and unit conventions before treating a parameter as useful. The live application is still to build. A pasted local latency window will be exploratory only and will not alter the frozen study.

The publisher paper's Eq9 and appendix helper use different numerators. The pinned actual SGLang implementation uses neither: it adapts a bounded gamma target from the dimensionless q99/q95ratio. That target has no survival-prediction interpretation, so it is recorded separately and not given an invented calibration loss. No released bug, author-confirmed correction, theorem refutation, serving speedup or tail-optimality improvement is claimed.

## Limits

Authored scalar streams, independent held-out samples2000each, five preset families and no real production traces. Fixed family weights are not deployment prevalence. Finite-sample held-out survival itself has sampling noise. R²and sample-size gates were selected prospectively but not optimized or externally validated. No confidence intervals or significance claims. Standard regression and empirical survival are established methods, not novel algorithms. CPU-only diagnostic; no SGLang model forward, continuous batching, KV eviction/MemGuard, TP/PP runtime or GPU benchmark executed. The complete original repository was not read. All original reported system performance remains attributed to the paper authors.
