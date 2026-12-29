# 018 — representation-aware verification: joint FAIL

[Prospective protocol](RESEARCH_PROGRAM_018_020.md);
[summary](../../experiments/rra/rra018/summary.json);
[lossless raw rows](../../experiments/rra/rra018/worlds.csv.xz).
2,304 synthetic worlds from 48 seed clusters; 23,040 method/size records.
Both classes and both challenge sizes qualified on development only.
No retuning on held-out splits.

Primary 12-challenge metrics (accepted-case risk, in-library acceptance,
stress rejection):

| Split | Class | Frozen 012 risk | Aware risk | Aware acceptance | Aware stress rejection | Aware risk upper |
|---|---|---:|---:|---:|---:|---:|
| Dev | RBF | 4.89% | 4.00% | 91.15% | 100% | 5.62% |
| Dev | rational | 3.98% | 3.11% | 83.85% | 100% | 5.49% |
| Calibration | RBF | 6.52% | 14.21% | 87.50% | 77.08% | 17.37% |
| Calibration | rational | 5.85% | 10.53% | 85.42% | 72.92% | 13.27% |
| Evaluation | RBF | 4.03% | 6.56% | 94.01% | 97.40% | 8.77% |
| Evaluation | rational | 6.25% | 7.29% | 86.98% | 95.31% | 9.30% |

Thresholds dev-only RBF 6/12: 1.4/1.6, rational 6/12: 1.5/1.6.
Strict IID reduces evaluation risk to 1.16%/1.20% but accepts only
67.19%/65.10% in-library. Aware 6-challenge risk 5.54%/8.26%;
neither passes all conditions. Frozen 012's RBF evaluation gate passes,
but not calibration; no class-level promotion.

Primary evaluation factorial (aware 12, risk):
| | Low noise symmetric | Low noise skew | High noise symmetric | High noise skew |
|---|---:|---:|---:|---:|
| RBF | 0% | 1.04% | 8.08% | 20.00% |
| rational | 0% | 0% | 11.43% | 27.08% |

The combined high noise / shifted support condition is the clearest
failure pattern; this is descriptive, not causal identification of an
interaction. Each cell 144 worlds, class-specific thresholds fitted on
development; risk conditional on acceptance, not all worlds. Distinct
stress families across splits confound aggregation of challenge scores.
Both classes supplied by investigator; not autonomous invention.
Qualify new methods prospectively on a factorial design rather than
loosening the gate. Seed-cluster bootstrap is descriptive, not a
general distribution-free risk bound. Abstain-all has undefined risk.
