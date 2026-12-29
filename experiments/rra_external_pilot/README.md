# RRA external-P1 — completed result

**Decision: the primary exploratory feedback-search hypothesis did not survive this external pilot.** This does not invalidate the entire RRA project or its separately tested memory mechanisms, but it establishes an important external failure case and rules out a claim that feedback search is reliably better than static or random search across these tasks.

## Reproducibility and provenance

The full protocol and data/runner were committed before fitting: GitHub commit `b71e28ee35affd52255144e9ab489e4adc82e788` (local corresponding commit `7a7c87f`), by the supervising agent. No protocol amendments, tuning, tuning reruns, dataset substitution, fold rejection or post-result method changes were used. See [protocol](../../docs/rra/consolidation/EXTERNAL_BENCHMARK_PILOT_PROTOCOL.md), [input snapshots and manifest](../../data/external/srbench_pilot/), and [runner](../../scripts/run_external_srbench_pilot.py). Independent original Strogatz ODE benchmark data from the benchmark authors (four published 400-row tasks), not internally synthesized data; PMLB metadata and exact source hashes/licenses preserved. The four task formulas agreed with every stored target within 9.7e-14 absolute error (maximum across tasks), as required for formula-probe diagnostics. gplearn 0.4.3 and sklearn 1.8.0 actually ran in the pinned Python environment. All 96 method-task-fold runs finished finite and none generated a warning. Full [runs.csv](runs.csv), [splits.json](splits.json), and [summary.json](summary.json) preserve all cases, splits, chosen representations, coefficients where applicable, metrics, resource proxies, timing, and input/protocol/runner hashes.

## Prediction results

Primary metric: test RMSE divided by the training-target standard deviation (lower is better), arithmetic mean over all 16 blocked task-fold pairs. Secondary test median and separate formula-derived probe mean are shown to expose distribution sensitivity (not alternative primary tests). All methods see the same 64 training, 32 validation, and 100 disjoint test rows per fold.

| Method | Mean test NRMSE ↓ | Median test NRMSE ↓ | Formula-probe mean NRMSE ↓ | Fitted candidates/proposals | Median fit seconds | Failures |
|---|---:|---:|---:|---:|---:|---:|
| RRA static | **1.0741** | 0.7107 | 1.2912 | 32 | 0.00115 | 0/16 |
| RRA random grammar | 1.7390 | 0.7384 | 1.3273 | 32 | 0.00112 | 0/16 |
| RRA feedback grammar | 3.0240 | 0.6470 | 1.2109 | 32 | 0.00127 | 0/16 |
| gplearn GP32 | 3.4623 | 0.9984 | 6.4446 | 32 | 0.00824 | 0/16 |
| gplearn GP2560 | 2.8831 | 0.8998 | 2.5729 | 2560 | 0.53589 | 0/16 |
| Polynomial Ridge | 51.4426 | **0.3295** | 1.1162 | 4 | 0.00276 | 0/16 |

Budget counts are not equivalent FLOPs or structural complexity. GP32 has an approximately comparable proposal count, but gplearn uses different operators and does not perform the same continuous coefficient fit. GP2560 is a deliberately much larger-budget comparator, and polynomial Ridge is a standard regression sanity baseline, not a full symbolic search algorithm. Wall times are single-run CPU measurements, descriptive only, not general speed claims.

| Task | RRA static | RRA random | RRA feedback | GP32 | GP2560 | Polynomial Ridge |
|---|---:|---:|---:|---:|---:|---:|
| lv1 (population dynamics) | 0.6858 | 2.6215 | **0.6839** | 10.6211 | 8.7101 | 1.9735 |
| vdp1 (oscillator) | 0.9144 | 1.2436 | 1.2230 | 1.3657 | 1.3760 | **0.1039** |
| glider1 (quadratic+trigonometric) | 1.0688 | **0.8397** | 0.8876 | 1.0348 | 0.9768 | 1.0251 |
| barmag1 (nested trigonometric) | 1.6276 | 2.2513 | 9.3015 | 0.8274 | **0.4696** | 202.6679 |

Per-task cells are the mean NRMSE over four blocked held-out folds; physical-unit RMSE and test R² are available separately in the summary. Highlighted best values are descriptive, not significance claims.

