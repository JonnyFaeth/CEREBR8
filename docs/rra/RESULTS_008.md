# RRA-008 — delayed contextual metareasoning
**H8 not met.** [Prospective protocol](RESEARCH_PROGRAM_006_008.md).
Six seeds, 288 calibration and 576 evaluation tasks per policy, 5,184
policy-world records. Evaluation includes 120 stress tasks per policy.

| Evaluation policy | Verified accuracy | Mean actual cost | Mean penalized cost |
|---|---:|---:|---:|
| Fixed random | 13.54% | 12,894.38 | 29,665.21 |
| Fixed sampled | 61.98% | 17,878.89 | 24,892.78 |
| Fixed full | 67.01% | 37,060.35 | 43,240.90 |
| Fixed sparse | 13.72% | 14,830.88 | 31,532.27 |
| Frozen learned | 35.76% | 15,221.02 | 27,339.08 |
| Adaptive delayed | 35.59% | 15,293.65 | 27,446.43 |

Adaptive cost was 10.26% greater than sampled on the penalized objective
and 0.39% greater than frozen; verified accuracy was 26.39 pp less
than sampled and 0.17 pp less than frozen. All-stream cumulative
penalized loss including calibration: best fixed sampled 23,567,090;
adaptive 26,592,852; frozen 26,531,020. Adaptive does not meet the primary
cost, accuracy, or all-stream joint gates. Mean unpenalized cost is lower
than sampled but at much poorer accuracy; do not confuse objectives.
The fixed full policy has greatest accuracy but much greater cost.

Adaptive selected random 277, sampled 265 and sparse 34 times in evaluation;
frozen selected random 302, sampled 267 and sparse 7. Neither selected full
during evaluation. Calibration adaptive/frozen same (48.26% accuracy);
sampled baseline was 78.47%. Stress acceptance: 5/120 each for sampled,
full, frozen, adaptive; random 3/120, sparse 6/120. All stress predictions
incorrect. Total wrong acceptances on evaluation: adaptive 21, sampled 17,
frozen 21. The validation penalty rewards acceptance, not correctness
beyond the validation set; it can incentivize accepting an incorrect
world-model. This structural issue needs a separate uncertainty-aware
loss/feedback experiment. The observed action allocations and costs
are not a causal attribution to exploration or delay; selector uses only
two declared context variables, and there is no delay ablation. No regret
guarantee is claimed for this finite shifted stream. No code rewrites,
test-result access or policy promotion.

The raw CSV is gzip-compressed losslessly for repository size.
[Raw CSV (gzip)](../../experiments/rra/rra008/worlds.csv.gz) and
[summary](../../experiments/rra/rra008/summary.json). Reproduce:
`python -m cerebr8.cli rra8 --output experiments/rra/replication008`.
For all three, `python scripts/reproduce_rra678.py` checks row-by-row
deterministic non-timing results and summaries; it is not external replication.
