# RRA-025 — source-inclusive budget transfer

**Decision:** related-target transfer subgate **PASS**; family robustness, verification **FAIL**; counted budget **PASS**; overall H25 **FAIL**. This narrows the CEREBR8 memory hypothesis: the reusable source representations improved related predictions under a genuinely equal counted source-inclusive label and fit budget on these synthetic worlds. We cannot treat archived representations as reliable beliefs or recommend production autonomous self-updates.

[Protocol](PROTOCOL_025.md) and code frozen before planned evaluation on GitHub commit `be135008f6665e4992f1f1c8257c317279def393` (local `6dd47e5`). Four development and eight evaluation blocks, 16 independent source worlds and 32 target worlds per block, six paired policies. 192 source-world rows, 2,304 target-policy rows (384 distinct target worlds, including 256 evaluation worlds). Source and target worlds have separately seeded independent coefficients/point samples but deliberately related families. These are not 2,496 independent units or external replications. Experimental evaluation units are eight held-out seed blocks; paired bootstrap is descriptive conditional on these families.

## Prediction, transfer and negative control

All policies had 126 total paid labels and 64 fitted candidates per target when amortizing source costs across 32 target worlds. Empty archive policies spend saved source budget on actual extra target labels and fits. Each evaluation policy has 128 related worlds and 256 total worlds.

| Policy | Dev related NRMSE | Eval related NRMSE ↓ | Eval related raw RMSE ↓ | Exact AST / 128 |
|---|---:|---:|---:|---:|
| Empty random | .8193 | .8184 | .3410 | 1 |
| Empty disagreement | **.7985** | .7904 | .3288 | 1 |
| Sham random | 1.0597 | .9974 | .4141 | 1 |
| Sham disagreement | .9853 | .9851 | .4093 | 0 |
| Memory random | .6984 | .5750 | .2181 | 29 |
| Memory disagreement (primary) | .6814 | **.5740** | .2186 | 29 |

The strongest control selected using **development only** was empty disagreement. Memory disagreement improved related NRMSE 27.38% versus that matched control (95% block-bootstrap descriptive percentile interval [10.87%, 41.81%], eight paired blocks), clearing the ≥10% and interval-lower-bound >0 criteria. Memory disagreement versus equal-size sham disagreement improved 41.73% [26.12%, 54.50%]. Against memory random, incremental improvement was just 0.18% [−5.53%, 3.98%]. This supports the reusable-source contribution much more than disagreement-specific acquisition. However, numerical probe agreement and canonical exact AST counts are diagnostics, not general symbolic equivalence. True-family design makes related transfer plausible by construction; independent external families still need testing.

| Family (64 evaluation worlds each) | Empty disagreement | Memory disagreement | Relative interpretation |
|---|---:|---:|---|
| Related sin | .5800 | .5698 | 1.76% better |
| Related tanh | 1.0008 | .5782 | 42.22% better |
| Unrelated | 1.0613 | 1.2982 | **22.32% worse**, violates 10% non-degradation limit |
| Rational stress | 1.1074 | 1.0927 | 1.32% better |

Both related families improved, but the unrelated family failed the frozen robustness gate. The source archive is useful **selectively**, not a universal enhancement, and empty search spends more target-specific resources.

## Actual retrieval and accounting

Twenty-nine of 192 source models passed noisy gate admission, but five admitted models were incorrect by evaluator truth. Archives held 0–8 unique subtrees; one development block had an empty learned and sham archive, and all were retained and charged. Evaluation primary had mean 3.375 archived expressions and selected a directly retrieved or archive-mutated candidate in 50/128 related worlds, 39.1%; a compound archive subtree was present in 55.5% of selected related representations. Actual retrieval origin is logged separately from incidental subtree presence. The equal-size sham sampled nonwinning source candidate subtrees without access to truth; it is not necessarily useless.

| Primary / control resource | Memory disagreement | Empty disagreement |
|---|---:|---:|
| Paid online labels per world | 84 | 126 |
| Fitted online candidates | 32 | 64 |
| Amortized offline labels per world | 42 | 0 |
| Amortized offline fitted candidates | 32 | 0 |
| **Total paid labels** | **126** | **126** |
| **Total fitted candidates** | **64** | **64** |
| Mean total AST-node-row proxy work | 17,765 | 35,259 |
| Mean total process CPU seconds | .00288 | .00372 |

Process timings exclude external simulator generation and evaluator; measured in the same host with one BLAS thread. CPU/AST work was lower on average for this particular archive policy, but no exact CPU work matching occurred. Counts include source cost, whereas online counts alone do not. Cost horizon is fixed at 32 targets. End-to-end counts, actual process CPU and AST proxy are separately reported in raw rows; process time is non-deterministic and cannot justify portable speed claims. In a deployment where tasks are unrelated or fewer than 32, source expense and negative transfer may erase savings.

## Verifier and joint gate

| Policy | Accepted / 256 | Wrong / admitted | In-library admission / 192 | Stress reject / 64 |
|---|---:|---:|---:|---:|
| Empty random | 29 | 7 (24.14%) | 29 (15.10%) | 64 |
| Empty disagreement | 32 | 13 (40.63%) | 32 (16.67%) | 64 |
| Sham random | 15 | 4 (26.67%) | 15 (7.81%) | 64 |
| Sham disagreement | 18 | 10 (55.56%) | 18 (9.38%) | 64 |
| Memory random | 57 | 4 (7.02%) | 57 (29.69%) | 64 |
| Memory disagreement | 56 | 3 (5.36%) | 56 (29.17%) | 64 |

The primary's risk of 3/56 (5.36%) narrowly misses the ≤5% point threshold, its descriptive 95th percentile block bootstrap upper risk is 15% (required ≤10%), and coverage is 29.17% (required ≥70%). Zero unrelated admissions (required ≥5/family) is especially consequential; 100% stress rejection does not imply reliability. Numerical agreement and selection are not admission. Joint H25 remains failed; do not promote this verifier or enable trusted production knowledge revision.

## Data, replay and next decision

All 2,304 target-policy rows and 192 source rows plus the 12 archives, full summary and same-host replay check were preserved in `experiments/rra/rra025/`. [Summary](../../experiments/rra/rra025/summary.json), [replay check](../../experiments/rra/rra025/REPLAY_CHECK.json). Raw candidate sequence digest and explicit retrieval paths retained, source provenance retained, all failures/admissions accounted. After a second execution to a separate directory, **all non-timing fields exactly matched** for every row, archive block and summary; see `scripts/reproduce_rra025.py`. Two toy tests pass. Timing differences excluded by explicit field rule; this is reproducibility within one environment, not independent verification or external replication.

Next, test whether reversible memory can detect and retract contaminated entries and suppress relatedness errors, not simply add more entries. The 025 observation is specifically about **bounded symbolic transfer under source-inclusive resource accounting** in a designed synthetic setting, not consciousness, autonomous scientific discovery, generalized reality access, or demonstrated cognitive augmentation. Robustness, calibrated selective risk and external-memory transfer still require genuinely unseen benchmark families and independent evaluators.
