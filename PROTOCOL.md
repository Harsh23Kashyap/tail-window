# Tail Window — frozen calibration diagnostic

Before any collection. This supersedes the unrun draft; no outcomes informed choices.

Question: does a support-and-fit guarded multi-quantile exponential tail model improve held-out survival calibration over the paper Eq9 two-quantile model, and over the stronger unguarded multi-quantile model?

Scope: authored scalar latency samples, seconds, not a GPU serving experiment or a reproduction of UniBoost's reported latency gains. No claims of novel regression or corrected released code. Pinned publisher PDF and SGLang merge are recorded separately. The appendix literal numerator is an ambiguity arm; released ratio-controller target has no survival-prediction interpretation and is NOT scored as one.

Cohort: five families ×12 seeds ×training sizes256/2000 =120 windows. Families: Exp(rate1), 3+Exp(rate1), Uniform[1,9], mixture90%Exp(rate1)/10%Exp(rate.1), and ceiling-to-.5 of Exp(rate1). Independent held-out sample2000 for each. Python random.Random, seeds841000+10000*family_index+100*seed_index+size_index for train, plus5000000 for holdout. Indices zero-based. Use inverse transform -log1p(-U)/rate; mixture selector drawn first per observation. Save every sample. No author/private data.

Quantiles: sorted linear interpolation at (n-1)p, same as inclusive quantiles. Models:
1. Eq9: gamma=log5/(q99-q95), anchor survival.05 atq95. If gap<=1e-12, fall back empirical training survival (strict >).
2. Appendix literal: gamma=log(99/95)/gap, same anchor/fallback. Diagnostic only, not released code.
3. Multi: OLS of log(1-p) against q(p), p=.80,.85,.90,.95,.99, free intercept. Positive inverse-time slope required; degenerate/nonpositive fits fall back empirical.
4. Guarded candidate: Multi only if n>=400, at least20training samples strictly aboveq95, five distinct quantiles, positive slope and R²>=.98. Otherwise use Eq9 including its fallback. All fallbacks count.
5. Empirical training survival is a strong nonparametric control.

Clip exponential survival predictions to[0,1]. Score each model at training thresholdsq95,q97,q99,q99.5: mean squared difference from held-out empirical strict survival; this is calibration squared error, NOT individual-outcome Brier score. Primary: arithmetic mean paired loss difference Eq9 minus Guarded across all120windows. Stronger comparison Multi minus Guarded reported equally visibly. Per-family/size means and win/loss/tie counts (tolerance1e-15), guard coverage, all window results retained. No population confidence intervals or significance claims for this authored finite suite. Held-out samples influence scoring only.

Secondary source-defined controller diagnostic: target=max(200/(1+4*max(q99/q95-1,0)),1), EMA .3 from10, no raw sample slope. Report separate values; do not rank it on survival loss. No claim that running the standalone formula executes SGLang.

Metamorphic checks on ALL120 windows: x→1000x; Eq9/Multi inverse-time slopes divide1000, tail ratio and ratio-target stay same, survival predictions at transformed thresholds stay same. gamma and alpha/arrival must be converted consistently for full priority invariance. Freeze a 12-pair priority illustration cohort independent of samples: arrivals0/.01/.1 crossed work(256,4096)/(1024,8192), gamma1/10; alpha64e-6sec/token. Convert arrival and alpha×1000, gamma/1000; priority order must match. Translation is not scaling; no translation-invariance assertion.

Independent checker must not import collector: recompute all quantiles by Fraction-index interpolation, OLS by pair differences, held-out counts and metrics; verify saved sample generation and result projections, every seal. First results committed before unchanged fresh run; no post-outcome tuning. Application provides charts, selected receipt, family/size comparison, local-only pasted-latency diagnosis and export; user input never updates frozen outcomes. UI QA follows scientific checks.
