# RRA-027 — applicability routing: qualified negative result

**Decision: joint FAIL.** The tested paid scout-and-route policy discriminated related from unrelated mechanisms in this designed generator, and beat fully budgeted empty search and the sham router, but lost to the stronger development-selected always-memory method and did not meet relevance or verification requirements. Do not promote it to trusted autonomous learning. This is a synthetic exploratory result, not externally replicated or blinded confirmation.

## Frozen experiment and accounting

[Protocol](PROTOCOL_027.md) and [learner](../../cerebr8/rra_applicability.py) publicly frozen before fitting at GitHub commit `482daf0f67045a3897f14ea91ddb321eed6e5646`. 4 development + 8 held-out evaluation seed blocks, 16 source + 32 target worlds per block, five virtual policies. 192 source records + 1,920 paired method-target records (1,280 evaluation) — repeated policies within worlds and worlds sharing a block/archive are dependent. Source proposals and admission used observed labels; source yielded 24 accepted models (5 incorrect by evaluator) and 0–7 archived subtrees per block (0 for one development seed; all evaluation archives nonempty). Related and mixed target families intentionally share source structure; test family and blend weight were evaluator-only.

All target rows met 126 total counted labels and 64 candidate coefficient fits at the predeclared 32-target horizon, including source cost. Empty direct search uses all saved source label/fit budget online; archive policies spend 84 new labels/32 fits and amortize 42 source labels/32 source fits per target. Router fits both eight-proposal scouts and uses separately paid routing observations, then allocates 16 fits to chosen arm. Balanced search fits 16 in each arm; sham router pays full source cost with nonwinning subtrees. Accounting not equal wall/CPU/FLOPs; observed process times and node-row work differ. Router is not a cost-free fallback to full-budget empty search.

## Prediction — ungated held-out NRMSE (lower is better)

| Policy | Dev nonstress | Eval nonstress | Eval related | Eval unrelated | Eval mixed | Eval stress |
|---|---:|---:|---:|---:|---:|---:|
| Always-empty | 0.98238 | 0.99018 | 1.01440 | 0.86929 | 1.08686 | 0.89284 |
| Always-memory | **0.84440** | **0.78483** | **0.49559** | 0.96316 | **0.89573** | 0.95923 |
| Balanced search | 0.89178 | 0.85485 | 0.62881 | 0.95140 | 0.98435 | 0.97797 |
| Router | 0.93831 | 0.84613 | 0.64515 | 0.92490 | 0.96835 | 1.00218 |
| Sham router | 1.19100 | 1.11937 | 1.15675 | 0.94672 | 1.25464 | 1.01418 |

All nonstress accuracy is averaged over 192 evaluation worlds/policy: 64 related (32 each distinct family), 64 unrelated, 64 mixed. Stress uses 64 rational worlds/policy. Relative nonstress reduction vs each comparator, paired whole evaluation block descriptive bootstrap percentile interval, 10,000 draws (positive favors router):

| Comparator | Relative reduction | 95% descriptive interval |
|---|---:|---:|
| Always-empty | +14.55% | [6.24%, 22.97%] |
| Always-memory (selected on development) | −7.81% | [−13.62%, −0.21%] |
| Balanced search | +1.02% | [−3.13%, 5.06%] |
| Sham router | +24.41% | [15.02%, 32.51%] |

**Performance FAIL:** router was 7.81% worse than always-memory, not >=5% better. A related-task reduction vs always-empty of 36.40% (interval [18.85%,52.89%]) met the related-vs-empty target, but **relevance FAIL**: related error was ~30.18% higher than always-memory, above the 5% degradation margin; unrelated error was 6.40% higher than always-empty, above the 5% margin. Both related families individually improved vs empty (router 0.43501 / 0.85529 vs empty 1.01429 / 1.01451), mixed improved vs empty (−10.90%). Router reduced unrelated error vs always-memory (~3.97%) within this comparison but did not match full-budget empty. The router trades useful continuation proposals for dual scouting and cannot recover the source costs if it goes scratch. Router's result is nearly tied with balanced search; no evidence that hard routing is superior to fixed mixture search here.

## Route behavior, oracle diagnostics and structural outcomes

| Family | Router memory route | Sham memory route | Router latent scout regret | Router accepted | Router exact nonlinear AST |
|---|---:|---:|---:|---:|---:|
| Related sin | 27/32 | 7/32 | .01628 | 19/32 | 14/32 |
| Related tanh | 17/32 | 11/32 | .04300 | 5/32 | 1/32 |
| Unrelated | 8/64 | 14/64 | .07414 | 1/64 | 0/64 |
| Mixed | 29/64 | 23/64 | .06184 | 5/64 | N/A |
| Rational stress | 19/64 | 15/64 | .06915 | 0/64 | N/A |

Memory routing occurred on 44/64 related (68.75%), 8/64 unrelated (12.5%), 29/64 mixed (45.31%), 19/64 stress (29.69%), 100/256 overall. This is descriptive applicability discrimination between deliberately designed classes, not detection of arbitrary semantic relevance. A memory route indicates search allocation, not an explicitly retrieved final expression. Router selected direct/mutated archive-derived candidates on 45/256 and had nontrivial archived subtree overlap in 63/256 (compare always-memory 80/256 and 107/256; balanced selected 86 and overlap 90). Exact canonical AST recovery on 64 related worlds: router 15, always-memory 22, balanced 13, empty 0, sham router 1. Exact AST is not mathematical symbolic equivalence. Blends and stress have no authored exact AST.

