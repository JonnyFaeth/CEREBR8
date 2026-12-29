# Decision record after RRA-015–017

Date: 2026-12-29. Frozen [protocol](RESEARCH_PROGRAM_015_017.md).
All three combined primary hypotheses failed. Retain negative results.
No newly qualified autonomous representation/adaptation policy.

| Experiment | Decision | Why |
|---|---|---|
| 015 | Keep 012 as narrow synthetic reference only. Do not generalize. | Frozen verification fails risk gates across two new libraries. |
| 016 | Retain rolling calibration as candidate, not production policy. | Coverage better both, joint width gate missed narrowly on CO2. |
| 017 | Prioritize sparse + active evidence, but require stability. | Active evidence improves comparisons; sparse fits often stronger, and recursive models can become unstable. |

## The next experiments (proposals, not run)

**018 — Representation-aware verification and uncertainty ablation.**
H18: calibrating independently on development worlds with robust
normalized residuals and feature-space leverage can qualify each
novel class on untouched calibration/evaluation splits under <=5%
accepted risk, >=70% in-library coverage, >=80% stress abstention and
<=10% seed-bootstrap upper risk. Isolate changing noise, support,
library and paid challenge size factorially; compare fixed 012, stricter
IID, calibrated gate, and abstain-all. Predeclare new seeds/families,
adjust for multiplicity, no tuning on 015 results. Why: 015 demonstrates
a failure of verifier transfer, not a proven mechanism of failure.

**019 — Stability-qualified active sparse discovery.**
H19: on new published dynamical benchmark families and independent
measured records, an active sparse estimator can match or beat
strongest matched random sparse estimator in prediction by >=10%,
achieve support F1 >=.8 where truth is known, and avoid divergence
on held-out rollout horizons while meeting explicit cost budgets.
Compare Ridge, Lasso, STLSQ and official PySINDy or equivalent installed
and pinned external reference, fixed labels and full-data reference.
Measure sensor readings, target labels, compute, support precision/
recall and multi-horizon errors; count failed rollouts explicitly.
No deployment/control. Why: 017 suggests acquisition/solver
complementarity but reveals catastrophic recursive instability.

**020 — Representation invention under independent verification.**
H20: a constrained grammar search can autonomously propose a previously
unseen composite representation, improve parameter- and evidence-
matched out-of-family generalization by >=10% relative to a static
library, without lowering a prospectively qualified verification gate.
Use separate grammar-development, model-selection and untouched
evaluation families, randomly generated controls, equal compute budgets;
store representation trees, acquisition history, rejected hypotheses,
and reasons. Require 018 and 019 qualification before integration,
otherwise treat 020 as standalone exploratory pilot. Why: 015–017 use
supplied feature libraries, not genuine novel representation invention.

**Independent replication** (ongoing dependency): publish executable
protocol, pinned inputs and all failures; ask unaffiliated engineer to
execute with clean dependencies and audit leakage/metrics.
Same-host deterministic rerun is not independent validation. No claim
of peer review or publication beyond open repository.

## CEREBR8 end goal
MAP records competing representations and provenance; MODEL learns
predictions and verifies generalization; OPTIMIZE selects informative
observations with complete acquisition accounting; CORE controls
accept/reject decisions and recursive stability. A future recursive
adapter should propose an interpretable representation, acquire
budgeted evidence, validate independently, retain audit trail, and
rollback or abstain if gates fail. A possible PIP or Learn application
would compare memory organization strategies under explicit user
consent, separate controlled human research and safeguards, not treat
uncertain recollections as fact.

The Gateway interpretation is a motivating analogy only. These results
do not support claims of subjective AI awareness, altered conscious
states, accessing information not observed, or resolving P vs NP.
