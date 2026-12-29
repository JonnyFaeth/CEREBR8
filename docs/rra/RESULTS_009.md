# RRA-009 — representation flexibility
**H9 not met.** [Pre-evaluation protocol](RESEARCH_PROGRAM_009_011.md).
Eight seeds, 96 novel evaluations per strategy at each ceiling, 64
calibration and 32 controls. 1,920 policy-world-budget records.

| Policy | 40k verified novel accuracy | 160k verified novel accuracy | Total charged work at 160k |
|---|---:|---:|---:|
| Scratch | 8/96 (8.33%) | 28/96 (29.17%) | 18,017,594 |
| Frozen | 8/96 (8.33%) | 12/96 (12.50%) | 19,263,367 |
| Recursive | 8/96 (8.33%) | 12/96 (12.50%) | 19,266,246 |
| Retrieval then reset | 8/96 (8.33%) | 28/96 (29.17%) | 19,140,404 |
| Reverse order | 8/96 (8.33%) | 9/96 (9.38%) | 19,436,481 |

At the primary 160k ceiling, reset improved +16.67pp versus frozen,
tied scratch, and spent 1,122,810 (+6.23%) more units than scratch.
Each had 1 wrong acceptance among novel tasks, none among controls.
All policies rejected all 32 random/hash controls. Scratch and reset
solved 14/48 each on related and shifted law strata; frozen/recursive
solved 12/48 related and 0/48 shifted; reverse 9/48 related and 0/48
shifted. Reset invoked the second search on 88/96 novel tasks. This is
not evidence of a generally superior representation switching policy.
Primary threshold also required +5pp versus both scratch and frozen;
only the frozen comparison and false-acceptance component passed.

## Instrumentation
Median traced Python allocation peaks for novel tasks at 160k: scratch
52,112 bytes, frozen 23,038, recursive 22,880, reset 23,518, reverse
21,934. Median untraced wall times approximately 40.0, 38.5, 38.4,
40.5, 39.6 ms respectively. Timings were collected while seeds ran in
parallel, so scheduling/contention and interpreter allocation behavior
affect them. These are search-only allocations, not process RSS or
device memory. Every traced replay matched untraced search result.
Peak-byte and elapsed fields are excluded from subsequent deterministic
comparison; work units remain a proxy, not actual FLOPs or energy.

Skip learned library may be beneficial under shift, but the cause of
frozen failure (search-order bias, quality of promoted roots, cap, etc.)
was not isolated. The current reset rule consumes much of the budget in
a futile first stage on most novel tasks. The scratch reference remains
preferable. No external symbolic-regression package was installed
(PySR/gplearn unavailable). Code and holdout families are synthetic;
the controls are tests, not proof of general rejection ability.
Do not promote reset or recursive as a general improvement.
[CSV](../../experiments/rra/rra009/worlds.csv),
[summary](../../experiments/rra/rra009/summary.json).
