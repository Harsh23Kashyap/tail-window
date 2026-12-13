# Source interpretation before experiments

The paper Eq9 estimates an inverse-time local tail slope using survival probabilities. At the ideal P95/P99 values its numerator is log(5). The appendix helper instead prints log(99)-log(95). Rendered pages6and14 confirm both. This is a source ambiguity, not an author-confirmed bug or a refutation of the main scheduling results.

The actual pinned SGLang merge uses NEITHER formula: GammaAdaController computes target=max(200/(1+4*max(t99/t95-1,0)),1), then EMA beta.3 every256 completions with window2000. Bounds1..200. This intentional ratio controller is documented in its docstring. Therefore a new slope estimator must not be presented as fixing the released implementation.

At the same merge, admission score uses arrival + log(-expm1(-gamma*alpha*max(uncached_work,1)))/gamma with alpha64microseconds/token by default. TP/PP mode changes both arrival and latency clocks. No measured latency gain follows merely from changing a gamma target. The paper continuous batching/MemGuard experiments are not reproduced by a scalar controller audit.

Potential meaningful extension: a trace-calibration receipt that distinguishes inverse-time tail slope, dimensionless tail ratio and scheduler gamma; checks sample support, quantile resolution, unit conversion and held-out tail-fit quality before recommending any parameter. Keep original ratio controller as a strong source-defined comparison, fixed-gamma controls and inconclusive/negative cases. Need prospective protocol and checker before any local outcomes.
