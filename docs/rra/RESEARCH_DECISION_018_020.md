# Decision after RRA-018–020

Date 2026-12-29; [prospective program](RESEARCH_PROGRAM_018_020.md).
All joint gates missed. Preserve all results. No new production policy.

018: new class-aware gate improves development risk but fails shifted
calibration and evaluation. High-noise/skewed-support cells exhibit
disproportionate risk. Do not tune retrospectively; keep 012 narrow.

019: active Lasso passes high-noise Van der Pol and external measured
vibration conditions (2/5); lower-noise Van der Pol favors STLSQ;
Lotka–Volterra support recovery fails. A bounded active-sparse
solver-selection policy needs prospective verification on new systems.

020: three exact nonlinear-term AST recoveries on one held-out law
family, all independently verified with latent numerical criterion.
Feedback improves fixed polynomial, but random grammar improves more
overall; very low verifier coverage. Preserve grammar search and all
proposals as research prototype, not autonomous self-improvement.

## Proposed next research, not run

**021 — adaptive evidence for verification under joint shift.**
H21: on new synthetic law families crossed with noise/support, a
verification strategy choosing challenge locations for maximum
disagreement among candidate models lowers accepted risk to <=5%,
coverage >=70%, stress rejection >=80%, cluster upper risk <=10%,
under the same total paid evidence budget as frozen 012. Use independent
random challenge comparator, variance-only and consensus-only scoring,
separate development/calibration/eval, preregister sample sizes and
guard against asking only convenient questions. Explicitly estimate
risk per noise/support cell; narrow coverage not counted as success.
Why: 018 pinpoints the combined high-noise/shift failure.

**022 — independently selected sparse solver and rollout rejection.**
H22: a model-selection policy using development evidence to choose
among Lasso, STLSQ, OMP and Ridge achieves >=10% lower worst-case
multi-horizon error than best fixed budget-matched method under
>=80% coverage and zero divergence on new independent trajectories.
Require support F1 >=.8 when known, exact sensor/label and fit accounts;
held-out measured records, no optimizing the old vibration test.
Compare confidence and rollout calibration separately.
Why: 019 indicates method-by-system heterogeneity; retrospective
best-method selection is not evidence of prequential adaptation.

**023 — representations that are reusable and independently falsifiable.**
H23: fixed-budget grammar search with canonicalization and model
disagreement-guided evidence can beat random grammar by >=10% on
fresh held-out families and transfer verified compositional subtrees
to related but not identical tasks, without reducing verifier coverage.
Measure exact/syntactic recovery separately from semantic-equivalence
probes; compare random grammar, fixed library, feedback-only, and
feedback + adversarial queries. Freeze a candidate archive on dev only,
no memorizing test expressions; equal fit, state, label and AST-evaluation
budgets, or clearly report tradeoffs; include unseen primitives outside
grammar as abstention control. H21/22 must qualify before integrating
into CORE. Why: 020 provides exact isolated structural recovery but
feedback underperforms random search and gate is overly restrictive.

## CEREBR8
MAP proposes and records expression trees and their origins.
MODEL evaluates predictive and structural hypotheses independently.
OPTIMIZE chooses informative observations under accounted costs.
CORE uses calibrated failure/coverage and multi-step stability checks;
retain, revise, or abstain. Longer-term PIP/Learn may map human memory
organization with explicit consent and separate study; no claim of
human learning efficacy, subjective AI consciousness, altered states,
extra-information access, or P vs NP. External independent reproduction
and review remain open; same-host replay does not substitute.
