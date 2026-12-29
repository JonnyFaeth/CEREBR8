# RRA-006–008 prospective research program (2026-12-29)

Version 003–005 gates all failed. This follow-up isolates stronger synthesis,
continuous dynamics identification, and metareasoning under delayed feedback.
No claim about consciousness, P=NP, inaccessible information, or human efficacy.
The experiments are software-only synthetic benchmarks; independent
replication, external datasets and stronger external baselines remain needed.

## RRA-006 — transfer under a bounded search budget
H6: recursive macro learning yields >=10 percentage points more verified
accuracy than frozen macros on novel evaluation laws, with no increased
false-acceptance rate on controls and no greater total charged work across
calibration/evaluation. Compare strong in-house residual-guided beam with
no library (scratch), same beam with frozen learned abstractions, same beam
with recursive verified abstraction promotion, and plain size-prioritized
beam (size baseline). All share expanded AST grammar from 002; no target
labels or test coordinates at solver time. This is a symbolic-regression
style comparator, not the external state of the art.

Six seeds 600..605, each 8 calibration tasks (four earlier foundation laws
twice); 12 *distinct* new law templates beyond the 003 families, one episode
each per seed in fixed order (first six earlier novel, last six their
compositions; new independently implemented functions), 4 random/OOD
controls. Each world uses 16 training and 12 verification points from
integer x=0..63 and 24 disjoint holdout points x=64..127; x is either raw or
provided via metadata-decodable affine coordinates z=3*x+7, balanced
alternation. This tests coordinate handling, not blind decipherment.
Independent affine output parameters; measurement noise on every third
novel task (Gaussian sigma=.03 times train latent standard deviation; model
not given latent values); evaluate normalized RMSE relative to observed
training standard deviation (floor=1). Gate train and validation NRMSE
<=.08 each; verified holdout NRMSE <=.15. Controls independent random
labels and x^9+13*x with a ninth-power OOD stress test (may be expressible
by repeated cubes; this is an extrapolation control, not provably OOD;
report separately and do not call correct control predictions failures).
False acceptance on random or incorrect OOD holdout = accepted but
unverified. Report coverage and conditional accuracy.

Policies share 40,000 and 160,000 charged work ceilings per task; high
budget primary. Charge one unit per proposal even if duplicate or invalid;
each unique expanded AST evaluated costs N*(expanded nodes+8), proxy for
evaluation plus affine least-squares fitting; no caching; one unit per
library promotion check. Stop before exceeding budget (reserve one unit
for promotion). Max 28 AST nodes; beam width 16, six rounds, expand each
beam member by unary primitives/macros and pair with prior beam and x via
binary primitives, deduplicate, rank by training NRMSE or size. Gate on
first candidate achieving both thresholds; earlier rejected candidates
may be used for beam ranking. No holdout feedback. Learn up to 12 unique
verified nontrivial roots (size>=4) during calibration for frozen/recursive;
recursive only may promote further according to the same validation rule,
excluding controls only because the learning/evaluation phases are
explicitly defined before the run (do not pass control labels; allow all
evaluation inputs to be promoted if gate passes). All calibration and
evaluation work charged, with actual elapsed time descriptive. Primary
comparison both use identical ceilings, additionally require no greater
aggregate charged work; include per-seed paired deltas and accuracy-cost
curves. Fixed seed paths and exact target definitions recorded in code.

## RRA-007 — continuous noisy identification and experiment selection
H7: sampled active acquisition attains >=80% verified success on in-library
systems and either >=10pp greater accuracy or >=15% lower total observation
count with accuracy within 2pp of random. Also require >=80% abstention
on out-of-library stress controls. Secondary compare full active, passive,
and independent sparse-thresholded regression with random acquisition.
No inferred causal mechanism outside this simulated intervention setting.

Six seeds 700..705, each 24 systems (18 in-library, equally drawn from
linear, quadratic and controlled nonlinear families, 6 out-of-library
sinusoidal or higher-order systems). Draw coefficients continuously,
generate derivative f(x,u) on x,u in [-1,1]. Dictionary (1,x,u,x*x,x*u,u*u);
truth coded separately. Start with ridge prior matrix .1 I. Choose
observations from 48 independently sampled candidate coordinates, same
pool and preassigned independent measurement noise per world. Observe
minimum 6 and maximum 18, batch/checkpoints 6,12,18, independent of chosen
policy. Separate validation set of 8 at each checkpoint (fresh, charge all
queried labels), Gaussian noise sigma .02 or .12, alternating. Ridge
least squares (prior .1); sparse comparator threshold coefficient magnitude
at .10 then refit active subset. Confidence gate validation RMSE <=
max(.10,1.5*sigma) AND mean predictive leverage over validation coordinates
<=.35. If not accepted at max budget abstain. Passive fixed pool order;
random uniform unqueried; full greedy leverage x^T A^-1 x over pool;
sampled same score over 8 random unused coordinates. No test labels for
acquisition/gating. Holdout 24 independent states including wider x,u
[-1.25,1.25]; check latent derivative RMSE <=.15 and 3 independent
Euler rollouts (dt .05, 12 steps, heldout controls) state RMSE <=.10.
Count validation and acquisition separately, model fits, score evaluations
and deterministic resource proxy: 1 per feature vector preprocessing
(48+24 validation), d^2 per rank-one inverse update (d=6), d^2 per score,
d^3 per regression solve, d per predicted label and constant 1 per
selection; charge sparse refit same d^3 even if smaller. Count wall time
separately; matrix arithmetic proxy not actual FLOPs. Rollout/test excluded
as evaluator only. False acceptance on stress = gate accepted regardless
of correctness (report correct separately); they are not proved
unrepresentable to tolerance. Report seed-level paired differences and
noisy strata. Compare sparse comparator as SINDy-inspired, not full
SINDy implementation or external replication.