| Mix weight α (related contribution) | n per method | Empty NRMSE | Always-memory NRMSE | Router NRMSE | Router memory route | Router accepted |
|---|---:|---:|---:|---:|---:|---:|
| .25 | 24 | .99324 | 1.00012 | 1.04337 | 8/24 | 0 |
| .50 | 24 | 1.13795 | .93946 | 1.06624 | 10/24 | 3 |
| .75 | 16 | 1.15066 | .67356 | .70898 | 11/16 | 2 |

Mix route frequency increases with constructed related weight, but α subgroup size and nonlinear family composition differ; descriptive only. Low mixture weights may still benefit from a source term; intermediate mixtures may not have a single exactly representable nonlinear AST.

Mean evaluator-only scout regret .05869 (latent NRMSE; chosen scout minus oracle scout) and zero-to-machine-tolerance regret on 195/256. Sham regret .04577 — lower regret can reflect both scouts being poor, and is not predictive quality. The full-control oracle min(always-empty,always-memory) achieved .69678 nonstress NRMSE, an unavailable hindsight comparator that would have required both complete programs and evaluator labels. Router exceeded this diagnostic by .14936 NRMSE while always-memory exceeded by .08805. It is **not** a mathematical bound for the differently allocated router or a deployable matched-resource policy. Route regret is measured at scouts rather than the final counterfactual continuation.

## Verification and actual cost diagnostics

| Policy | Accepted | Wrong / accepted | Upper 95th percentile descriptive risk | Known coverage | Rational stress rejected | Source-inclusive AST-node-row proxy mean | Actual source-inclusive process s/target |
|---|---:|---:|---:|---:|---:|---:|---:|
| Always-empty | 4 | 2/4 (50.00%) | 100.00% | 3/128 (2.34%) | 64/64 | 30,480.54 | .00481 |
| Always-memory | 35 | 5/35 (14.29%) | 23.26% | 30/128 (23.44%) | 64/64 | 15,824.34 | .00347 |
| Balanced search | 27 | 7/27 (25.93%) | 40.91% | 23/128 (17.97%) | 64/64 | 15,794.02 | .00363 |
| Router | 30 | 5/30 (16.67%) | 28.00% | 25/128 (19.53%) | 64/64 | 15,799.17 | .00371 |
| Sham router | 2 | 0/2 (0.00%) | 100.00% | 2/128 (1.56%) | 64/64 | 15,719.86 | .00369 |

For router, 1/25 wrong among known admitted and 4/5 among mixed admitted; acceptance risk counts both, not just known. No mixed or rational stress admission counts toward known coverage. Known coverage, combined risk, upper descriptive bound, unrelated minimum accepted 5 and family thresholds fail. Stress rejection passes. Zero observed wrong for sham reflects only 2 accepts and cannot qualify uncertainty. Timing is an actual same-host process measurement excluding simulation/evaluator/logging, not a precise portable CPU cost guarantee. Totals count both scouts; every allocated fitting/selection/routing/IID/challenge observation charged. In particular no route discarded unused scouting resources from accounting.

**Subgates:** performance FAIL; relevance FAIL; verification FAIL; budget PASS. Integrated H27 FAIL.

## Interpretation and follow-up

This stricter target population contains new nonlinear terms and mixtures; comparison to version 025 is qualitative, not a paired change of a single algorithm. Both router and always-memory beat empty on average, supporting bounded transfer again. The router did reject memory allocation disproportionately on unrelated tasks and benefited from real vs sham source material, but retained less related benefit than always-memory. This suggests a **graded allocation hypothesis**, not that we can now recognize applicability reliably. Evidence gathered from only eight candidates per arm may be too noisy or inadequate to value further exploration; paired balanced is a credible strong default. A future prospectively designed test could allocate search steps continuously based on independent selection evidence rather than deciding all remaining fits at once and compare against fixed ratio policies. Such a test would need to model sunk/offline resource costs and maintain strong direct search; not post-hoc tune these thresholds. Do not infer causal mechanisms of error from aggregate results alone.

All 192 source and 1,920 target rows audited for accounting and pairing; recomputed route decisions from recorded observable scout scores and checked chosen arm, memory/scratch fit counts and known coverage flag. Both toy tests passed before freeze. Separate same-host rerun matched all non-timing fields in [replay ledger](../../experiments/rra/rra027/REPLAY_CHECK.json) (source and target rows, archive provenance and summary). This verifies deterministic same-host reproducibility, not independent confirmation or scientific novelty.

Files: [summary](../../experiments/rra/rra027/summary.json), [target ledger](../../experiments/rra/rra027/worlds.csv.xz), [source ledger](../../experiments/rra/rra027/source_worlds.csv.xz), [archives](../../experiments/rra/rra027/archives.json.xz), [replay check](../../experiments/rra/rra027/REPLAY_CHECK.json). Initial frozen protocol and code unchanged. Retain negative result.
