# REA-032A — External-data representation transfer

**2026-12-29. Full gate FAILED (3/4).** [Frozen protocol](PROTOCOL_032A.md), [source + protocol commit before evaluation](https://github.com/JonnyFaeth/CEREBR8/commit/2527ffff34df485b1170e3dbab16b1a4c4e306c3). External independently authored packaged datasets, internal splits and design. This tests transfer of the cost/accuracy idea into conventional PCA, not direct independent replication of 030. No third-party reviewer. Data SHA256, sample and dimensionality counts, split indices and package versions archived ([source](../../experiments/rea/rea032a/sources.json), [splits](../../experiments/rea/rea032a/splits.jsonl.gz), [environment](../../experiments/rea/rea032a/environment.json), [outcomes](../../experiments/rea/rea032a/runs.jsonl.gz), [summary](../../experiments/rea/rea032a/summary.json)). 240 policy/split/budget rows, 60 paired split-budget cases across three datasets; overlapping samples and repetitions, not independent observations.

| Dataset | Policy | Clean accuracy | Synthetic stress accuracy | Median dimensions | Median total ms |
|---|---|---:|---:|---:|---:|
| Digits | Raw ridge | 93.18% | 87.97% | 64 | 6.03 |
| | PCA ridge | 92.21% | 88.92% | 38.5 | 11.26 |
| | Random projection | 90.29% | 83.23% | 38.5 | 12.54 |
| | Raw logistic | 96.10% | 92.34% | 64 | 23.25 |
| Wine | Raw ridge | 97.44% | 93.44% | 13 | 3.90 |
| | PCA ridge | 97.44% | 94.33% | 10 | 4.53 |
| | Random projection | 93.11% | 87.78% | 10 | 4.71 |
| | Raw logistic | 97.67% | 94.56% | 13 | 5.05 |
| Iris | Raw ridge | 81.45% | 74.21% | 4 | 3.12 |
| | PCA ridge | 80.53% | 78.82% | 2 | 3.94 |
| | Random projection | 69.21% | 64.61% | 2 | 3.93 |
| | Raw logistic | 94.08% | 85.79% | 4 | 4.30 |

Median paired ratio PCA/raw ridge on all 60 split-budget cases 1.30544 (+30.54% latency vs required 20% savings). Same-host rerun 1.23775 (+23.77%); exact predictions, chosen regularization, inner scores and dimensions. Times are host-specific and not byte-identical. All times include inner processing/validation/tuning, full refit and heldout clean prediction, exclude data load/splits, synthetic stress prediction, and archive IO.

| Predeclared gate | Outcome |
|---|---|
| Within 1pp raw ridge accuracy each dataset | PASS |
| Within 2pp raw ridge stress accuracy each dataset | PASS |
| Median paired ratio <=0.80 | FAIL |
| Within 1pp dimension-matched random accuracy each dataset | PASS |

PCA maintains performance relative to comparable ridge and can help under the defined synthetic Gaussian stress, but does not reduce end-to-end latency on any of these small tasks (median per-arm times). Raw logistic is more accurate in all three clean and stress comparisons than PCA ridge (and slower in these executions); not an equal-cost claim. Reduced transformed width is not measured RAM. Existing data are externally authored, but benchmark split design and stress perturbations are internal, the digits package itself is a copy of the original optical-digits test dataset, and these splits share records. No general efficiency, novelty, or direct replication claim. This reinforces the need to charge discovery/tuning overhead, test amortization over multiple uses, and compare strong direct learners. Do not substitute proxy-work reductions from 030 for latency.
