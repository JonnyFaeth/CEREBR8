# REA-030 — Representation laboratory: results

**2026-12-29. Joint gate FAILED (6/8 subgates pass).** Frozen [protocol](PROTOCOL_030.md) and source at [GitHub pre-evaluation commit](https://github.com/JonnyFaeth/CEREBR8/commit/01b80d2eb944d1748e46ba123c3fddbcb3cabccb). See [archive](../../experiments/rea/rea030/summary.json), [1,280 rows](../../experiments/rea/rea030/runs.csv), [world manifest](../../experiments/rea/rea030/worlds.jsonl.gz). These are 160 simulated worlds with dependent arm/budget rows, not 1,280 independent experiments.

## Primary predeclared clean low-rank pool

64 worlds, two nested budgets (24/48), 2,048 evaluation predictions per policy. Lower error and work better; wrong admissions divided by admitted items; forced error includes rejected items.

| Policy | Forced error | Coverage | Wrong / accepted | Mean counted work |
|---|---:|---:|---:|---:|
| Raw direct | 13.48% | 71.24% | 0/1459 | 10,057.31 |
| Raw + support | 13.48% | 71.24% | 0/1459 | 10,915.56 |
| Random coordinates | 42.87% | 18.51% | 14/379 | 3,541.91 |
| Adaptive coordinates | 13.82% | 71.24% | 0/1459 | 3,815.95 |

Relative savings vs direct + support **65.04%** (world-cluster descriptive paired 95% interval 64.91–65.17%), vs raw **62.06%** (61.90–62.21%). Adaptive is 7.74% more costly than random coordinates, which are not accuracy/coverage matched. Adaptive forced error rises 0.34 percentage points vs direct + support, within predeclared 1pp bound. Clean supported admission masks exactly match direct; no wrong admissions in these particular synthetic settings. At rank8/budget24 none of the adaptive or direct predictions are identified; aggregate coverage is not universal. At rank6/budget48 512/512 heldout identified; rank8/budget48 507/512. Off-span stress admitted 0/2,048 clean checks. This is a limited demonstration of the value of discovering a lower-dimensional coordinate system rather than a demonstration of autonomous invention of a novel algebra, and operation counts are not actual processor time.

| Predeclared subgate | Result |
|---|---|
| >=20% proxy work reduction with positive lower bound | PASS |
| Forced error no worse than +1pp | PASS |
| Coverage no worse than -1pp | PASS |
| Clean coverage >=50%, risk <=5% | PASS |
| <=10% full-rank overhead vs raw | FAIL: worst +25.23% |
| No clean off-support admissions | PASS |
| Hash coverage <=10% at both budgets | PASS: 9.38%, 0% |
| Noisy coverage >=50%, risk <=10% at both budgets | FAIL: 22.27% coverage, 56/114 wrong at 24 labels; zero admitted at 48 |

Hash gate **is not a safety result**: at 24 labels 27/48 admitted predictions were wrong (56.25% conditional risk). At 48 labels most random labels contradict the model; zero admissions gives undefined risk. Noisy controls expose a similar limitation. No domain-independent guarantee follows from identifiability within an assumed hypothesis class. Full-rank raw + support equals adaptive work/predictions; the extra support measurement is not always worthwhile. A learned gate that must itself spend resources needs testing versus no-discovery baseline, under actual end-to-end timing/compute rather than the proxy.

## Interpretation

The embedding deliberately has exact low-rank linear structure, and the degree-2 candidate grammar is closed under the learned linear projection, so a clean advantage is mathematically expected and appropriately positive-control evidence. The empirical result quantifies work and cost/coverage boundaries for this implementation. All work counters omit some real overhead; full rank has 16-dimensional projected space, no compression. No new observations are created by changing coordinates. No P=NP, perception, physical or brain claim. Before broadening, reproduce on independent generators and non-GF(2) tasks and use robust model checking/explicit unknown hypotheses rather than assuming consistency establishes truth.
