# RRA-006 — bounded transfer
**H6 not met.** [Prospective protocol](RESEARCH_PROGRAM_006_008.md).
Six seeds, 72 novel-law tasks per policy/budget, 48 calibration and 24
controls. 1,152 policy-world-budget records, not independent worlds.

| Policy | 40k work ceiling: verified accuracy | 160k: verified accuracy | 160k total work incl. calibration/controls |
|---|---:|---:|---:|
| Size-prioritized | 28/72 (38.89%) | 33/72 (45.83%) | 7,210,871 |
| Scratch residual beam | 27/72 (37.50%) | 40/72 (55.56%) | 6,321,442 |
| Frozen macro beam | 28/72 (38.89%) | 29/72 (40.28%) | 7,862,809 |
| Recursive macro beam | 27/72 (37.50%) | 28/72 (38.89%) | 8,338,986 |

At the primary higher budget, recursive was 1.39 percentage points **worse**
than frozen, consumed 476,177 more charged units (~6.06%), and matched
control false acceptance (zero for both). It therefore fails H6. Scratch
also beats both macro strategies at lower total proxy work. At the high
budget, each of the four policies rejected all 12 random controls and
correctly predicted all 12 ninth-power stress worlds; the latter were
expressible by nested cubes and do not establish OOD detection.
On the 72 novel tasks, high-budget recursive accepted 42/72 and got 28
correct; frozen accepted 43/72 and got 29 correct. Each produced 14
accepted incorrect models. Scratch accepted 54/72, got 40 correct;
14 false acceptances. High-budget recursive promoted 10 roots during
novel tasks across seeds, some potentially incorrect beyond validation.

The new search algorithm is **not** the same as v0.3 search; the dataset
and tolerances also differ. Cross-version accuracy is not a controlled
comparison. Equal per-task ceilings are not equal actual compute. We
charge expanded expression size and all proposed trial units, but Python
tree construction, sorting, integer magnitude and library bookkeeping
are imperfectly measured. Calibration happens on repeated earlier
families; both frozen and recursive learn during calibration and only
recursive can promote later. The supplied affine coordinate metadata
makes decoding deterministic; this is not blind discovery of an encoding.
Approximate macro fitting, order-dependent search and extrapolation are
plausible failure mechanisms, not established causes. Reported acceptance
is not calibrated probability. No external symbolic regression package
was compared; in-house residual beam is the strong reference.
Next: independently compare frozen, recursive, scratch and diversity/
forgetting gates under actual compute instrumentation. Do not promote
the recursive library based on these outcomes.

Raw [CSV](../../experiments/rra/rra006/worlds.csv) and
[summary](../../experiments/rra/rra006/summary.json). Reproduce:
`python -m cerebr8.cli rra6 --output experiments/rra/replication006`.
