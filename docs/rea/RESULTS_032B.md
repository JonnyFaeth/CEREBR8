# REA-032B — Recovery from model inadequacy

**2026-12-29. Full gate FAILED (4/7).** [Frozen protocol](PROTOCOL_032B.md), [source + protocol prefit commit](https://github.com/JonnyFaeth/CEREBR8/commit/2527ffff34df485b1170e3dbab16b1a4c4e306c3). 128 internally generated worlds, 768 policy-world rows. Each arm same 24 fitting labels and 8 reserved observations; 64 disjoint test states. [Results](../../experiments/rea/rea032b/summary.json), [runs](../../experiments/rea/rea032b/runs.jsonl.gz), [worlds](../../experiments/rea/rea032b/worlds.jsonl.gz), [ranking/proposal ledger](../../experiments/rea/rea032b/rank_trace.jsonl.gz), [library compressed for repository](../../experiments/rea/rea032b/library.json.gz), [uncompressed bytes/hash](../../experiments/rea/rea032b/library_archive.json). Fixed base 1,416 rules; 210 two-variable primitives; broad adds 29,750 distinct rule masks. Static broad contains the generator's novel rules by design, not an unseen general mechanism. Proposal is bounded composition of supplied operations; truth retention means candidate survived rank truncation, not necessarily identified uniquely.

## Structured novel rules: predeclared 32 worlds, 2,048 held-out states per arm

| Policy | Forced error | Coverage | Wrong / admitted | Risk | True rule retained (worlds) |
|---|---:|---:|---:|---:|---:|
| Fixed | 23.73% | 56.79% | 151/1163 | 12.98% | 0/32 |
| Abstain-only | 23.73% | 56.79% | 151/1163 | 12.98% | 0/32 |
| Expansion-only | 14.40% | 52.34% | 35/1072 | 3.26% | 20/32 |
| Verification-only | 23.73% | 38.48% | 79/788 | 10.03% | 0/32 |
| Combined | 14.40% | 43.07% | 14/882 | 1.59% | 20/32 |
| Broad static | 3.71% | 72.31% | 0/1481 | 0.00% | 32/32 |

Combined relative novel forced-error gain vs fixed **39.30%**, descriptive paired 95% world interval **23.76–53.11%**, but error 10.69 percentage points worse than broad static. Expanded on 24/32 novel worlds; retained truth in 20. Expansion-only attains >=50% novel coverage and <=10% risk, combined does not (guards reduce admissions). Cannot select it retrospectively as primary combined policy. Brier 0.1047 combined vs 0.1773 fixed, broad 0.0290. Matched retrospective 50% coverage risk 2.25% combined, 2.83% expansion-only, 11.62% fixed, 0 broad. These rankings are retrospective forced thresholds, not validation of a new operating point.

Search-work proxy on novel: fixed 1,416; combined 65,323.78; broad cold 97,001 (includes 65,835 precomputation attempts); broad warmed 31,166 excluding one-time construction. Thus adaptive has lower cold vs broad search work but worse accuracy, and more than double broad's warmed work. Base setup/sorting/language overhead excluded; no matched runtime or energy claim. The adaptive method's best known-world case avoids expansion; no expansion on 32/32 known worlds (same predictions as base).

## Stress cases
| Family | Policy | Forced error | Coverage | Wrong/admitted |
|---|---|---:|---:|---:|
| Known | Combined / fixed | 2.15% | 84.72% | 0/1735 |
| Noisy | Fixed | 11.13% | 66.06% | 29/1353 |
| Noisy | Expansion-only | 14.11% | 47.07% | 19/964 |
| Noisy | Verification-only | 11.13% | 44.04% | 9/902 |
| Noisy | Combined | 14.11% | 30.37% | 7/622 |
| Random | Fixed | 49.22% | 45.65% | 465/935 |
| Random | Expansion-only | 49.51% | 30.08% | 311/616 |
| Random | Verification-only | 49.22% | 0.00% | 0/0 |
| Random | Combined | 49.51% | 0.98% | 9/20 |
| Random | Broad static | 48.93% | 2.59% | 24/53 |

False admission count fell 98.06% vs fixed from 465 to 9 in random controls, almost entirely because most predictions were rejected. Conditional risk remains 45% of 20 admitted; zero admissions from verification-only gives undefined risk, not zero. Forced error remains near chance. The training adequacy guard alone still admits hundreds; reserved verification is the important rejection mechanism in this design and does not require expansion. On random 50% matched coverage, combined risk 49.22%, 832 of 1,024 selected include unknown-ranked cases; no evidence of learning unpredictable labels. Noisy family expanded 31/32 worlds unnecessarily even though true rule is in base; worse forced error and coverage than fixed. Misfit alone cannot reliably distinguish inadequate grammar from label noise.

| Predeclared subgate | Outcome |
|---|---|
| Novel gain >=10% vs fixed, positive lower bound | PASS |
| Novel error within +1pp broad | FAIL |
| Known error within +1pp fixed | PASS |
| Known coverage >=70%, risk <=10% | PASS |
| Novel coverage >=50%, risk <=10% | FAIL |
| Random coverage <=10% | PASS (not reliability guarantee) |
| Noisy coverage >=50%, risk <=15% | FAIL |

**Conclusion:** bounded compositional proposal can recover some missing structured rules; validation suppresses false claims, but combined qualification fails because useful coverage and strong comparator performance remain inadequate. Broad static is intentionally a stronger task-aligned grammar and can be amortized. Do not escalate to unrestricted self-modification or claim human cognition, subjective awareness, physics, complexity conclusions. Consider direct fault triage, alternatives and verification costs under independent new benchmark tasks.
