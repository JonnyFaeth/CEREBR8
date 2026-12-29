# 021 — adaptive disconfirmation: joint FAIL

[Prospective protocol](RESEARCH_PROGRAM_021_023.md);
[summary](../../experiments/rra/rra021/summary.json);
raw lossless CSV in ordered [part 1](../../experiments/rra/rra021/worlds.part01.csv.xz)
and [part 2](../../experiments/rra/rra021/worlds.part02.csv.xz).
2,304 synthetic worlds, 18,432 policy/gate rows; 54 paid labels per
policy, four fitted candidate models, equal label budget.
One candidate primary model (class supplied), three alternatives; query
locations chosen without labels, 3 per quadrant; frozen or independently
development-calibrated threshold, no refitting after querying.

Evaluation fixed 012 threshold (risk / in-library coverage):
| Query policy | cubic | wave |
|---|---:|---:|
| random | 8.63% / 87.50% | 2.72% / 95.83% |
| variance | 1.52% / 51.30% | 1.14% / 91.15% |
| consensus | 13.03% / 97.92% | 3.47% / 97.66% |
| disagreement | 2.44% / 53.39% | 1.11% / 94.01% |

Development-calibrated policy evaluation:
| Query policy | Cubic risk / coverage | Wave risk / coverage |
|---|---:|---:|
| random | 5.26% / 74.22% | 1.93% / 94.27% |
| variance | 5.78% / 76.56% | 1.36% / 95.83% |
| consensus | 8.92% / 81.77% | .96% / 81.51% |
| disagreement | 6.23% / 75.26% | 1.37% / 95.05% |

All evaluation stress rejection 100%; disagreement seed-bootstrap
upper risks 7.89% / 2.23%. Calibration disagreement risk 5.48% cubic,
5.03% wave (both exceed 5%); evaluation cubic risk also exceeds 5%
and random comparator. All dev gates eligible, thresholds selected
before heldout: cubic random .9, variance 1.6, consensus .8,
disagreement 1.5; wave 1.0,1.4,.8,1.2. Wave variance alone passed
each split, but it was not primary joint hypothesis. Do not promote.
High-noise skewed-support cubic disagreement evaluation risk 26.8%,
coverage 58.3%, despite low-noise cells 0% risk. Target bottleneck
remains joint shift. Fixed disconfirming queries reduce false acceptance
at cost of valid admission; dev thresholds recover coverage but lose risk.
No independent replication or statistical guarantee.
