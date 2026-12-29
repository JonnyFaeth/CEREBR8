# RRA-009–011: prospective protocol, 2026-12-29

Motivation: RRA-006 learned macros underperformed scratch; RRA-007 active
acquisition dramatically improved gated success but reused leverage in the
gate; RRA-008 adaptive policy underperformed and penalized all abstention.
The new experiments separate these effects. All primary gates below are
frozen before evaluation. Synthetic software research, not human/AI
consciousness evidence, P=NP, or independent validation.

## 009 — representation flexibility, retention versus reset
H9: a gated retrieval-then-reset policy improves verified novel-law accuracy
by >=5 percentage points over **scratch and frozen**, has no higher
novel+control false acceptance than scratch, and uses no more total charged
work than scratch at the 160k ceiling. Report 40k ceiling as secondary.
Eight seeds 900..907; 8 calibration tasks (four foundation laws twice,
shuffled), 12 novel tasks (6 foundation-related new compositions and 6
different primitive compositions, shuffled), 4 controls (2 random label,
2 high-frequency pseudorandom deterministic functions). Independent
integer coordinates 0..63 (16 fit, 12 gate) and 64..127 (24 latent
holdout); output a*f(x)+b with random nonzero small integer a, b.
Every third novel trial Gaussian noise .03*latent train standard deviation
(floor 1). Gate NRMSE <=.08 for both train and validation; evaluator
holdout NRMSE <=.15 using observed training std, floor 1. Controls can
be predicted if expressible: report actual false acceptance, not
pretend all stress cases must be wrong. Task-type labels never exposed
to search. Same macro/beam code as 006. All policies use scratch
calibration and learn up to 12 unique admitted roots of size >=4
for the library-using policies. On evaluation compare:
- scratch (whole ceiling, no library); frozen (whole ceiling, frozen library);
- recursive (whole ceiling, verified root promotion); reset (frozen library
  search up to one-third ceiling, if no gate pass use remaining metered
  work to restart scratch); reverse (scratch one-third then frozen library
  if no pass), a fixed order control.
A gate admission stops search, even if it turns out wrong; no test label
effect on search/promotion. Search phases share one budget, charge actual
work including library promotion unit, no reset charge beyond search
work; time and per-run peak traced Python allocation measured in a
separate identical replay of the policy-world search (instrumentation
changes time; record timings from untraced run separately). Work units
are proxy not FLOPs. Calibration and controls included in overall work.
Report seed paired deltas, prospective gates, coverage, conditional
accuracy, noisy and family strata. No PySR/gplearn available here; scratch
residual-guided beam is internal reference, not external SOTA.

## 010 — gate-independent continuous identification and calibration
H10: sampled active vs random improves **ungated latent holdout success**
(derivative RMSE<=.15 AND rollout RMSE<=.10) by >=15pp on in-library
worlds and reduces mean derivative RMSE by >=10%; sampled gate
must abstain on >=80% of stress cases, false accept <=10% of all cases,
and IID noisy split-conformal coverage >=85%. All components required.
Eight seeds 1000..1007, 24 worlds each (18 linear/quadratic/controlled,
6 sin/quartic stress; shuffled; noise .02/.12 alternating). Same
continuous generator family as 007 but fresh seeds. All policies
observe exactly 18 of same 48 training points, independent gate/calibration
set 24 (12 gate RMSE, 12 interval residuals), 24 widened latent test and
3 rollouts as in 007, plus 24 fresh noisy IID test points in [-1,1]^2.
Fit all models, including ultimately rejected. Random, sampled 8-candidate
and full leverage acquisition use identical degree-two ridge model
(ridge .1, same inverse-update algorithm). Additional external
scikit-learn Ridge degree-three polynomial random comparator on identical
random observations, alpha=.1, no separate intercept; higher representation
capacity, not matched compute. No validation values observed until all
18 acquisitions. Gate is independent of leverage: gate RMSE <=.10+sigma
and split conformal half-width q <=.20+2*sigma. q is order statistic
ceil((12+1)*.90)=12 of 12 absolute calibration residuals. Evaluate
noisy IID interval coverage and width for all fits, plus selective
risk/coverage curve at width multipliers (.5,.75,1,1.25,1.5,2) with RMSE
condition fixed. Split conformal marginal coverage relies on exchangeability
of IID noisy cal/test, not guarantees for shifted latent rollout or
conditional-on-acceptance intervals. Report ungated results, correct
acceptance, wrong acceptance, rejection of both correct and incorrect
fits, stress strata and paired seed deltas. For external baseline count
same observation budget; numerical work proxy not comparable to internal,
record wall time and dependency version. No tuning on heldout results.

