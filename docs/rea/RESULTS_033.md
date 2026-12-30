# REA-033 — Cost-aware epistemic triage: results

2026-12-29. **Full qualification FAILED (6/10 subgates pass).** [Frozen protocol and code](https://github.com/JonnyFaeth/CEREBR8/commit/2a18aef704c278206546dfafeae8a33d40de8c5a); [development threshold lock, committed before evaluation](https://github.com/JonnyFaeth/CEREBR8/commit/ecb9d1f84a989c8e5a71a31142eb03f64488aa37). 112 development worlds, 280 evaluation worlds, 1,680 dependent policy-world rows. Internal simulated evaluator, public seeds; independent human/third-party confirmation not secured. 48 paid observation labels/world/policy (32 repeated initial, 8 triage/final fit, 8 verification), equal data, not compute. [Dev lock](../../experiments/rea/rea033_dev/threshold_lock.json), [dev ledger](../../experiments/rea/rea033_dev/dev_records.jsonl.gz), [dev worlds](../../experiments/rea/rea033_dev/dev_worlds.jsonl.gz), [evaluation rows](../../experiments/rea/rea033/runs.jsonl.gz), [evaluation worlds](../../experiments/rea/rea033/worlds.jsonl.gz), [summary](../../experiments/rea/rea033/summary.json).

## Development lock
Grid minimum utility loss 0.150314 at threshold 0.20, versus 0.171725 always broaden (0.0), 0.170707 at threshold 1.0. We did not fit threshold on evaluation worlds. Utility includes fixed abstention/forced-error/computation penalties chosen internally; selecting minimum of nine dev losses is not evidence of superiority in a new domain.

## Pooled results (all seven strata equally weighted, 17,920 evaluated prediction states per policy)
| Policy | Forced error | Coverage | Wrong/admitted | Risk | Mean candidate evaluations | Median ms |
|---|---:|---:|---:|---:|---:|---:|
| Fixed base + guard | 21.98% | 44.06% | 470/7896 | 5.95% | 1416 | 1.59 |
| Fixed broad + guard | 20.80% | 45.17% | 352/8095 | 4.35% | 31166 | 11.39 |
| Naive stage + guard | 21.22% | 46.45% | 449/8323 | 5.39% | 24188 | 11.76 |
| Decision engine + guard | 20.61% | 47.48% | 439/8509 | 5.16% | 13669.5 | 2.62 |
| Decision engine no guard | 20.61% | 71.93% | 1870/12889 | 14.51% | 13669.5 | 2.56 |

Decision engine mean candidate-evaluation saving against warmed broad **56.14%** (stratified paired-world descriptive 95% interval **51.71–60.57%**); median paired wall-time ratio **0.222639** (77.74% reduction, not the ratio of per-arm medians). Same-host replay ratio 0.219692 (78.03% reduction). Common cold library construction 0.10272 s in initial run, 65,835 broad composition attempts; both warmed for actual timing, excluded from per-world ratio along with development tuning. Counts include staged initial/final fitting, 8 triage votes and final verification/prediction; actual time includes these, excludes data generation, evaluator truth scoring and I/O. Vote work tracked separately. No energy/memory measurement. Heterogeneous pooled accuracy slightly above broad is descriptive across chosen equal strata, not demonstrated statistical superiority. Base guard uses ~10x fewer candidate scores than decision engine and is faster; cost-effective competitor, especially familiar noisy rules. Comparison is not equal compute; label budgets matched.

## Decisive family differences
| Family | Decision forced error | Decision coverage | Decision wrong/admitted | Route broad | Broad fixed forced error | Broad fixed coverage |
|---|---:|---:|---:|---:|---:|---:|
| Base clean | 1.91% | 95.94% | 0/2456 | 0% | 3.20% | 79.18% |
| Base noisy | 15.62% | 50.20% | 24/1285 | 20% | 20.08% | 35.16% |
| Broad clean | 9.92% | 69.06% | 59/1768 | 42.5% | 3.98% | 88.79% |
| Broad noisy | 25.55% | 27.97% | 65/716 | 27.5% | 23.40% | 27.07% |
| Beyond broad | 25.43% | 47.30% | 154/1211 | 50% | 24.22% | 47.07% |
| Random | 51.45% | 6.76% | 93/173 | 95% | 51.64% | 7.85% |
| Heterogeneous | 14.41% | 35.16% | 44/900 | 20% | 19.06% | 31.09% |

Naive expanded in 95% of base-noisy worlds (vs 20% decision) and 97.5% heterogeneous (vs 20%). But fixed base+guard gives 14.10% error, 51.21% coverage, 14/1311 wrong for base-noisy; decision still worse than this cheap baseline. On 80 structured novel worlds (broad clean/noisy), engine routes broad only 28/80 (35%) vs naive 58/80 (72.5%). Structured combined forced error 17.73% vs broad 13.69%, coverage 48.52% vs 57.93%, 124/2484 (4.99%) wrong admitted vs broad 44/2966 (1.48%). Relative forced-error change vs broad -29.53% (paired descriptive interval -47.58% to -15.93%); vs naive -13.78% (-32.41 to +1.80%). Decision retains true rule in 27/80 vs broad 70/80; no new rule is created, just selection of library.

Random control passes very low coverage threshold, yet 93/173 admitted predictions wrong (53.76%), 95% expansion wastes resources, base + guard rejects better (26/46 wrong, 1.80% coverage). Beyond-broad control 154/1211 wrong (12.72%) with 47.30% coverage although true rule cannot be retained by either library. Thus neither low random admission nor successful rule approximation guarantees reliable knowledge of adequacy. Verification guard removes many wrong admissions but trades off coverage and does not change forced error. Retrospective 50% matched coverage risk on broad_clean: 0.78% decision vs 0 broad; broad_noisy 15.86% vs 11.88%; random decision 52.50% (1024/1280 unknown included; not an admissible operational threshold). No rule outside both libraries is invented.

| Prespecified qualification gate | Outcome |
|---|---|
| >=30% warmed candidate savings pooled | PASS |
| >=20% median paired warm time savings | PASS |
| Structured error within +2pp of broad | FAIL: +4.04pp |
| Structured >=50% coverage with <=10% risk | FAIL: 48.52%, 4.99% |
| Base clean >=70% coverage and <=5% risk | PASS |
| Base noisy >=50% coverage and <=10% risk | PASS, 50.20% coverage |
| Base noisy broaden<=20% | PASS, exactly 20% |
| Structured novel broaden>=70% | FAIL: 35% |
| Random coverage<=10% | PASS, 6.76%, unsafe remaining admissions |
| Beyond-broad coverage<=10% | FAIL: 47.30% |

## Interpretation
An inexpensive learned route can save actual warm computation against the prebuilt broad grammar on these designed worlds. It also detects noisy familiarity better than a threshold on raw mismatch. But distinguishing useful novelty from uncertainty remains unsolved: cost-aware threshold under-expands into correct unfamiliar grammar and over-expands into random problems. Pooled gains mask this. Training evidence design repeats 16 states; no 48-label alternative acquisition comparator, no proof repetition is optimal. Homogeneous-noise estimate fails to capture state-dependent noise. Benchmark is internally generated, broad worlds deliberately in broader grammar, no independent evaluator. No general claim about intelligence, altered consciousness, hidden reality, P=NP, or autonomous invention.

See [same-host replay](../../experiments/rea/replay_033.json) (dev byte identical, 1,680 scientific evaluation rows exactly matching except timing, 280 world manifests byte identical), [archive audit](../../experiments/rea/audit_033.json) (separate implementation reconstructs the 9 threshold costs, all 392 initial diagnostics, final 120,960 evaluation probabilities, candidate accounting, routes and prediction admission metrics with prior library masks), 100 unit tests passed. Replay not external independent validation.
