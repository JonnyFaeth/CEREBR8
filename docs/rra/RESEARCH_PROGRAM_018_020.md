# RRA-018–020 prospective specification

Frozen before implementation and evaluation. H15–17 failed, so no
unqualified mechanism is promoted. All comparisons descriptive unless
explicit joint criteria are met. No post-test threshold/solver changes.

## 018 — new-model verification and factorial ablation
H18: representation-aware residual/leverage scoring with development-only
calibration attains <=5% accepted-case incorrect risk, >=70% in-library
acceptance, >=80% out-of-library rejection in each class in development,
calibration and evaluation; one-sided 95th seed-cluster bootstrap risk
quantile <=10% in each evaluation class. New libraries: RBF and rational,
six features each; evaluator supplies class, not formula identity. Cross
noise .03/.14 and symmetric [-1,1] versus skewed support (x [-.45,1],
u [-1,.45]); each cell 4 in-library and 2 stress worlds, 48 worlds/seed.
12 seeds each dev 1800–1811 and calibration 1812–1823, 24 evaluation
1824–1847. Stress formula families differ across splits. Pool size 48,
18 training targets chosen by sampled variance, 24 IID labels,
6/12 independent challenge targets (prefix), 24 evaluation truth points,
three 12-step Euler rollouts (correctness derivative RMSE <=.15 and rollout
RMSE <=.10). Compare old IID 1, strict IID .7, 012 challenge 1.1,
representation-aware calibrated score, abstain-all. IID score identical
to 012. New score max(median IID abs residual/(.05+sigma),
IID 90% conformal halfwidth/(.20+2sigma), challenge RMSE/(.15+sigma),
sigma*sqrt(max challenge leverage)/(.08+sigma)). Fit posterior leverage
using same acquired design, not challenge labels; robust median from
first 12 IID labels, interval from second 12. Candidate thresholds .4 to
1.6 step .1 by model class and budget; meet risk/coverage/stress on dev
then maximize correct acceptance (tie lower threshold); if none, choose
maximum correct acceptance subject to risk <=5% and coverage >=.10,
else abstain. 12-challenge primary, 6-challenge secondary descriptive.
No threshold selection on calibration/evaluation. Report ablations
by noise/support/class/budget, cluster bootstrap 2000 draws. Joint
intersection gate, no significance claims from stratified comparisons.

## 019 — stable sparse models: two canonical simulated dynamics and new
measured vibration records (offline numerical benchmark only)
H19: active Lasso, fixed prospectively as primary (not winning method
chosen on evaluation), reduces both held-out one-step derivative/target
RMSE and 20-step rollout RMSE by >=10% vs strongest budget-matched random
sparse comparator (Lasso, OMP or STLSQ), support F1 >=.8 each simulated
family, zero numerical divergence on test and accepts >=80% of models
under independent development/validation stability rule. Criteria apply
to each benchmark and each noise level (simulation). Full-data Ridge and
persistence references reported but not budget-matched. No control or
physical experiments. Known canonical Van der Pol mu=2 and Lotka–Volterra
a=1.5,b=1,c=1,d=1 simulation, degree-3 state features, fixed state scales
2 for both; derivative noise .03/.12. 16 new seeds 1900–1915, independent
train (4), validation (2), test (2) paths, uniform initial VdP [-2,2]^2,
LV [.5,2]^2, 125 pts/path at dt=.02, no shared trajectories. Use 64
derivative vectors on training path; whole pool state coordinates observed,
validation/test states charged separately. Current derivative estimates
are exact simulated derivative plus noise, not inferred from sensor data.
Ridge alpha .1, Lasso alpha .005, OMP fixed 4 terms per target (external
scikit-learn), STLSQ coefficient threshold .05, ten passes. Fit fixed
scaled-coordinate features without intercept. True support from formulas,
coefficient detection threshold .05. 20-step RK4 rollout (nonoverlapping
windows; 5-step metric also); numerical divergence threshold scaled-state
absolute >100 or nonfinite, replace with fixed 100 penalty and count.
Accept fitted model only if no validation divergence and validation
20-step RMSE <=.15 plus derivative RMSE <=.15; report all test errors
regardless acceptance. No refit on validation/test.

