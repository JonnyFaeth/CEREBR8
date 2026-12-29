# RRA-003 — reusable parameterized abstractions

**Primary hypothesis H3: NOT MET.** Prospective threshold was >=80% novel-law accuracy and >=20 percentage points over archive-only. Recursive macro library achieved 75% (36/48), +75 pp, missing the absolute threshold. No parameter tuning or changing thresholds after the outcome.

## Findings
| First-novel policy | Exact heldout accuracy | Mean primitive operations |
|---|---:|---:|
| Plain grammar | 0% | 67,172 |
| Whole-expression archive | 0% | 67,172 |
| Frozen macro library | 75% | 32,371 |
| Recursive macro library | 75% | 32,371 |

Each seed learned four parameterized functions from repeated evidence, not supplied ASTs. Example: the `add(square(x),x)` program became a reusable callable over another expression. Discovered `add(div3(x),square(div3(x)))` from observations and later reused it in `add(mul(div3(x),mod5(div3(x))),square(mul(div3(x),mod5(div3(x))))`. This is a program library, not a new mathematical operator outside the bounded DSL.

- Second-generation: recursive and frozen 50% (12/24), archive-only 25% (6/24); recursive uses ~46,899 ops vs frozen ~62,025.
- Noisy: recursive 66.67% (16/24) latent-success, archive-only 4.17% (1/24); 18 recursive accepted, so 2 accepted noisy fits failed latent threshold. Record ambiguity rather than hide it.
- Both novel families f_plus_mod7 and g_times_popcount exhausted the candidate budget across all seeds. Two second-generation families likewise exhausted search. These results implicate search ordering and finite budgets; they do not show that those laws are intrinsically unlearnable.
- All random-label/OOD controls abstained (24 each per policy). Cost for failure can be higher with more macro expansions, despite the identical candidate cap.
- 6 seeds x 40 worlds x 4 policies = 960 evaluations. Foundation training was shared identically and copied into each policy's records (48 unique foundation worlds); its work is charged to each policy for comparability, not four independent runs.

## Why move to v0.4 despite H3 not being met?
The partial gain is evidence of a useful representational mechanism in this benchmark. Failure exposes the weakness of passive fixed observations and combinatorial search ordering. v0.4 deliberately tests a different bottleneck—choosing discriminating observations—in a finite dynamical model, reusing the actual learned foundation library rather than waiting for a larger symbolic search budget. It does not treat H3 as solved. A later test must compare macro-aware cost prioritization with established library-learning or symbolic-regression algorithms.

Reproduce: `python -m cerebr8.cli rra3 --output experiments/rra/my_rra003`. Full summary and per-world log in `experiments/rra/rra003/`. See research program for original criteria and prior art.
