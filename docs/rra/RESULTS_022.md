# 022 — adaptive solver selection: performance subgate PASS, joint FAIL

[Prospective protocol](RESEARCH_PROGRAM_021_023.md);
[summary](../../experiments/rra/rra022/summary.json);
[raw records](../../experiments/rra/rra022/worlds.csv.xz).
560 estimator/seed rows (448 simulation, 112 measured). Selection uses
separate trajectories from gate and untouched test; no true support in
selection. All four fixed learners share the acquired label subset;
adaptive solver evaluates all four with 4x fit count. Selection
algorithm receives only method and selection score. Test losses computed
for all fits for reporting, never used by selector.

Worst group normalized error (max of group-mean one-step, 5- and 20-step
errors divided by fixed tolerance):
| Fixed/Adaptive | Worst |
|---|---:|
| Ridge | 1.5546 |
| Lasso | 1.0781 |
| OMP | 2.2913 |
| STLSQ | 12.6606 |
| Adaptive | .6608 |
| Full Ridge (unmatched) | 1.1682 |
| Persistence | 9.7784 |

38.71% reduction vs strongest fixed matched-label estimator Lasso, above
10% target. Not a compute-matched comparison: adaptive fits four models
versus one. All heldout adaptive rollouts zero numerical divergence.
Per-group validation coverage/stability/support:
| Group | Adaptive one-step | 20-step | Accepted | F1 | Gate | Solver counts R/L/O/S |
|---|---:|---:|---:|---:|---|---|
| Duffing .03 | .0124 | .0027 | 93.75% | .8880 | PASS | 0/0/0/16 |
| Duffing .12 | .0838 | .0194 | 75% | .7853 | FAIL | 1/9/1/5 |
| FitzHugh–Nagumo .03 | .0702 | .0142 | 87.5% | .9462 | PASS | 1/4/11/0 |
| FitzHugh–Nagumo .12 | .0991 | .0211 | 87.5% | .8445 | PASS | 2/5/9/0 |
| DC generator | .0307 | .0480 | 100% | n/a | PASS | 16/0/0/0 |

Generator: training-standardized target, 96 selected target labels out
of 498 training lag-coordinate rows, 123 selection / 123 gate / 248
test rows; 2 initial lags per block. Fixed Ridge identical to adaptive
on this recording, full Ridge .0304 one-step/.0553 20-step, persistence
.4672/.8167. 16 repeated seeds share one test record, not 16 independent
measurements. All measured source provenance and input SHA preserved.
Sensor history includes output readings, so selected-label count does
not represent total measurements. No physical control, no derivative
inference from measured signals; simulation labels analytic noisy
derivatives, select/gate/test derivatives latent exact. sklearn OMP,
Lasso and Ridge executed, STLSQ independent implementation; PySINDy
not executed. No fit warnings in this run. Qualification fails high-noise
Duffing on both 80% coverage and .8 structural F1 criterion.
Use adaptive selector as standalone research candidate, not production.
