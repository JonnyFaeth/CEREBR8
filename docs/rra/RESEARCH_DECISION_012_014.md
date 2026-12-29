# RRA-012–014 research decision log — 2026-12-29
[Prospective protocol](RESEARCH_PROGRAM_012_014.md).
H12 met all predefined split gates; H13 and H14 missed joint criteria.
1,152 + 3,072 + 6,408 = 10,632 new policy-world/forecast records,
34,056 cumulative with 003–011, 48 unit tests. All 10,632 deterministic
records and summaries reproduced in same environment, 4,224
non-instrumentation synthetic rows and summaries exact in separate
CPython 3.13.5 runtime on same host. Not independent external replication.
No retrospective threshold changes. H12 qualifies as a reference
verifier within specified synthetic protocol, not general real-world
reliability or permission for unconstrained self-modification.

| Experiment | Decision |
|---|---|
| 012 | Preserve frozen challenge threshold 1.1, risk and coverage gates on any future evaluation. Compare old and strict IID, do not assert general superiority. |
| 013 | Retain fixed baselines. Dynamic stop does not satisfy cost objective; don't promote. Fixed12 favorable evaluation but weaker dev, prospectively validate it instead of selecting on test. |
| 014 | Keep sampled/full acquisition candidate on external measured data; neither sampled policy beat strongest other comparator on both. Observational benchmark only, no causal claims. |

## CEREBR8 relevance
MAP stores representations as hypotheses and source provenance;
MODEL gathers independent challenge evidence before accepting a model;
OPTIMIZE accounts for verification/inquiry cost rather than treating
observations as free; CORE applies frozen risk, coverage, and cost
qualification before choosing strategy. PIP/CEREBR8 Learn could
eventually ask users questions, check inconsistent recollections and
flag uncertainty without pretending all memories are factual. This
would require separate consent-based human research. No AI subjective
consciousness, altered brain state, P=NP or inaccessible information
demonstrated by synthetic or forecasting results.

## Proposed next experiments (not run)
- **015: verification transfer and sample efficiency.** Freeze the 012
  threshold, develop entirely different candidate model classes and
  novel law families, wider noise/coordinate/support shifts, compare
  old/IID/challenge and matched fixed 12/18 acquisition. Independent
  development/cal/test, risk <=5% and >=70% in-library coverage with
  larger, independent evaluation; seek stable uncertainty bounds across
  world seeds and not just empirical point estimates. Calibrate a
  label-efficient challenge budget without retuning on 012/013 test.
- **016: external forecasting uncertainty.** Lock new temporal datasets
  or blocks not used in 014, compare rolling/prequential interval
  calibration to fixed chronological split and strong autoregressive
  references; target coverage >=85% at comparable interval width and
  predictive RMSE. Separate acquisition from model class, explicitly
  evaluate drift. Do not re-use 014 test years for gate tuning.
- **017: external system identification and independent replication.**
  Acquire an established public system identification benchmark with
  documented license and independent trajectories, and compare a real
  PySINDy/symbolic-regression implementation under matched evidence
  budget. Run on independently controlled environment and obtain
  independent review. Neural representation intervention or human
  cognitive study is a separate subsequent protocol with ethical
  safeguards, not assumed consciousness.
The research priority is qualifying the verification mechanism across
broader tasks, including measured data, not expanding autonomous
adaptation solely because one synthetic gate passed.
