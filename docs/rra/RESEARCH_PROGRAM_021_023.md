# RRA-021–023 prospective protocol (2026-12-29)

Frozen before implementation and evaluation. Previous joint gates failed;
all new methods remain research candidates. No retrospective tuning.

## 021 — adaptive evidence under noise and support shift
H21: disagreement-based challenge qualification attains <=5% accepted-case
risk, >=70% in-library coverage, >=80% stress abstention for each class in
every split, one-sided 95th seed-bootstrap risk <=10% in each evaluation
class. Evaluation risk must also be no higher than random challenge
and in-library coverage within 5 percentage points of random (classwise).
Noise-by-support cell risk descriptive; label budgets fixed at 54.

Two new six-term supplied classes: cubic (1,x,u,x^3,u^3,x*u), wave
(1,x,u,sin(pi*(x+u)),cos(pi*(x-u)),x*u). Distinct stress functions by split,
noise .03/.14, symmetric versus skewed support as 018, 4 in-library/2
stress per cell; 48 worlds per seed. New dev 2100–2111, cal 2112–2123,
eval 2124–2147. Pool 48 coordinates, 18 labels selected by sampled
posterior variance of primary known class. Same 18 labels fit primary
and three different alternatives (degree-2, RBF, rational); no labels
for acquisition scoring. IID independent 24 labels (RMSE first 12,
90% conformal quantile second 12). Challenge pool 96 independently
drawn coordinates (24 per quadrant, extent 1.5), 3 labels per quadrant
for each policy: random, max primary leverage, min committee standard
deviation (consensus), max committee stddev (disagreement). No query
labels inspected in selection. Same pre-generated noisy values for
overlap paired; only selected query labels exposed/charged. No refit
after challenge. Test independent latent 24 points and 3 12-step
Euler rollouts; correct derivative RMSE <=.15 and roll RMSE <=.10.
Apply 012 score and fixed threshold 1.1 as descriptive baseline for
each policy; primary dev-calibrated threshold .4–1.6 by .1 selected
separately for each class/policy meeting 5/70/80 targets, maximize
correct accepts, tie lower; if none, maximize correct accepts subject
to risk <=5%, overall coverage >=10%, else abstain. No tuning on
calibration/evaluation. Record selected queries, score, risk, coverage,
stress, noise/support strata, measured labels, 4 fit count and score
evaluations; joint gate only, not claims of statistical significance.
Bootstrap 2,000 seed resamples same implementation as 018.

## 022 — adaptive sparse solver selection and stable recursion
H22: independently selected solver improves worst-group dimensionless
multi-horizon error >=10% vs strongest fixed-label estimator, >=80%
validation gate coverage and zero held-out divergence each group, mean
structural support F1 >=.8 in each simulation group. Worst-group error
=max across five groups of max(mean 1-step error, mean 5-step roll,
mean 20-step roll)/group scale (.15 simulation, 1 standardized measured
output); report all individual metrics and all rejects (no selective
test averaging). Best fixed baseline across groups chosen only for
evaluation comparison, not promoted. Adaptive selection costs four model
fits, each fixed method one; equal selected labels and query policy,
not equal compute. Report 4 vs 1 and actual score/coordinate counts.
Baseline all-data Ridge and persistence descriptive, not matched.

Simulated damped Duffing xdot=y, ydot=-.25y-x-.6x^3 and FitzHugh–Nagumo
vdot=v-v^3/3-w+.5, wdot=.08*(v+.7-.8w). New seeds 2200–2215, 10 independent
trajectories per seed/family, uniform initial [-2,2]^2, 125 points dt .02;
4 train, 2 selection, 2 independently gated validation, 2 untouched
test. Separate derivative target noise .03/.12 training only (latent
analytic derivatives for select/check/test, disclosed oracle limitation).
Four degree-3 polynomial models with states scaled by 2; 64 training
derivative vectors selected via active variance from same 500 coordinate
rows. Ridge .1, Lasso .005, OMP 4 terms per target, independent STLSQ .05
as in 019. No estimator gets formula identity as input. Select solver by
minimum max(selection one-step, 5-step, 20-step)/fixed scale, ties in
Ridge/Lasso/OMP/STLSQ order (any divergence assigned +1000 score).
Separate validation acceptance if one-step and 20-step RMSE <=.15
and no divergence; 019 RK4 guards and penalty; report latent support
in coefficient units threshold .05, not allowed in selection.

Measured independent source: DC motor/generator dataset of SysIdentPy,
pinned 500x decimation as upstream tutorial, 1000 rows; 500 training,
125 selection, 125 validation, 250 evaluation, chronological, no
cross-split lag history; all splits in one recording. Two output and
two input lags, degree 2, train-only feature scaling and output scale
from observed lagged training y, predict standardized output.
Budget 96 target labels via sampled variance, seeds 2250–2265, same
four models and full Ridge/persistence; measured gate one-step and
20-step <=1 standardized unit plus zero divergence. 20-step recursive
windows, actual initial two output lags / provided input trajectory
(retrospective not control); 5-step also report. Penalty at nonfinite
or abs standardized prediction >100, count failed windows. Report
warnings, selected indices, lagged coordinate rows, audit counts,
fit count and support unavailable. Measured repeat seeds share one
recording and thus not independent experimental subjects. No claim
of deployment or clinical relevance. Official PySINDy unavailable;
scikit-learn OMP/Lasso installed references.

