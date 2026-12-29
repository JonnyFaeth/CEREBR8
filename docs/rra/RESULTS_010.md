# RRA-010 — independent verification and interval calibration
**H10 not met.** [Pre-evaluation protocol](RESEARCH_PROGRAM_009_011.md).
Eight seeds, 144 in-library and 48 stress systems per policy,
768 policy-world records. Every policy acquires exactly 18 observations
and uses the same 24 independent validation/calibration observations.

| Policy | Ungated in-library success | Mean latent derivative RMSE (in-library) | Stress abstention | Wrong accept (all worlds) | IID noisy interval coverage |
|---|---:|---:|---:|---:|---:|
| Random | 131/144 (90.97%) | .07790 | 66.67% | 13.54% | 92.66% |
| Sampled active | 140/144 (97.22%) | .05135 | 68.75% | 9.90% | 91.60% |
| Full active | 143/144 (99.31%) | .05096 | 72.92% | 7.29% | 91.93% |
| External cubic ridge | 93/144 (64.58%) | .13161 | 83.33% | 25.00% | 91.43% |

Sampled vs random: +6.25pp ungated accuracy, 34.09% lower mean latent
derivative RMSE, 9.90% wrong acceptance across all worlds, 91.60% IID
noisy interval coverage. Missed the required +15pp difference and
80% stress abstention. Full also misses stress rejection target.
Seed-paired sampled-minus-random accuracy delta nonnegative in all
eight seeds, range 0 to +22.22pp; not an independent sample or a
formal inference. Mean charged work sampled 6,258 vs random 1,074
(5.83x) and full 26,670 (76.54% less). External ridge uses degree-three
basis and same random observation budget (scikit-learn 1.8.0), hence
is a capacity/algorithm comparator rather than a compute-matched
symbolic-regression or active-design comparator.

Here acceptance does not depend on leverage, and ungated errors retained,
so the improvement is a clean comparison of acquisition under fixed
model class/budget. This does not reproduce the much larger 007 gated
difference: seeds, budget/early-stopping, and gate differ. The result
does not quantify how much of the previous 007 difference was due to
the gate alone. The random ungated baseline is strong in this design.
All 48 stress systems per policy failed the widened derivative/rollout
success criterion; sampled wrongly accepted 15 of them. Four further
wrong accepts were in-library; sampled admitted 156/192, wrong 19/156
(12.18% risk conditional on admission). IID intervals are about noisy
measurements, while truth criterion is latent wider-domain predictions
and rollout; high marginal coverage can coexist with poor extrapolation.
Mean sampled interval width (all) .67349.

## Predeclared risk-coverage sweep (descriptive only)
For sampled active, width multiplier .5 => 48.96% coverage and 1.06%
accepted-case risk, .75 => 70.83% coverage and 6.62% risk, 1.0 =>
81.25% coverage and 12.18% risk. Values are heldout descriptive
comparisons; no selecting a new production threshold on these results.
Split conformal quantile is max residual among 12 iid calibration labels;
coverage is marginal, not conditional or guaranteed under shift.
The independent gate is still inadequate for some unseen dynamics.
External data and stronger identification reference methods are needed.

[CSV](../../experiments/rra/rra010/worlds.csv),
[summary](../../experiments/rra/rra010/summary.json).
010 missed H10; 011 is therefore a downstream **pilot only**.
