# RRA-026 — reversible evidence-linked memory: negative primary result

**H26 failed.** The evidence-aware archive demonstrably retired and restored entries and retained the deliberately bad source prior much less often than simpler dynamic policies. However, it did not improve recurrence prediction relative to the calibration-selected comparator and failed the verification, contamination, family and recovery gates. This was a standalone, tightly bounded simulated dictionary experiment, not physical data, external validation or autonomous invention.

Protocol and executable frozen before evaluation: GitHub commit 14c486c831a7eddd8910505a635772987e03ed05, corresponding local 7fba4d9. See [protocol](PROTOCOL_026.md), [implementation](../../cerebr8/rra_revision.py), [runner](../../scripts/run_rra_026.py), and [raw summary](../../experiments/rra/rra026/summary.json).

## Results and resource accounting

12 calibration and 24 held-out seed streams, each 72 chronological episodes, crossed with four policies: 10,368 method–world rows (2,592 worlds, not independent of within-stream recurrence). Each eval method has 1,728 episodes: 1,440 supported, 288 stress, 720 recurrent supported; each pays 84 labels and six fits per episode = 145,152 labels and 10,368 fits per method. Each has capacity three active and up to three retired identities, same dictionary, ridge fit, observations, model selection and verification gate. CPU/primitive cost not matched; frozen does not use retired slots. Initial priors are manually supplied, not a learned offline archive. All outcomes retained.

Comparator selection: calibration recurrent RMSE frozen .57544, score-only .41613, random eviction .39181, reversible .42082. Random eviction therefore selected as external-to-primary comparator by frozen rule, before choosing evaluation winner. All methods used the same seeds/observations. At evaluation:

| Policy | In-library RMSE | Recurrent RMSE | First two recurring tasks RMSE | Recurrent exact IDs / 720 | Incorrect / accepted | In-library coverage | Stress rejection |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frozen | .54728 | .53969 | .52849 | 325 | 37/612 (6.05%) | 42.50% | 100% |
| Score-only | .42152 | .36622 | .41311 | 455 | 33/780 (4.23%) | 54.17% | 100% |
| Random eviction | .40662 | .34524 | .42282 | 477 | 29/799 (3.63%) | 55.49% | 100% |
| Reversible | .42506 | .38039 | .43010 | 454 | 28/777 (3.60%) | 53.96% | 100% |

Reversible's recurrence error was **10.18% higher** than calibrated comparator (paired seed-cluster relative improvement = −10.18%, descriptive 95% percentile interval −24.28% to +0.46%, 24 seed clusters). The prespecified requested >=10% improvement was not achieved. Its all supported RMSE was 4.53% worse, meeting the <=5% noninferiority tolerance. Syntactic-ID recovery does not prove symbolic equivalence. All methods can explore nonactive proposals; frozen archive does not mean fixed prediction.

| Method | Poison task-end occupancy | Final active poison streams / 24 | Recurrent restorations | Chosen retired retrievals |
|---|---:|---:|---:|---:|
| Frozen | 100% | 24 | 0 | 0 |
| Score-only | 54.11% | 4 | 37 | 149 |
| Random eviction | 58.97% | 7 | 62 | 192 |
| Reversible | 29.28% | 1 | 49 | 145 |

The poison identity was an explicitly compromised seeded prior, not a demonstrated historic error in a real learned library. Occupancy reduction vs random eviction was 50.34% relative, but absolute occupancy remained far above the 10% target and not all streams ended uncontaminated. Restorations retained version-linked provenance within bounded retired storage and required fresh feedback support; simple baselines also restored retired candidates, so recording restorations alone does not establish evidence-linked advantage. This experiment does not restore former fitted coefficients; it refits candidate representations on current labels.

## Predeclared gates

| Gate | Result | Evidence |
|---|---|---|
| Recurrence improvement >=10%, interval lower >0 | Fail | −10.18%, interval −24.28% to +0.46% |
| All supported prediction <=105% comparator | Pass | .425057/.406620 = 104.53% |
| Every family <=110% comparator | Fail | sin_sum .14751/.11971 = 123.22%; tanh_sum .30177/.27394 = 110.16% |
| Risk <=5%, descriptive upper <=10%, coverage >=70%, stress rejection >=80%, >=100 accepts | Fail | 3.60% risk, 4.45% upper seed-cluster percentile; 53.96% coverage; 288/288 stress rejected; 777 accepts |
| Poison occupancy <=10%, zero end poison, <=comparator | Fail | 29.28%, 1 of 24 at end |
| Recurring restoration and >=comparator exact-ID recovery | Fail | 49 restorations but 454 vs 477 exact IDs |

Joint H26 = false. Do not promote to a trusted autonomous memory/verifier.

## Verification and audit integrity

All 10,368 method–world rows and corresponding JSONL records retained. Audit log contains every fitted candidate's coefficients and observed selection/IID/challenge/feedback errors, signed evidence by context, source/version IDs, prior and subsequent archive snapshots and explicit membership decisions. Independently parsed every audit entry: state continuity, active/retired capacity, six unique candidates, capped evidence, correct sign thresholds, supported/gated admission and .02 improvement margin, version increment on restorations all satisfied; 597 membership transitions in total. Hidden evaluator test truth is separate from observed update inputs. Three unit fixtures + synthetic smoke passed before frozen test.

Same-host second run reproduced all archives and summary byte-for-byte (13.88 and 13.36 elapsed seconds, descriptive, not a speed comparison). [Reproduction check](../../experiments/rra/rra026/replay.json) records hashes. Reassembly (parts are consecutive byte chunks of a single compressed xz stream, not independently decompressible):

    cd experiments/rra/rra026
    cat worlds.csv.part*.xz | xz -dc > /tmp/rra026-worlds.csv
    cat audit.jsonl.part*.xz | xz -dc > /tmp/rra026-audit.jsonl
    sha256sum /tmp/rra026-worlds.csv /tmp/rra026-audit.jsonl

Raw CSV decompressed SHA256 453d11a1d6d2608ee1b0ff2084808259ea23d84b4463b12deb86c7fbf8d2237f; full audit a45c55d25a6ea82b95143a2377e77d40f38011f1673b576008f49c1a225aac38. The six audit chunks total 2,204,288 compressed bytes, CSV chunk 214,372 bytes.

## Scientific interpretation

Narrow evidence of functional reversible bookkeeping: 49 recurrent restorations, lower compromised-prior occupancy than random and score-only eviction, and low observed conditional risk. Not a performance improvement over strong comparators. Context A/B is too coarse to uniquely characterize mechanism; by design multiple changing mechanisms share each tag, so signed negative evidence can penalize previously useful representations. This is a plausible *testable explanation*, not a causal result from this experiment. The next development target should be explicit local validity and independently measured regime-change detection, not increasing archive complexity on these already-seen evaluation seeds. Compare against random eviction and simpler bounded retrieval with matched costs, separate future family streams, and coverage gates intact. No blind external mechanism validation, no proof of general self-improvement, no consciousness or hidden-reality claim.