## 011 — audit-aware metareasoning (pilot if H10 fails)
H11: pooled evaluation latent evaluator utility loss of adaptive selector
>=5% below both lowest-mean-loss fixed and frozen selectors; wrong
acceptance fraction <= best fixed +2pp, correct acceptance >= best
fixed -2pp; calibration-inclusive pooled loss <= best fixed; no factorial
cell loss >5% above its best fixed. All components required. If 010 fails
any gate, run this prespecified 011 as a downstream pilot only, no
promotion even if H11 passes. No threshold edits based on 010.
Six seeds 1100..1105, 2x2 factorial no delay (outcome delivered next
episode) vs delay (3 episodes), no shift vs shifted evaluation. 32
calibration and 48 eval tasks per cell/seed. Calibration 8 per (price
1/500, noise .02/.12) context, shuffled; default eval balanced; shift eval
75% expensive and 75% high noise, shuffled independently. Stress
frequency every sixth episode in calibration/unshifted and every third
in shifted eval (sin/quartic during calibration, cubic/tanh in eval).
Use same world stream within same shift condition for both delays.
Fresh generator seeds separate from 010; 010 gate unchanged. Compare
fixed random/sampled/full plus frozen calibrated contextual selector and
adaptive contextual lower-confidence-bound selector as in 008, restricted
to 3 actions. All policies observe common 18 acquisitions+24 independent
gate/cal labels+12 audit labels. Independent noisy audit uses coordinates
[-1.25,1.25], labels only delivered at due episode; audit pass if residual
RMSE <=.15+sigma. For a decision admit/reject, audit loss = work proxy +
price*54 + 20000 for admitted but audit failed + 5000 for rejected but audit
passed; no decision penalty for justified abstention. Charge audit work
for predictions, selector overhead, delivered updates, all calibration.
No test truth in policy choice or feedback. Evaluation loss uses same
cost and penalties but independently known latent derivative/rollout
success (admit failed =20k, reject successful=5k, reject failed=0).
Audit imperfect (separate diagnostic audit-vs-latent mismatch). Delayed
outcomes queue; frozen/online same exploration calibration, frozen
discards late calibration feedback after phase boundary; adaptive uses
delivered outcomes only. Fixed policies do not pay selector overhead.
For untried actions choose one, else lower confidence bound
normalized mean loss/20000 - .20*sqrt(log(1+n)/count); pending counts
avoid duplicate untried actions; compare full episode costs and
per-cell metrics (paired conditions not independent). Record outcomes
even when abstaining, coverage, incorrect acceptance, justified
abstention, audit mismatch, actions, actual and evaluator loss.
No unrestricted self-editing, code generation, or human experiment.

## Existing research and reproducibility
Conformal: Angelopoulos & Bates, https://arxiv.org/abs/2107.07511.
Ridge reference: https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html.
See 006–008 for DreamCoder, SINDy and confidence-bound prior art.
scikit-learn baseline version pinned separately; main algorithms use
the standard library. Repeat all deterministic records holding environment
constant; measured time and allocation peak not deterministic.
External research and independent validation still necessary.
MAP retains fallible representations and evidence; MODEL verifies without
selection-gate confounds; OPTIMIZE compares information and computation
costs; CORE requires evidence before promoting strategy. Potential
PIP and CEREBR8 Learn uses would need separately preregistered,
consented human-workflow tests; none are conducted here.

### Implementation clarifications before benchmark execution
009 uses a keyed deterministic hash-like PRNG mapping for stress labels,
and unrelated random-label controls. The trace replay instruments each
search (not the generator, evaluator or whole process); peak bytes are
Python allocations only, not RSS. The library promotion unit is reserved
by the underlying search. The stored program is not updated by a test.
010 computes the interval from the second half of validation only; audit
and IID datasets are generated separately, and the audit is not used by
010. External ridge3 uses scikit-learn 1.8.0 with PolynomialFeatures and
cholesky fit; only the candidate model predictions, not coefficients of
the truth, are used. 011 computes the independent audit in the evaluator,
delivers only aggregated audit loss to the selector at the prescribed due
step (not latent evaluator loss), and uses the same fixed gate as 010.
The test and audit families share the generator structure, not observations.