Measured: published nonlinear vibration benchmark, three channels in
the SysIdentPy tutorial (two inputs and one output); fixed source slices
lines 1–2048 identification, 8193–9216 validation, 16385–17408 evaluation
(the latter is inside upstream held-out record). All original samples
at native sampling; no domain-specific control. Four lags of output and
of both inputs, current two inputs, polynomial degree 2; standardize
base covariates from training only, fixed polynomials. Predict target in
training-standardized units; no target scaling on validation/test.
Budget 128 selected targets (seeds 1950–1965), active variance vs random;
Ridge, Lasso, OMP, STLSQ (same parameters); full Ridge and persistence.
20-step recursive prediction with observed initial output lags, known
future input sequence (retrospective), evaluate in training-standardized
output units, no divergence >100. Acceptance <=1 standardized-unit
one-step and 20-step validation RMSE and zero divergence. External
recording is a single held-out recording subset, not 16 independent
experiments. Account selected training targets, all training coordinate
observations (which include lagged targets), validation/test count and
rollouts; evidence budget is matched selected labels not matched physical
measurement count. sklearn 1.8.0 Lasso/OMP external sparse references;
STLSQ independent implementation; official PySINDy unavailable previous
run, not claimed. Compare elapsed time descriptively in separate optional
execution, deterministic operation accounting via feature-score candidate
evaluations, model fits and label counts.

## 020 — conditional representation invention (exploratory if 018/019 fail)
H20: constrained compositional grammar feedback search achieves >=10% lower
mean evaluation truth RMSE than a fixed polynomial search in EACH of
two in-grammar held-out law families, no worse than random grammar search
overall, selects nested AST absent from primitive library in >=50% of
in-grammar evaluations, and meets frozen 012 verification criteria
(risk <=5%, in-grammar acceptance >=70%, out-of-grammar rejection >=80%,
cluster-bootstrap upper risk <=10%). H20 is standalone numerical
qualification only; promotion also requires H18/H19. Synthetic scalar
controlled worlds, different *truth formula families* in grammar-dev
(seeds 2000–2007), model-selection (2008–2015) and untouched evaluation
(2016–2031), 12 worlds per seed (4 each two in-grammar and one stress).
Noise .03/.10 alternates, train 24 iid points support [-.8,.8],
selection 24 iid points [-1,1], audit 24 IID + 12 independent wide
challenge [-1.5,1.5], 48 independent latent test points [-1.25,1.25],
3 rollouts. All methods identical labels. Each proposes 32 distinct
candidate expressions, each fits precisely one five-coefficient ridge
model (base 1,x,u,x*u plus proposed expression). Ridge alpha .05.
Fixed polynomial candidates predetermined by exponent enumeration.
Random grammar generates 32 from identical grammar without using
feedback. Feedback grammar proposes 8 in each of 4 rounds, starting
random then mutating the best previous expression with a primitive or
operator; choose lowest selection MSE (tie lower AST node count then
lexicographic). Terminal x,u; primitive square, sin(pi*x), cos(pi*x),
tanh(2*x), exp(-x*x), abs(x); binary addition/multiplication. Bound AST
depth <=4, evaluate finite values; no oracle or truth during search.
Stable deterministic candidate de-duplication by expression string (not
semantic equivalence); nested nonterminal depth>=2 is novelty proxy, not
proof of new math. Fixed candidates 32 monomials total degree >=2
excluding x*u and low-order base terms. Training/selection labels reused
across proposals; label count equal, 32 ridge fits each, count AST nodes
as separate feature cost (compute not exactly equal; explicit proxy).
Archive every candidate string/score, selected expression, coefficients,
observations and test results including rejects. Gate frozen from 012,
not optimized on 020; no gate training on these worlds. Per split/family
and seed summary. No autonomous modification of runtime or code; grammar
is programmer-supplied search space. No claims of consciousness or P=NP.

## Provenance
* Van der Pol: canonical equations in Appendix B of
  article at
  https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/sparse-identification-of-nonlinear-dynamics-with-lowdimensionalized-flow-representations/B0A6BC75E087EE8F7B8100CF1185F29A.
  Lotka–Volterra: canonical predator-prey system, SINDYc
  https://arxiv.org/abs/1605.06682; coefficients chosen for this study.
* Noël & Schoukens, public vibration dataset DOI 10.4121/12954911.v1;
  upstream tutorial https://sysidentpy.org/book/10-Case-Studies/;
  SysIdentPy-data pinned commit 919596b161f30176b66b449c715f678aad08fe17,
  original full blob 40ae108359035d6eeca842285aa701f5818b04b2.
  Repository MIT license copied alongside three exact-line slices
  (LF-normalized endline). SHA256 listed in data/external/vibration/SOURCE.md.
  Slices selected by index before execution, not performance.
* 018/020 synthetic and entirely new seeds; not evidence for physical
  perception, subjective experience or complexity-theoretic claims.
