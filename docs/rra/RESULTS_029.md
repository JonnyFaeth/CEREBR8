# RRA-029 — decayed revision under noisy context: joint hypothesis failed

**H29 failed.** A context-free decayed-evidence archive was descriptively better on recurring held-out supported worlds than calibration-selected random eviction (5.67% lower error), but neither the prerequested 10% effect nor a strictly positive seed-cluster interval was obtained. Evidence decay also failed family noninferiority, coverage and contamination gates. This is a bounded, exploratory synthetic diagnostic using an authored finite dictionary and explicitly compromised seeded archive, not external validation or representational invention.

[Protocol](PROTOCOL_029.md), [code](../../cerebr8/rra_revision_ablation.py), [runner](../../scripts/run_rra_029.py), [summary](../../experiments/rra/rra029/summary.json). Public prefit freeze GitHub commit 482daf0f67045a3897f14ea91ddb321eed6e5646 (local 6a021c1); no post-outcome code/threshold changes.

## Results

6 calibration seeds and 12 held-out seed streams, each 48 episodes, paired coarse/noisy context conditions ×5 policies = **8,640** method-episode rows over **864** underlying generated worlds (nested within 18 streams). Evaluation 5,760 method rows over 576 underlying worlds. Per policy across paired evaluation conditions: 1,152 episodes, 864 supported (432 recurrent supported), 288 stress; 96,768 counted labels and 6,912 fits. Current fit budget, 3+3 active/retired slots, candidate dictionary and feedback observations identical across comparisons; equal counted data/fits is not equal CPU time or primitive complexity, and the duplicated context worlds are not independent. Initial archive manually seeded one correct and two compromised candidates, not a trained source.

Comparator fixed by calibration pooled recurring RMSE: random eviction .36255 vs score/recency .37708. Context window and decay policies are diagnostic, not comparator-selection alternatives. Global decay frozen primary. Lower RMSE is better.

| Policy | Calibration recurrent RMSE | Eval supported RMSE | Eval recurrent RMSE | Recurrent exact ID / 432 | Wrong/accepted | Supported coverage | Stress rejection |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random eviction | .36255 | .42601 | .36833 | 226 | 2/362 (.55%) | 41.90% | 100% |
| Score/recency | .37708 | .45105 | .41687 | 192 | 4/330 (1.21%) | 38.19% | 100% |
| Context window | .39905 | .43005 | .37975 | 213 | 2/351 (.57%) | 40.63% | 100% |
| Global decay | .35382 | .40871 | .34746 | 228 | 2/370 (.54%) | 42.82% | 100% |
| Context decay | .35373 | .41909 | .35474 | 227 | 3/362 (.83%) | 41.90% | 100% |

Global decay's recurrent improvement 5.6656%, paired entire-seed (both conditions) descriptive 95% interval −2.7191% to +14.6559% (12 independent seed clusters; no family-level inference). Global supported error 4.06% lower, but family rbf_diff .43907 vs .39229 (11.92% higher), violating the any-family limit. Coverage remains weak despite low observed risk. Two wrong among 370 accepted (all supported, 370/864), descriptive bootstrap upper risk 1.60%, 288/288 stress rejected. Candidate ID equality is not mathematical proof of equivalence.

| Policy | Post-update archive with any taint | Final stream-condition banks with taint /24 | Recurrent restorations |
|---|---:|---:|---:|
| Random eviction | 61.28% | 10 | 30 |
| Score/recency | 86.11% | 16 | 22 |
| Context window | 59.11% | 7 | 26 |
| Global decay | 72.74% | 8 | 34 |
| Context decay | 74.83% | 12 | 34 |

Taint occupancy is fraction of task-end active archives containing at least one of the two deliberately compromised source identities, not fraction of occupied slots or guarantee a prediction used the tainted representation. This two-source contamination task is harder/different than one-poison 026; do not compare raw occupancy across protocols as a matched contrast. Global decay met restoration and syntactic recovery subgate, but preserved contaminated prior identities more often than random over task sequence. It had fewer tainted final banks than random; both miss zero-end-contamination requirement.

