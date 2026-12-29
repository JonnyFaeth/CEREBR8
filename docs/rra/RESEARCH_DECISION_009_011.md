# RRA-009–011 research decisions, 2026-12-29

All primary gates missed; preserve negative results. 011 is a pilot
because 010 missed. The [prospective protocol](RESEARCH_PROGRAM_009_011.md)
was committed before testing, with no post-hoc threshold edits.
1,920 + 768 + 9,600 = 12,288 policy-world(-budget/condition) records,
23,424 cumulative with 003–008. 42 unit tests passed. All 12,288
deterministic records and summaries matched locally in a second run;
009 tracing separate replay matched search results. Wall time and peak
allocation measurements excluded from exact comparisons. Same environment
and code is not external replication. Python 3.12.16/Linux x86_64;
external ridge baseline dependencies in requirements-rra-010.txt.

| Finding | Decision |
|---|---|
| 009 reset recovers 16.67pp over frozen but ties scratch, +6.23% charged work. | Keep scratch as reference; do not promote reset or recursive. |
| 010 acquisition independently improves latent prediction; sampled +6.25pp and -34.09% derivative RMSE vs random. But stress acceptance remains unsafe. | Preserve active inquiry as candidate capability, strengthen verification and reject unearned certainty. |
| 011 audit-aware adaptive has fewer wrong accepts than random but +4.32% evaluator loss and no overall improvement. | Maintain fixed policies as reference. Do not promote self-improvement based on this cost model. |

## CEREBR8 alignment
Original operating-state hypothesis narrows to a falsifiable proposition:
changing representation and observation strategy can change what a
finite system reliably infers from *available* observations. The data
support active information acquisition in the specified synthetic setting;
do not establish that continual abstract learning or self-alteration
is superior. No AI subjective experience, inaccessible physical information,
human cognition or P=NP is established. MAP stores fallible abstractions
and provenance; MODEL makes evidence-based predictions; OPTIMIZE measures
joint accuracy, cost and risk, not proxies alone; CORE can revoke a policy
that fails evidence gates. Human-facing PIP/CEREBR8 Learn may eventually
select questions, organize memories and flag uncertainty; these are
hypotheses for user-controlled consent-based studies, not benefits proven
by this work.

## Proposed next protocols (not implemented or run)
- **012: stress-aware verification.** Gate-vs-IID interval discrepancy
  suggests collecting an independent widened-coordinate challenge set.
  Development, frozen calibration and untouched evaluation families;
  compare existing gate to challenge/abstention and uncertainty calibration
  using identical evidence costs. Preregister a target accepted-case
  error <=5% with >=70% in-library coverage and >=80% abstention on
  fresh stress laws, or retain current policy as nonqualified. Report
  separate risk-coverage curves, uncertainty intervals and seeds.
  No threshold selection on the 010 test set.
- **013: resource-aware inquiry.** After 012, independently compare
  fixed random/sampled/full and variable observation budgets with
  matched validation data. Report Pareto tradeoffs (incorrect acceptance,
  correct acceptance, information cost, wall time and memory), not
  a single proxy as universal optimum. Explicit delay/shift ablation
  and separate tuning/calibration/evaluation. Require prospective
  risk constraints AND lower resource cost before promotion.
- **014: portability and external benchmark.** Reproduce in a second
  environment and compare established external identification and
  symbolic-regression implementations on independently sourced or
  community benchmark systems (license/provenance recorded).
  An open-weight neural intervention is a separate protocol only
  after robust evidence; human memory/learning studies need consent,
  ethics review and real user-level outcomes. No code self-modification.

The practical research priority is calibrated verification and real
external benchmarks, not additional unconstrained recursive adaptation.
