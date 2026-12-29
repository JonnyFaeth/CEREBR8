# REA-031 — Evidence-seeking: results

**2026-12-29. Joint gate FAILED (3/7 subgates pass).** Frozen [protocol](PROTOCOL_031.md), [GitHub pre-evaluation commit](https://github.com/JonnyFaeth/CEREBR8/commit/01b80d2eb944d1748e46ba123c3fddbcb3cabccb). [Summary](../../experiments/rea/rea031/summary.json), [2,048 checkpoint rows](../../experiments/rea/rea031/runs.csv), [8,192 query events](../../experiments/rea/rea031/trace.jsonl.gz), [128 worlds](../../experiments/rea/rea031/worlds.jsonl.gz), [1,416 deduplicated candidate truth tables](../../experiments/rea/rea031/library.json). Trace rows are repeat/within-world events, not additional independent observations.

## Predeclared primary endpoint (8 observed labels)

64 clean in-library/skewed worlds, 4,096 heldout predictions per policy. Candidate truth belongs to library, no label corruption.

| Policy | Forced error | Coverage | Accepted risk | Mean incremental work |
|---|---:|---:|---:|---:|
| Random | 16.63% | 20.61% | 0/844 | 4,784 |
| Space-filling | 15.60% | 26.83% | 0/1099 | 6,066 |
| Random disagreement | 17.09% | 17.21% | 0/705 | 20,930 |
| Balanced disagreement | 16.14% | 34.28% | 0/1404 | 20,930 |

Relative balanced gain vs random +2.94% (paired cluster 95% interval -9.32 to +14.05%), vs random disagreement +5.57% (-6.70 to +16.30%), vs spacefill **-3.44%** (-18.05 to +8.80%). All miss 10% + positive lower bound. At 8 labels balanced has greatest selective coverage, but misses 70% requirement. Not a computational speedup: work at 8 labels is 3.45x spacefill and 4.37x random. Library construction and language-level operations are excluded, not comparable to 030 counts.

## Secondary, pre-specified later checkpoints

| Labels | Random error | Spacefill error | Random-disagreement error | Balance error | Balance coverage |
|---:|---:|---:|---:|---:|---:|
| 4 | 23.19% | 23.19% | 23.19% | 23.19% | 0.05% |
| 8 | 16.63% | 15.60% | 17.09% | 16.14% | 34.28% |
| 12 | 11.06% | 8.54% | 6.91% | 1.51% | 94.26% |
| 16 | 7.28% | 4.86% | 2.56% | 0.00% | 100% |

At 12 labels there is a descriptive **78.09%** relative forced-error reduction vs the best fixed baseline at that checkpoint (random disagreement). At 16, balance recovered the unique true candidate in 64/64 clean worlds, 4096/4096 predictions correct/admitted; random disagreement recovered unique rule in 50/64. This does not rescue the primary failure. Balance 50,278 mean work at 16 vs random 5,152 and spacefill 11,222, equal to random disagreement. This is evidence of a tradeoff between label efficiency and counted selection work in this restricted grammar. Unanimity conditional on the true deterministic hypothesis being retained logically implies correct admitted predictions: 0 errors in the clean cases is not an independently surprising result. Candidate tables generated from predefined grammar, not autonomous novel hypothesis invention.

## Misspecification and noise

| Family and checkpoint | Balance coverage | Wrong/accepted | Selective risk |
|---|---:|---:|---:|
| Out-of-library, 8 | 46.44% | 488/951 | 51.31% |
| Out-of-library, 12 | 36.96% | 382/757 | 50.46% |
| Out-of-library, 16 | 9.38% | 93/192 | 48.44% |
| Noisy, 16 | 12.50% | 67/256 | 26.17% |

Balanced querying can collapse onto a wrong hypothesis when reality lies outside its grammar or labels are noisy. Exact consistency and internal consensus are not reliable standalone verification. Even the final low out-of-library coverage does not mean the admitted predictions are reliable.

| Predeclared subgate | Result |
|---|---|
| 8-label error improvement vs every comparator >=10%, positive lower bound | FAIL |
| 8-label coverage >=70% | FAIL |
| 8-label risk <=5% | PASS |
| 16-label coverage >=85% | PASS |
| 16-label risk <=5% | PASS |
| Out-of-library coverage <=10% at 8,12,16 | FAIL |
| Noisy coverage >=50% and risk <=10% at 16 | FAIL |

## Interpretation

Classical active learning is effective under a sufficiently informative noiseless library and suitable budget. It is not broadly reliable epistemic self-improvement in this implementation. Need independently authored tasks, cost-aware selection, explicit model inadequacy checks and alternative hypothesis generation. Stress labels are deliberately synthetic random/noisy rather than a distribution of real tasks. No physical, causal discovery, cognition or complexity-theoretic claim. No outside data were collected. Freeze changed hypotheses separately; retain all gates and outcomes.