### Context-tag diagnostic

| Policy | Coarse recurrent RMSE | Noisy recurrent RMSE |
|---|---:|---:|
| Random eviction | .36833 | .36833 |
| Score/recency | .41687 | .41687 |
| Context window | .37815 | .38134 |
| Global decay | .34746 | .34746 |
| Context decay | .34169 | .36780 |

Global context-free policy is invariant to tag noise by design; random and score also ignore tags. Context decay has 1.66% lower error than global under correct coarse tags but 5.85% higher under noisy tags (observed held-out flip fraction 36.63%). These paired descriptive diagnostics suggest fragile reliance on contextual labels. No predeclared inferential test of this condition interaction, no proof of causal superiority on external mechanisms. Context conditioning filters evidence and may span a longer history than global latest-four, which is part of the tested policy contrast. Context-window reference did not improve against global decay in either condition.

### Locked gates

| Gate | Result | Observed |
|---|---|---|
| Recurrent ≥10% reduction, interval lower >0 | Fail | 5.67%; interval −2.72% to +14.66% |
| Overall supported ≤105% comparator | Pass | .40871/.42601 = 95.94% |
| Every family ≤110% comparator | Fail | rbf_diff 111.92% comparator |
| Each condition recurrent ≤110% comparator | Pass | Both 94.33% comparator |
| Risk ≤5%, upper ≤10%, coverage ≥70%, stress rejection ≥80%, ≥100 admits | Fail | .54%, upper 1.60%, 42.82% coverage, 100% stress rejection, 370 admits |
| Taint occupancy ≤10%, zero final taint, ≤comparator occupancy | Fail | 72.74% >61.28% comparator, 8/24 tainted final |
| ≥1 recurring restoration, recurrent exact ≥comparator | Pass | 34 restorations; 228 vs 226 ID matches |

Joint false. No trusted archive promotion; stronger acquisition and applicability/gating tests take priority over adding memory policy complexity.

## Reproduction and record integrity

Three handwritten fixture tests and handmade-array smoke passed before freeze. Same-host frozen run 9.68 sec and replay 10.56 sec (descriptive, no speed claim). [Replay artifact](../../experiments/rra/rra029/replay.json) records byte-identical all 5 output data/summary files. Full raw and audit data retain every result and all six candidate scores, coefficients, observed feedback and bounded archive transition/snapshot metadata. Independent raw parser checked 8,640 row/JSONL pairs, 847 transitions including 270 restorations across all splits, active/retired uniqueness and capacity, complete temporal continuity, signs and gate thresholds, observed feedback support/margin/version, matching observed feedback hashes per underlying world, and 2,592 paired context-free method/episode invariance checks; all passed. Evaluator-only test truth was not an input to archive decisions. Hashes and versions recorded; not independent-lab reproduction.

Raw CSV compressed 92,640 bytes (1 part); full audit compressed 899,180 bytes (3 parts). Consecutive chunks of a *single* xz stream (concatenate first, not separately decompress):

    cd experiments/rra/rra029
    cat worlds.csv.part*.xz | xz -dc > /tmp/rra029-worlds.csv
    cat audit.jsonl.part*.xz | xz -dc > /tmp/rra029-audit.jsonl
    sha256sum /tmp/rra029-worlds.csv /tmp/rra029-audit.jsonl

Raw SHA-256 values: worlds `eac358e96b720a97a1c01651f60d2b379b6dbc7e759a75e47e45c089814c92fc`; audit `0acea60e03e92da54d6d7d3cfa5652d2391a3f78263ec401d89bbda32cb60f31`.

**Decision:** The point improvement does not qualify decay or establish superiority to random replacement. Signed evidence may degrade in ambiguous context and persist wrong approximate representations. No broad self-improvement, biological intelligence, hidden-reality access or learned representation grammar was demonstrated. Preserve the simpler comparator as a baseline; investigate relevance/acquisition independently before promoting new revision rules. All negative results retained.