## RRA-008 — delayed, context-aware resource allocation
H8: adaptive context bandit improves cumulative penalized cost on the
heldout stream by >=10% compared with the best fixed action AND frozen
context policy, while within 2pp of both in verified accuracy. Penalized
cost uses actual resource proxy + declared observation price * acquired
labels + 20000 if validation abstains (delivered delayed); report latent
accuracy separately and actual unpenalized costs. Also compare validation
false acceptance on stress worlds, and all-stream calibration-inclusive
costs (adaptive must not be worse than best fixed on penalized cost).
No access to evaluation truth. No automatic promotion unless all gates
met and external replication follows.

Six seeds 800..805; fresh worlds using RRA-007 solver, 48 calibration and
96 evaluation per seed. Calibration balanced low/high noise (.02/.12)
and observation price (1/1000); evaluation shifts to 75% low-price and
75% high-noise, independently shuffled, with unseen cubic/tanh coefficient
families mixed in (one fifth using deterministic every fifth slot;
track separately). Prices and noise levels supplied as context, not truth
family. Fixed random, sampled, full and sparse; frozen context selector
uses calibration-only empirical per-context mean; adaptive contextual
lower-confidence-bound selector explores each action then chooses min
mean cost normalized by 20000 minus .20*sqrt(log(1+completed)/n) on
completed delayed outcomes (pending counts prevent unnecessary repeats
until observations arrive); frozen and adaptive use the same selector
during calibration. Outcome cost and gate arrive after 3 episodes;
neither learns from undelivered outcomes or holdout, frozen stops learning
at boundary (including outstanding calibration losses). Count all trials
and setup under each policy, plus 1 per action considered and 1 per
delivered update, no counterfactual oracle. Fixed actions incur no
selector overhead. Report context strata, selected action counts, pending
feedback, calibration and evaluation costs separately. Accuracy measured
on all tasks, with rejected as unsuccessful; stress abstention also
reported. Same seeds/streams per policy, separately from RRA-007.
If H8 misses, keep reference strategies; no tuning after seeing outcomes.

## Foundations and boundaries
RRA-006 relates to DreamCoder (Ellis et al.,
https://arxiv.org/abs/2006.08381). RRA-007 relates to SINDYc
(Brunton et al., https://doi.org/10.1016/j.ifacol.2016.10.249)
and active design, not a novelty claim. RRA-008 confidence-bound
selection is inspired by Auer et al. (2002),
https://doi.org/10.1023/A:1013689704352; no regret theorem claimed under
shift, delays, unnormalized loss or contextual sparse feedback.
MAP records provenance and verified abstraction; MODEL tests predictions
with new evidence; OPTIMIZE uses joint accuracy/resource comparisons;
CORE owns fixed acceptance and promotion gates. The PIP / CEREBR8 Learn
bridge would test user-controlled memory and learning against conventional
tools in separately consented research. None of these tasks measures
a brain, a person's learning, or AI phenomenology. Repeat non-timing
records locally; document all negative outcomes. No self-modifying code.

### Implementation clarifications (before evaluation)
RRA-006 uses a global top-16 beam over evaluated candidates rather than
separate depth layers. Candidates are generated lazily and duplicate attempts
are charged; size-prioritized ordering is the size baseline. Program tree
construction, sorting and Python overhead are not captured by work units
and are reflected imperfectly in elapsed time. Calibration roots are
promoted on the validation gate only; no control truth is supplied.
RRA-007 charges validation leverage calculations as scores and each
sparse refit rank-one update at full dimension; validation labels not yet
queried are inaccessible. RRA-008 freezes calibration estimates at the
boundary and discards late calibration updates for the frozen policy;
the adaptive policy receives them when due. Selection counts pending
actions when identifying untried actions, then uses delivered counts for
the confidence bound. No pending outcomes are used as observed losses.
