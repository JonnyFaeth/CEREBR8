# REA-033B — Value of information: results

**2026-12-29. Joint gate FAILED (3/7).** [Pre-development source/protocol commit](https://github.com/JonnyFaeth/CEREBR8/commit/1efa917a1bdd3c2d502559f636ce917011dc7c24), [development lock committed before evaluation](https://github.com/JonnyFaeth/CEREBR8/commit/7dbc686885a7b0ae4717ed4ddfd41de86533f5d8). Alpha **0.03**, BALD locked strongest development comparator (tie entropy, alphabetical). 56 dev worlds (672 dependent policy/weight rows); 168 eval worlds (1,344 dependent policy-world rows). 24 acquisition labels plus 8 reserved verification labels per policy. All eight policies use the same inference and verification rules. New 6-bit synthetic generator; no independent external authored evaluator/replication. [Frozen protocol](PROTOCOL_033B.md), [dev lock](../../experiments/rea/rea033b_dev/lock.json), [evaluation summary](../../experiments/rea/rea033b/summary.json), [worlds](../../experiments/rea/rea033b/worlds.jsonl.gz), [library](../../experiments/rea/rea033b/library.json), [ordered outcome archive manifest](../../experiments/rea/rea033b/runs_archive.json). Concatenate numbered gzip parts in manifest order to restore exact original compressed run ledger; audit supports split format; replay verified original bytes/records before splitting. No loss of query events.

## Primary structured pool (120 worlds, 2,880 test states per policy)
| Policy | Forced error | Brier | Coverage | Wrong/admitted | Mean repeats of 24 | Median ms |
|---|---:|---:|---:|---:|---:|---:|
| BALD | 10.21% | .08127 | 51.63% | 0/1487 | 2.33 | 17.63 |
| predictive entropy | 10.21% | .08127 | 51.63% | 0/1487 | 2.33 | 17.9 |
| hybrid | 12.05% | .08766 | 49.58% | 5/1428 | 5.76 | 28.80 |
| Brier VOI | 12.29% | .09036 | 49.79% | 15/1434 | 5.33 | 28.28 |
| random distinct | 12.36% | .08984 | 46.15% | 8/1329 | 0 | 1.87 |
| random mixed | 16.22% | .1166 | 39.10% | 15/1126 | 6.91 | 1.9 |
| random paired repeats | 19.24% | .1339 | 27.08% | 18/780 | 12 | 1.9 |
| group/rate diagnosis | 26.04% | .16227 | 19.20% | 0/553 | 12.18 | 16.43 |

Hybrid relative Brier improvement over locked BALD **-7.87%** (worse; paired descriptive 95% interval -23.28% to +5.55%). Primary gain failed; also .00639 worse than best eval baseline, exceeding .005 noninferiority margin. In this assumed homogeneous symmetric-noise model, conditional noise entropy H(Z|latent hypothesis,p) is independent of query state, so BALD and entropy rankings are exactly equivalent; observed identical queries/outcomes. These are two algorithmic expressions, not independent competing findings. Time median paired ratio hybrid/BALD over all 168 worlds **1.6518**, replay 1.6454, fails <=1.2. Random-distinct produces nearly the hybrid's prediction quality at far lower wall time: important competing approach. Time is host-specific warmed execution including all acquisition scores; common table setup excluded. All methods update same number of candidate+rate likelihood terms, not same total compute. No latency savings claim.

## Secondary finding — diagnostic vs predictive information
Across homogeneous families including outside/negative controls, estimated rate MAE hybrid .03881 vs BALD .08864 (56.2% lower descriptive). Diagnosis-only .03507 was still better on this secondary endpoint but had worst structured prediction Brier and little coverage (19.20%). Hybrid's default repeat count increased in noisy familiar/broad cases (8.54/8.29) vs clean known/broad (1.46/3.12). BALD repeats 3.00/3.08 noisy. This indicates an information-allocation tradeoff: repeat/diagnostic questions can estimate observation noise while not maximizing predictability on new states. Not independently validated, noise grid includes simulated noisy p; homogeneous noise model misspecified for heterogeneous worlds (excluded in noise MAE). No proof improved measurement of model adequacy in general.

## Stress and selective prediction
| Family | Hybrid forced error | Hybrid coverage | Hybrid wrong/admitted | BALD forced error | BALD coverage |
|---|---:|---:|---:|---:|---:|
| Base clean | 0.00% | 98.44% | 0/567 | 0.00% | 98.44% |
| Base noisy | 16.84% | 27.08% | 0/156 | 18.40% | 40.62% |
| Broad clean | 3.12% | 93.40% | 0/538 | 0.35% | 99.13% |
| Broad noisy | 21.53% | 10.76% | 2/62 | 20.83% | 15.80% |
| Heterogeneous | 18.75% | 18.23% | 3/105 | 11.46% | 4.17% |
| Beyond broad | 26.39% | 7.12% | 0/41 | 16.32% | 7.12% |
| Random | 48.61% | 0% | 0/0 | 52.43% | 0% |

Hybrid outside grammar 41/576 admitted, none wrong; BALD 2/41 wrong, random distinct 16/205 wrong. Hybrid forced prediction error much worse than BALD on structured beyond library; low coverage suppresses false admissions, not broad understanding. Null posterior mass on beyond broad average .805 hybrid vs .430 BALD; random .993 vs .659. Hybrid overqueries random world repeats (15 of 24) to estimate noise rather than predicting unpredictable held-out labels. Every method admits zero random-world predictions in this test; conditional risk undefined, no guarantee. New model null+verification was not ablated, so cannot attribute all random rejection solely to null or compare 033 directly (changed world generator, library, inference, data and labels). Pooled noisy familiar/broad hybrid Brier .143915 vs BALD .140333, difference +.00358 within .005 predeclared tolerance. Heterogeneous observation process violates model assumptions, and coverage tradeoffs differ by family.

| Prespecified gate | Result |
|---|---|
| Structured Brier reduction >=5%, lower interval >0 vs dev comparator | FAIL |
| Brier within .005 of strongest eval comparator | FAIL |
| Structured coverage >=50%, risk <=10% | FAIL (49.58%, .35% risk) |
| Noisy Brier within .005 of comparator | PASS |
| Random coverage <=10% | PASS (0%) |
| Beyond coverage <=10% | PASS (7.12%, 0/41 wrong) |
| Median paired warm time ratio <=1.2 | FAIL |

**Interpretation:** diagnostic information valuable for estimating a latent noise parameter but not automatically beneficial for downstream predictive utility. Simple predictive uncertainty and random novel observations remain strong comparators. Adding the unknown model and verification produced strong negative-control rejection in this synthetic setup but not general reliable epistemic awareness. Do not treat low coverage as sufficient success. See [decision](RESEARCH_DECISION_033B.md).

## Reproducibility
106 unit tests pass. [Same-host replay](../../experiments/rea/replay_033b.json) exact for dev archive+lock, eval worlds/library and 1,344 non-timing eval rows. Independent calculation implementation (does not import learner) [audit](../../experiments/rea/audit_033b.json), `python scripts/audit_rea033b.py --output /tmp/audit-033b.json`: verifies all 2,016 dev/eval policy/weight rows, 48,384 query events, 64,512 final probabilities including verify, development lock, outcome accounting; recomputes 70 sampled active acquisition choices using two hypothetical posterior updates instead of covariance. Not a full independently replicated trial; sampling of score objectives explicitly limited to 2 stages in one first eval world per family per active policy. Deterministic replay all rows. Independent evaluation and real-world data still outstanding.
