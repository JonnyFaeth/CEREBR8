# RRA-011 — audit-aware strategy selection, exploratory pilot
**H11 not met; not eligible for promotion regardless of result (H10 failed).**
[Pre-evaluation protocol](RESEARCH_PROGRAM_009_011.md).
Six seeds, four delay/shift cells, 32 calibration and 48 evaluation
tasks per cell; five policies. 9,600 policy-world-condition records,
1,152 evaluation records per policy; shared streams across delay cells,
not independent observations.

| Policy | Correct accept | Wrong accept | Justified abstention | Mean evaluator loss | All-stream total evaluator loss |
|---|---:|---:|---:|---:|---:|
| Random | 61.46% | 10.76% | 26.04% | 20,280.83 | 36,272,384 |
| Sampled | 72.74% | 3.82% | 22.74% | 24,023.86 | 44,085,664 |
| Full | 74.31% | 2.78% | 22.74% | 44,201.49 | 82,726,704 |
| Frozen | 64.15% | 9.29% | 25.00% | 21,015.01 | 40,210,784 |
| Adaptive | 64.24% | 9.20% | 25.00% | 21,156.15 | 40,373,376 |

Adaptive incurs 4.32% greater evaluator loss than best fixed random under
the specified penalties and 0.67% greater than frozen. Correct accept
+2.78pp and wrong accept -1.56pp vs random meet corresponding safety
components. All-stream loss fails; worst factorial cell +4.73% (passes
<=5% cell bound). Adaptive picks random 887 and sampled 265 times,
none full. For all four cells random has lowest fixed loss; adaptive
relative loss (no shift/no long delay, no shift/long delay, shift/no
long delay, shift/long delay) +4.73%, +3.95%, +4.66%, +3.94%.
No claim of improvement, or that delay or shift caused overall deficits.

Audit-vs-latent success disagreement: random 9.72%, sampled 4.51%, full
2.78%, frozen 8.68%, adaptive 8.25%. This quantifies an imperfect
feedback proxy. Evaluation stress all 288 per policy failed true
predictive criterion; adaptive justified rejection 260/288 (90.28%),
wrong acceptance 28/288. Audit loss differs from independent evaluator
loss; the policy only sees delayed audit loss, never latent evaluation.
The choice of penalty and resource proxy is normative for this benchmark;
random is cheapest under these weights, not generally most reliable.
Sampled/full have better correct-acceptance and lower wrong-acceptance
rates but higher costs. We do not retune penalties based on test outcomes.
Fixed observation count means this is a strategy-quality/cost comparison,
not demonstrated adaptive observation-budget selection. No automatic
policy promotion.
[Lossless raw CSV gzip](../../experiments/rra/rra011/worlds.csv.gz),
[summary](../../experiments/rra/rra011/summary.json).
