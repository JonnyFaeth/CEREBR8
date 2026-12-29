# RRA-002 — representation synthesis results (2026-12-29)

**Both preregistered-in-local-Git benchmark gates met.** Synthetic proof-of-concept only; not independent validation. Protocol committed locally and published remotely before the implementation and benchmark. 8 seeds, 56 worlds per seed, 4 policies, 1,792 evaluations. 18 software tests passed; a second run reproduced every non-timing record.

## First encounters with novel laws (primary)

| Policy | Exact held-out accuracy | Mean trials | Mean primitive operations | Mean search ms |
|---|---:|---:|---:|---:|
| v0.1_fixed | 0.00% | 43.00 | 1264.00 | 0.149 |
| scratch | 100.00% | 1043.62 | 29193.50 | 5.140 |
| frozen | 100.00% | 309.78 | 8661.19 | 1.958 |
| adaptive | 100.00% | 316.45 | 8848.44 | 2.592 |

H1: 100% vs 0% v0.1 on first encounters; gain 100 percentage points; gate **PASS**.
H2: 69.69% less primitive work vs scratch, +0.00 percentage points accuracy; seed-level bootstrap interval [69.40%, 69.96%]; gate **PASS**.
All 64 adaptive first-novel fits were syntactically outside v0.1; 40 arose from archive-derived composition and 24 from enumeration. Scratch and frozen also achieved 64/64 exact accuracy. Thus expanded DSL and synthesis explain the accuracy gain; memory only changes search efficiency. Importantly, adaptive used 2.16% more primitive operations than frozen on these new laws; continual adaptation did not outperform a fixed foundation archive for initial novelty here.

## Repeated novel laws (secondary)

| Policy | Exact held-out accuracy | Mean trials | Mean primitive operations | Mean search ms |
|---|---:|---:|---:|---:|
| v0.1_fixed | 0.00% | 43.00 | 1264.00 | 0.161 |
| scratch | 100.00% | 1009.98 | 28251.42 | 5.005 |
| frozen | 100.00% | 370.04 | 10347.02 | 2.340 |
| adaptive | 100.00% | 4.46 | 281.75 | 0.042 |

Adaptive reduced counted primitive operations by 99.00% versus scratch, with no observed accuracy loss. All 192 repeated-law adaptive fits were retrieved from the archive (affine output parameters refit on new training data). The repeated task improvement is reuse, not discovery of a new law.

## Examples of generated programs

These are actual selected representations from seed 200, with new affine output parameters fitted per world. The program is not supplied to the solver.

| Hidden law label | Discovered expression | Search stage |
|---|---|---|
| div3_times_mod7 | `mul(div3(x),mod7(x))` | compose |
| popcount_plus_mod7 | `add(mod7(x),popcount(x))` | compose |
| square_of_x_plus_mod5 | `square(add(mod5(x),x))` | enumeration |
| mod5_popcount_plus_x | `mod5(add(popcount(x),x))` | enumeration |
| x_times_mod5 | `mul(mod5(x),x)` | compose |
| square_minus_div3 | `sub(div3(x),square(x))` | compose |
| mod7_square_div3 | `mod7(square(div3(x)))` | enumeration |
| square_plus_x | `add(square(x),x)` | compose |

The square-minus-div3 world illustrates an equivalent representation with opposite sign: the learned affine coefficient absorbs the sign change.

## Controls and limitations

- All four policies abstained on 64 random-data control worlds and 64 intentionally out-of-dictionary worlds per policy. No false acceptance. Abstention on unknown laws indicates a bounded capability, not proof of perfect reliability.
- Foundation accuracy was 100% for all policies; the adaptive policy consumed more counted operations (138.69) and time than scratch (82.69 ops) during this stage. Controls also required full search and added archive overhead.
- Every world has exactly one input coordinate and is noise-free. The eight novel generating laws fit the provided bounded DSL. This is not discovery of novel mathematics, out-of-grammar learning, human thought, or P=NP.
- The memory archive is a bounded list of verified expression trees, not arbitrary neural activation or recursive self-modification. Memory can bias representation selection; we intentionally retain the frozen comparison.
- Primitive algebra operations use vector-cache accounting; v0.1 counts different feature operations, so compare its accuracy but do not interpret its op counts as directly comparable. Search time includes generation and memory update; it is descriptive and environment-dependent.
- Test scoring is independent of the search and update. Neither the hidden law label nor test labels enter the synthesizer. All estimates depend on this task construction; verify with independent benchmarks, noisy data and alternative symbolic-regression/algorithm-selection methods.

## Reproduce

`python -m unittest discover -s tests -v`

`python -m cerebr8.cli rra2 --output experiments/rra/my_rra002_run`

See raw trial log and summary in `experiments/rra/rra002/`. Original RRA-001 results retained unchanged.
