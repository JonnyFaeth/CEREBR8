# 019 — stability-qualified active sparse models: joint FAIL (2/5 pass)

[Prospective protocol](RESEARCH_PROGRAM_018_020.md);
[summary](../../experiments/rra/rra019/summary.json);
[raw records](../../experiments/rra/rra019/worlds.csv.xz).
800 model/seed records (640 simulated, 160 measured). Four simulation
conditions and a separate measured vibration recording subset. Precision,
recall, 5/20-step prediction, acceptance, warning count and divergence
retained for all fits; no post-test selection of primary estimator.

Primary active Lasso, versus minimum RMSE among all budget-matched
random sparse methods (which can be different for each metric):

| Group | One-step active / best random | 20-step active / best random | F1 | Accepted | Diverged windows | Joint |
|---|---:|---:|---:|---:|---:|---|
| Van der Pol .03 | .0257 / .0165 | .0055 / .0034 | .865 | 100% | 0 | FAIL |
| Van der Pol .12 | .0417 / .0671 | .0086 / .0136 | .853 | 100% | 0 | PASS |
| Lotka–Volterra .03 | .1248 / .0340 | .0295 / .0084 | .316 | 81.25% | 0 | FAIL |
| Lotka–Volterra .12 | .1312 / .1450 | .0314 / .0331 | .304 | 81.25% | 0 | FAIL |
| Measured vibration | .1151 / .1306 | .4203 / .4724 | n/a | 100% | 0 | PASS |

Observed candidate active STLSQ yields exact mean support F1 1.0 on
lower-noise Van der Pol, derivative RMSE .0047, rollout .0010; high-noise
F1 .686, not a new promoted estimator. Lotka–Volterra is a strong
counterexample where derivatives can be predicted tolerably while
sparse support recovery remains poor. Simulation labels are analytic
derivatives plus noise, not finite differences from observations.

Measured retrospective benchmark (training-standardized output units):
| Method | One-step | 20-step | Diverged windows | Selected labels |
|---|---:|---:|---:|---:|
| Random Lasso | .1306 | .4724 | 0 | 128 |
| Active Lasso | .1151 | .4203 | 0 | 128 |
| Random Ridge | .1125 | 4.2569 | 14 | 128 |
| Active Ridge | .1068 | 1.0457 | 2 | 128 |
| Full Ridge | .0858 | .2762 | 0 | 2044 |
| Persistence | .1821 | 1.1151 | 0 | 0 |

Relative active Lasso improvements over best random sparse reference
are 11.9% one-step, 11.0% 20-step. Full Ridge stronger but uses 2044
selected targets. Sensor history exposes past output readings even
when corresponding target not selected: 2044 training coordinate rows,
1020 validation and 1020 test rows plus initialization; equal selected
labels do not imply equal raw measurement cost. All 16 policy seeds
reuse same test recording subset, not independent measured repetitions.
No physical control work. Numerical divergence counts use penalized
windows, not real-world physical amplitudes. Nine sklearn fit warnings
(mainly Lasso convergence) retained instead of rerunning with changed
hyperparameters. OMP is actual sklearn external sparse comparator,
not PySINDy. Official PySINDy remains unexecuted.

Do not select best estimator retrospectively as qualified. Future
solver selection and stability qualification should use new development,
calibration, and untouched trajectories.
