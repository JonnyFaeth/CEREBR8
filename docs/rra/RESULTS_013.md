# RRA-013 — resource-aware frozen stopping
**H13 not met.** [Pre-evaluation protocol](RESEARCH_PROGRAM_012_014.md).
H12 passed so this is a gated, prospective experiment, not a downstream
pilot. 3,072 policy-world records. No development candidate met all
H13 components, so the specified diagnostic fallback target .10 was
chosen; calibration and evaluation retained it without adjustment.

| Heldout policy | Mean acquired training | Total observations | Risk conditional on accept | Correct accepts/192 | Mean work |
|---|---:|---:|---:|---:|---:|
| Random18 | 18 | 54 | 6.56% | 114 | 1,146 |
| Sampled6 | 6 | 42 | 13.64% | 95 | 2,430 |
| Sampled12 | 12 | 48 | 0% | 124 | 4,380 |
| Sampled18 | 18 | 54 | 2.36% | 124 | 6,330 |
| Sampled24 | 24 | 60 | 0% | 127 | 8,280 |
| Full18 | 18 | 54 | 0% | 127 | 26,742 |
| Dynamic .10 | 16.72 | 52.72 | 0% | 127 | 6,816.41 |

Dynamic evaluated 41 worlds with 6, 55 with 12, 96 with 24 training
observations. All strategies paid 36 independent verification labels.
No dynamic case was admitted incorrectly; 127/128 in-library accepted,
all 64 stress rejected. Relative to sampled18, dynamic correct acceptance
+1.56pp over all worlds, total observations -2.37% (target >=10%),
charged work increased 486.41 (+7.68%; target no increase). Its probe
cost counts even for earlier stops. Risk components pass all splits but
joint cost gate fails every split; no promotion. Training count alone
would hide shared verification overhead.

The fixed sampled12 reference on evaluation has the same 124 correct
acceptances as sampled18, 11.11% fewer *total* labels, and 30.81% less
charged work, without observed incorrect admissions. This reference
was predeclared, but posthoc emphasis is descriptive; on development it
had 5.21pp lower correct acceptance than sampled18, violating the 2pp
noninferiority target if evaluated by that criterion. No retrospective
selection or deployment of sampled12 as superior. Re-evaluate a
fixed-12 alternative prospectively on fresh worlds.

Measured median search+gate elapsed ms on evaluation: random18 .210,
sampled6 .329, sampled12 .512, sampled18 .685, sampled24 .849,
full18 2.472, dynamic .887. Seed 1308 separately traced median Python
allocated peak bytes: 9,272 / 9,752 / 10,152 / 10,384 / 10,720 /
9,480 / 11,904 respectively. Trace includes assess evaluation, raw
time excludes test truth scoring; only one traced seed, not process RSS,
actual FLOPs or hardware measurements. No online audit delay ablation
applicable because no feedback is used across tasks. Novel stress/noise
strata recorded in summary; no causal inference beyond controlled
synthetic task. [Raw CSV gzip](../../experiments/rra/rra013/worlds.csv.gz),
[summary](../../experiments/rra/rra013/summary.json).
