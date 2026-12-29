# RRA-006–008 research decision record
2026-12-29. All three primary gates missed; preserve all results.
[Prospective protocol](RESEARCH_PROGRAM_006_008.md).

| Experiment | Decision | Why next? |
|---|---|---|
| 006 transfer | Scratch residual-guided search is reference; do not promote macro adaptation. | A learned vocabulary may bias search; vary retention/forgetting, search diversity, and task shift with matched total work. |
| 007 inquiry | Retain sampled and full active identification as reference, no general guarantee. | Active data produces much higher verified success but shares a leverage-based gate; measure independent predictive error and coverage, including rejected models. |
| 008 metareasoning | Don't promote contextual bandit; retain sampled fixed policy. | The current gate/penalty cannot distinguish justified abstention from an incorrect accepted model; delayed validation is an imperfect proxy. Improve the evidence objective before adaptive selection. |

All 1,152 + 720 + 5,184 = 7,056 new policy-world(-budget) rows and summary
values reproduced in a second local execution (excluding elapsed times).
Combined with 003–005, 11,136 policy-world(-budget) records. 35 unit
tests passed locally. Same code, same generators and same environment;
not independent scientific replication. Code/test protocols and evaluation
results committed separately, with no retrospective threshold adjustments.

## CEREBR8 objective
MAP: record alternate representations and evidence with provenance; archived
representations are hypotheses, not unquestionable facts. MODEL: select
observations to discriminate models, verify predictions with untouched data,
and allow abstention. OPTIMIZE: compare true accuracy, coverage, time,
memory and information cost rather than proxy cost alone. CORE: keep
validation external to the learner and require improvement over simple
references before promotion. The future user-controlled external memory
(PIP) and CEREBR8 Learn could use this as a question-selection and
retrieval architecture. Human benefit is untested; no human subject,
neural activation or consciousness experiment was run. The work neither
proves P=NP nor indicates information outside the available environment.

## Proposed next protocols (not run; no retrospective gate changes)
- **009: representation flexibility** — preregister task shifts, compare
  scratch, frozen, recursive and a bounded retrieval-or-reset policy using
  both prior search budgets and instrumented elapsed/memory costs. Test
  whether allowing an explicit "ignore learned library" mode improves
  generalization and decreases incorrect acceptance. Use an external
  symbolic-regression comparator if available; preregister heldout families.
- **010: verification independent of acquisition** — repeat continuous
  identification on fresh tasks with a common independent validation
  budget, record ungated prediction errors even when abstaining, estimate
  coverage/risk, empirical interval calibration, novel-law rejection and
  actual computation. Compare data acquisition to fixed sampled and full,
  plus an established external identification baseline.
- **011: abstention-aware metareasoning** — only after 010 calibrates the
  outcome signal; test risk-constrained or uncertainty-aware utility,
  matched fixed reference, frozen and adaptive selectors; factorial
  delay/no-delay and shift/no-shift, separate tuning/validation/test
  streams. Reward correct abstention on unfamiliar systems rather than
  penalizing all abstention; blind evaluation truth remains evaluator-only.
- **Bridge to cognitive augmentation** — after robust independent
  verification, separately preregister an open-weight model representation
  intervention and a consent-based external memory/learning study
  (retention, transfer, user burden and calibrated confidence). Do not
  assume artificial symbolic programs are phenomenologically conscious.

The sequence prioritizes information acquisition and verification before
expanding autonomous recursive changes. No unrestricted self-modification.
