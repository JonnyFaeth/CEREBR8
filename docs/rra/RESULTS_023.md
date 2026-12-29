# 023 — representation memory: transfer/discovery PASS, joint FAIL

[Prospective protocol](RESEARCH_PROGRAM_021_023.md);
[summary](../../experiments/rra/rra023/summary.json);
[frozen archive](../../experiments/rra/rra023/archive.json);
[source records](../../experiments/rra/rra023/source_worlds.csv.xz);
target CSV in ordered [part 1](../../experiments/rra/rra023/worlds.part01.csv.xz),
[part 2](../../experiments/rra/rra023/worlds.part02.csv.xz),
[part 3](../../experiments/rra/rra023/worlds.part03.csv.xz).
96 source worlds, 384 target worlds (128 calibration, 256
evaluation), 2,304 target world/policy rows plus 96 source rows.
No 020 evaluation expressions imported. Source search random grammar
on 96 separate worlds with 96 candidates each = 9,216 source fits,
8,064 source paid labels (additional memory training expense);
20 models admitted using 012 gate, one evaluated incorrect (5%
source accepted-case risk, NOT qualified general verifier).
12 exact structure recoveries across source worlds; 16 archive entries
(9 depth>=2). Every stored expression or subtree traces to the source
admitted model; inheritance of its admission is not independent proof
of subtree accuracy. Archive frozen before target worlds and never
updated even on calibration. 73,728 target candidate fits, 32 each;
84 online paid labels each policy/world, equal online counts but not
compute or total source+target acquisition budgets.

Held-out mean truth RMSE by target family, same online label/fit budgets:
| Policy | related 0 | related 1 | novel unrelated | stress | pooled related |
|---|---:|---:|---:|---:|---:|
| static | 1.2069 | .9591 | .4826 | .8871 | 1.0830 |
| random | .9744 | .6365 | .5093 | .6596 | .8055 |
| feedback | .9909 | .6569 | .4580 | .6454 | .8239 |
| disagreement | .9655 | .6192 | .4464 | .6096 | .7924 |
| memory + random | .4912 | .4144 | .4747 | .6340 | .4528 |
| memory + disagreement | .4407 | .4329 | .4628 | .6297 | .4368 |

Primary improves both related families (54.77%, 32.00%), related pooled
45.77%; unrelated 9.13% better than random, satisfies no-regression
condition. Beats feedback/no-memory disagreement. Relative improvement
vs memory+random only 3.54% pooled; memory is the dominant observed
difference, not proof adversarial queries independently cause improvement.
Disagreement+memory computes more AST-node-row work than memory+random
(10,545 vs 8,142 mean proxy); random grammar 7,584, static 15,480.
Source pretraining AST-node-row cost 2,144,976.
Compound archive subtree re-use 61.72% related evaluations. Controls may
coincidentally rediscover same archive forms; reuse diagnostic counts
structural presence, not direct causal proof of retrieval. Canonicalization
sorts add/mul children, not full semantic equivalence.

Exact selected nonlinear AST recovery in 20/128 related heldout worlds
(16 family 0, 4 family 1), versus 0 random and 1 each feedback and
disagreement. Memory+random 18. Independent numerical equivalence probe
diagnostic 22/128 primary (16 + 6); agreement on 64 probes not a proof
of symbolic equality. Coefficients and affine terms fitted, not copied.
Examples archived in development: sin(add(u,x)) (8 source admissions),
tanh(mul(u,x)) (5). New target expressions tanh(sin(add(u,x))) and
cos(tanh(mul(u,x))) compose them. The exact nonlinear term is an
evaluator-only diagnostic and does not imply exact full model.

Verification primary: 49 admitted, 10 incorrect, risk 20.41%,
in-grammar coverage 25.52%, stress rejection 100%, upper seed-cluster
risk 27.08%. Random 6 accepted, 1 incorrect. Primary clears discovery,
comparators and memory subgates but fails 5% risk, 70% coverage and
10% upper-risk requirement. H21/22 failed independently. No promotion
to CORE and no autonomous runtime/weight alteration. This is bounded
retrieval of symbolic components in designed transferable settings,
not subjective cognition or proof of broad real-world transfer.
