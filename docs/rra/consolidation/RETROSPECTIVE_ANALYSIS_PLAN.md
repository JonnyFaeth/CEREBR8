# Retrospective quantitative consolidation

This analysis is explicitly retrospective, not a new preregistration.
Headline values from 021–023 were already known before this plan.
It does not change any frozen gate or upgrade a failing experiment.

1. RRA-023, evaluation only, related families 0 and 1. Pair all policies
   by (seed, episode). Estimate pooled relative RMSE reductions of
   memory + disagreement versus random grammar, memory + random,
   disagreement-only and feedback. Resample the 16 seed clusters
   with replacement, retaining every episode and paired method in a
   selected seed. Fixed 10,000 draws, NumPy seed 260023. Report 2.5/97.5
   percentile intervals as descriptive conditional uncertainty, not
   confirmatory p-values or generalizable family-level confidence.
   Exact nonlinear AST recovery difference in percentage points (same
   pairing), and accepted-case risk/coverage across all 256 evaluation
   worlds. Also report source costs plus online cost proxy and
   illustrative amortized per-task spend for 128 related tasks and
   256 total evaluation tasks, counting each source computation once.
2. RRA-022, all four simulated conditions and one measured recording.
   Preserve each simulation seed jointly across two families and both
   noise levels. Resample simulator seeds and measured acquisition
   seeds separately (latter measures selection variability conditional
   on the single fixed recording, not measurement-population uncertainty).
   Each of 10,000 paired bootstrap draws computes worst normalized
   group-mean error for adaptive and globally strongest fixed matched
   label estimator, allowing best fixed method to vary in resamples.
   Report descriptive percentile interval of relative reduction. Compare
   all models, including rejects. Report compute asymmetry, label scope,
   and absence of independent measured records.
3. Do not draw inference from method-row counts as independent samples.
   Do not optimize thresholds, choose more favorable subsets, or
   calculate confirmatory significance claims. All observed outcomes
   are exploratory across a sequential research program.