| Paired comparison of feedback vs other (all 16 pairs) | Wins/ties/losses | Percent reduction in mean NRMSE |
|---|---:|---:|
| static | 9/2/5 | -181.5% |
| random | 8/1/7 | -73.9% |
| GP32 | 12/0/4 | +12.7% |
| GP2560 | 11/0/5 | -4.9% |
| Polynomial Ridge | 7/0/9 | +94.1% |

Negative reduction means feedback's mean error is greater, not smaller. Primary comparison against both fixed-budget RRA control policies fails. Feedback does produce a lower median than static/random and wins multiple paired comparisons, but the pre-fit primary mean includes severe errors and is not replaced. No significance testing or independent-run inference is justified for these correlated task folds.

## One instructive held-out failure

For barmag1 fold 0, the pre-fit validation protocol selected feedback candidate `sq(u)` with validation NRMSE 0.1279; held-out block test NRMSE 35.4313 (physical-unit RMSE 8.5256). Polynomial Ridge degree 4 was even more extreme: validation NRMSE 0.0196 versus test NRMSE 809.3834 (physical-unit RMSE 194.7561). GP2560 chose `neg(X0)` in standardized coordinates, with validation NRMSE 0.4667 and test NRMSE 0.2900; that good predictive score does not show recovery of the nonlinear ground truth. The same fold's training target standard deviation was 0.2406, so the huge normalized errors are not merely numerically inflated by division by zero or tiny-denominator failure. This shows that high apparent validation fit can be a poor guide to performance on the disjoint held-out block. Removing this fold after seeing outcomes would be changing the experiment. All failures in predictive performance remain in the mean.

## What is and is not established

- The external sample is independently authored and published, but chosen for compatibility with the two-input RRA grammar. Four tasks are not the 252-task SRBench suite; no state-of-the-art or leaderboard claim is warranted.
- The randomly drawn validation labels came from the same remaining trajectory samples, rather than an independently generated challenge trajectory. Test blocks remain correlated observations from original data; particularly different blocks may demand substantial extrapolation. The failure is real for this protocol, not a population estimate of external error. More independent system families, trajectories, seeds and distribution-shift regimes are needed.
- The known formula-derived probes use the training feature bounding box and metadata equations rather than a fresh physical measurement or test set. They are only diagnostics, not symbolic recovery proofs. No exact symbolic recovery is claimed for any method.
- Existing RRA feedback methods use a fixed affine-plus-product backbone with one proposed additional feature and Ridge-like coefficient fit; a single tree's count does not describe full RRA model complexity. gplearn fits whole programs with protected operators; raw node counts, candidate budgets, and elapsed times are not directly comparable.
- This is an external test of the RRA-020 representation-search mechanism, not a test of v0.23 transfer memory, a confidence gate, an autonomous self-modification mechanism, consciousness, or computational complexity theory. It reveals uneven robustness and the importance of challenge-based verification and safe fallback.

The next benchmark should be frozen before results: hold out independently simulated initial conditions or systems, not rows from a trajectory; explicitly compare source-only memory transfer against no-retrieval feedback, random retrieval, static and mature SR baselines (including better-supported parameter-fitting symbolic estimators); balance complexity/compute and distinguish equation-equivalence scoring from predictive metrics. A new experiment should treat extrapolation failures and upper-tail error as first-class outcomes, not tune this pilot to pass.

Reference: La Cava et al., *Contemporary Symbolic Regression Methods and their Relative Performance*, NeurIPS Datasets and Benchmarks (2021), https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/c0c7c76d30bd3dcaefc96f40275bdc0a-Abstract-round1.html. Original data and research citation metadata: https://github.com/lacava/ode-strogatz/tree/9e24b3ab8594cf4d32af27f09b5d800fd6b7130b .

## Same-host reproduction check

A subsequent replay from the unchanged frozen runner was compared without replacing any original results. All 96 records matched across all 22 non-timing fields, including expressions, coefficients, errors, and warning/failure statuses. Split JSON was byte-identical; elapsed times differed, as expected. See [replay check](REPLAY_CHECK.json). All 67 existing unit tests passed. This is a deterministic replay on the same environment, not external replication.
