# RRA-005 — bounded adaptive strategy selection (v0.5)

**Result: H5 not met.** See the pre-evaluation [research program](RESEARCH_PROGRAM_003_005.md).
The experiment is synthetic, not independently replicated and not evidence of
consciousness or self-modifying AI.

## Results

Six seeds, 144 calibration and 288 evaluation worlds per policy; 2,160
policy-world records. All policies evaluated on identical worlds. Reported
costs are synthetic weighted units, not actual dollars, energy or FLOPs.

| Evaluation policy | Exact verified accuracy | Mean acquired observations | Mean prediction accesses | Mean actual cost | Mean penalized validation loss |
|---|---:|---:|---:|---:|---:|
| Fixed random | 269/288 (93.40%) | 5.35 | 200.07 | 2905.46 | 3565.18 |
| Fixed sampled | 288/288 (100%) | 4.87 | 638.60 | 3107.52 | 3107.52 |
| Fixed full | 288/288 (100%) | 4.78 | 2140.34 | 4553.65 | 4553.65 |
| Frozen selector | 274/288 (95.14%) | 5.16 | 366.43 | 2835.64 | 3321.75 |
| Adaptive selector | 283/288 (98.26%) | 4.94 | 657.26 | 3126.24 | 3299.85 |

H5 required at least 10% lower actual cost than the lowest-cost fixed strategy,
with accuracy within 1 percentage point, and matching or improving the
frozen learned selector. The adaptive selector instead spent **7.60% more**
than fixed random (+4.86 pp accuracy) and **10.25% more** than frozen (+3.13 pp
accuracy). Fixed sampled achieved higher accuracy and slightly lower mean
actual cost and validation loss than adaptive. No threshold was altered.

Calibration accuracy / mean actual cost: random 94.44% / 5730.53, sampled
100% / 5560.82, full 100% / 6887.99, frozen/adaptive 99.31% / 5668.14.
Evaluation shifted toward cheap observations; frozen selected random 180 and
sampled 108 times, adaptive selected random 49, sampled 221 and full 18 times.
The adaptive selector reduced validation-penalized loss compared with frozen
but did not meet the joint actual-cost and accuracy criterion. Costs and
penalties must not be conflated. In the cheap-observation stratum, random is
cheapest and sampled is more accurate; in the expensive stratum, sampled
achieves 100% accuracy at lower mean cost than random and full.

## Interpretation and limits

The online selector learns only empirical validation outcomes, not code,
test results or new objective functions. Exploration and distribution shift
are plausible contributors to the costs, but their causal contribution was
not isolated. The context has only two observation-price categories and the
action menu is three handcrafted strategies; the benchmark is finite, clean
and synthetic. Sampled disagreement is therefore the preferred reference
policy for this benchmark, not a universal optimum. The 144-model catalog
requires 13,392 setup predictions per seed; this shared setup and common
foundation-learning cost are reported separately, not included in per-task
cost. Wall time includes selection and is descriptive. No measured energy.
No independent external baseline or external replication. A subsequent study
should vary task uncertainty and resource constraints rather than tune this
benchmark after observing the result.

Raw records: [worlds.csv](../../experiments/rra/rra005/worlds.csv), [summary.json](../../experiments/rra/rra005/summary.json).
Reproduce with Python 3.10+:
```sh
python -m cerebr8.cli rra5 --output experiments/rra/replication005
python -m unittest discover -s tests -v
```