## 023 — verified representation memory and falsifying questions
H23: frozen archive + disagreement queries improves mean latent truth
RMSE >=10% vs random grammar for EACH two related evaluation families,
does not degrade unrelated in-grammar family by >10%, wins over
feedback-only and disagreement-no-memory pooled related mean, in-library
coverage >=70%, stress rejection >=80%, accepted error <=5%, upper
seed bootstrap <=10%, coverage no worse than random grammar by >5pp.
Archive must contain >=2 verified distinct nonterminal subtrees and
memory-reusing selected representations in >=25% related evaluation
worlds. H21/H22 also required for integration; if failed, standalone pilot.
Evaluation truth formulas and all test labels unavailable to learner.
 
Grammar is 020 terminal x,u, primitive sq/sin/cos/tanh/rbf/abs,
binary add/mul, depth <=4; canonicalize recursively sorting commutative
children, deduplicate by canonical string, not equivalence. Numerical
equivalence diagnostic max absolute expression difference <=1e-8 on
64 independent deterministic probe coordinates; not universal symbolic
equivalence. Truth nonlinear term embedded in new independently sampled
affine/interaction offset and coefficient; noise .03/.10 alternating.
Archive training source worlds dev seeds 2300–2307, 12 worlds/seed,
4 each two source families sin(pi*(x+u)), tanh(2*x*u) and rational stress.
Each has 24 train, 24 independent selection, 24 IID + 12 wide audit.
96 distinct random grammar candidate fits, each five coefficients
(1,x,u,x*u,expression), ridge .05, selection MSE, then complexity,
then string; frozen 012 gate 1.1. Only accepted source expression
and its nonterminal subtrees (depth>=1) admitted, regardless of latent
truth; rank by source count descending, audit score ascending, string
ascending, cap 16 distinct, provenance source seed, episode, gate
score. No test or calibration archive mutation. Record source
candidate histories, all accepts/rejects, archive and costs. Verify
latent error only as evaluator post-hoc. Related target families
tanh(2*sin(pi*(x+u))) and cos(pi*tanh(2*x*u)); unrelated in-grammar
cos(pi*x*u^2), stress reciprocal with rotated input.
Calibration seeds 2310–2317 and evaluation 2320–2335, 16 worlds/seed
(4 each family). No calibration tuning; separate seeds and formulas.
Each policy uses same training 24 iid [-.8,.8], first selection
12 iid [-1,1], additional selection 12 from unlabeled pool 96
(24/quadrant [-1.25,1.25]); independent IID24 and challenge12 [-1.5,1.5],
48 latent truth probes [-1.25,1.25], 3 rollouts. 84 paid labels, same
32 distinct candidate fits, no refit on selection or audit.
Policies fixed polynomial, random grammar, feedback only,
feedback+disagreement without memory, frozen-memory+random,
frozen-memory+disagreement (primary). First 16 candidate models
trained (8 memory-seeded candidates if available; rotate deterministic
archive roots/subtrees and mutate to depth cap, otherwise random;
other policies random or fixed monomials). Rank on first 12 selection
points. Random policies select 3 random per quadrant from pool;
disagreement policies top 6 first-stage models' prediction stddev
max 3/quadrant, no query labels inspected until chosen. Score first
16 on combined 24 selection; remaining 16 fit and score on same
combined labels; feedback and memory policies mutate best current
candidate with .8 probability, memory policy may also mutate a
retrieved expression in .5 of those cases; fixed/random no adaptive
proposal. Final selection MSE then smaller complexity then lexical.
All AST and query histories, score, fitted coefficients, audit/rejection,
and exact/subtree recovery from evaluator saved. Risk and coverage
same correctness/gate as 020. Memory reuse means selected tree
contains any frozen compound (depth>=2) subtree. Invention/transfer
proof requires honest comparators and separate accepted-case criteria;
do not re-use 020 test expressions in archive. Costs count label
observations, 32 fits, score candidate evaluations and AST node-row
proxy; source pretraining is additional cost (not matched online),
report separately, no equal compute claim. Independent semantic probes
evaluate the candidate nonlinear term, not full learned function.
No runtime self-modification, open-ended cognition or P=NP claims.

## References and data
FitzHugh–Nagumo canonical model: Izhikevich & FitzHugh (2006),
https://doi.org/10.4249/scholarpedia.1349; study input I=.5.
Duffing canonical nonlinear stiffness, our fixed simulation coefficients.
Generator source case study https://sysidentpy.org/book/4-Model-Structure-Selection/
cites experimental DC motor/generator study and decimation factor 500.
Source data repository pinned 919596b161f30176b66b449c715f678aad08fe17,
datasets/generator/x_cc.csv blob 396a4936bfc912c4f47dd4f903e1143336967157
and y_cc.csv blob a751617b3a11c6ca3971e09d740809d946537b7e.
Decimated snapshot source lines 1,501,...499501, 500,000 raw lines
retrieved each channel by pinned ranges before run; MIT repository license
preserved. Independent source original calibration metadata not verified.
