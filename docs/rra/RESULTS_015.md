# RRA-015 — Verification does not transfer unchanged

**Primary and secondary gates FAIL.** Frozen
[protocol](RESEARCH_PROGRAM_015_017.md); [summary](../../experiments/rra/rra015/summary.json)
and lossless [rows](../../experiments/rra/rra015/worlds.csv.gz).
28 independent seed clusters, 1,344 distinct synthetic worlds,
10,752 model/budget/gate records. Ground truth is withheld from learner.
Both new six-feature libraries are supplied to the learner (not autonomously
invented); support and noise shifts stress the existing verifier.

Held-out evaluation (larger is better for coverage/rejection, smaller for risk):

| Class | Gate | Accepted-case risk | In-library acceptance | Stress rejection | Correct accepts / all | 95th-percentile seed bootstrap risk |
|---|---|---:|---:|---:|---:|---:|
| trig | old IID | 13.46% | 89.06% | 75.00% | 58.59% | 15.83% |
| trig | strict IID | 6.38% | 62.50% | 78.12% | 45.83% | 9.28% |
| trig | challenge | 10.92% | 87.50% | 89.06% | 55.21% | 13.08% |
| hinge | old IID | 14.23% | 91.02% | 84.38% | 56.51% | 17.06% |
| hinge | strict IID | 3.11% | 61.72% | 97.66% | 40.62% | 5.63% |
| hinge | challenge | 9.02% | 93.75% | 96.88% | 57.81% | 11.34% |

Primary qualification required <=5% risk, >=70% in-library acceptance,
>=80% stress rejection in every split and <=10% bootstrapped risk upper
quantile in evaluation. Both classes fail in development, calibration and
evaluation. The 12-training/6-challenge policy saves 22.22% paid labels
(42 vs 54), but evaluation risk rises to 17.07% trig and 14.22% hinge
and correct accepts drop 10.94 and 7.55 points. No promotion.

The result falsifies transfer of the fixed threshold to these changed
representation and observation conditions. It does not isolate which
cause (features, noise, support or sample scarcity) dominates; the next
ablation must separate them. Seed bootstrap is descriptive only.
