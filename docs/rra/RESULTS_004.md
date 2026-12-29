# RRA-004 — active observation and controlled dynamics

**Primary H4: NOT MET.** The full-disagreement policy achieved 100% exact heldout trajectory+transition accuracy and 10.59% fewer acquired observations than random; the gate required either >=15 pp accuracy gain or >=20% fewer observations (and comparable accuracy). Random was already 97.92% accurate, so gain was 2.08 pp. We retain the failed threshold.

| Policy | Accuracy in catalog (144 systems/each) | Mean observations | Mean model-table accesses |
|---|---:|---:|---:|
| Passive | 23.61% | 5.47 | 230 |
| Random | 97.92% | 5.31 | 200 |
| Sampled disagreement | 100% | 4.86 | 646 |
| Full disagreement | 100% | 4.75 | 2,134 |
| Plain catalog / full disagreement | 50% | 3.65 | 694 |

- Library transfer: with full disagreement, expanded model catalog solves 72/72 macro/composed systems, versus 0/72 in the primitive-only catalog. Both models solve 72/72 primitive systems. This isolates coverage on deliberately selected simulated in-catalog tasks, not general scientific discovery.
- Full search pays substantially more prediction comparisons. Sampled disagreement preserves 100% in this experiment, using about 70% fewer table accesses than full. Random is surprisingly competitive when observations are cheap.
- All 24 random-table and 24 OOD systems per policy abstained (no accepted invalid models).
- 6 seeds x 32 systems x 5 policies = 960 evaluations; first builds a library from synthetic foundation tasks. Candidate-table construction is precomputed and logged in summary; per-world access count is not physical runtime, compute energy or monetary cost.
- Gate is one distinct remaining modeled transition table plus 2 separate validation observations. Independent heldout test includes 24 transition pairs and 3 six-step trajectories. Test inputs and outputs never drive selection. Since finite domain/known transition family is highly constrained, evidence does not generalize to real dynamics or neural systems.

## Why v0.5?
No one selection strategy dominates every resource constraint. Random expends less inference work, while full and sampled queries reduce observation needs. This motivates a measured, contextual strategy selector, not blindly escalating sophistication. H4 not met is precisely why cost-aware adaptation is a meaningful next test. The selector will be judged against strong static policies and frozen learned behavior, not a weak passive-only baseline.

Reproduce: `python -m cerebr8.cli rra4 --output experiments/rra/my_rra004`. Full summary and per-world log in `experiments/rra/rra004/`.
