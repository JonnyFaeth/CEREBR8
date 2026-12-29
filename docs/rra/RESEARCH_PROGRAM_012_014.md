# RRA-012–014 prospective research program — 2026-12-29

Prior gates: 009 reset failed to outperform scratch; 010 active
acquisition improved ungated predictions but stress rejection failed;
011 audit-aware selector failed its predeclared joint utility gate.
No claim of human/AI consciousness, P=NP, inaccessible information,
or recursive self-improvement yet. Test verification before promotion.

## 012 — stress-aware verification (independent widened challenge)
Primary H12: frozen challenge gate on *untouched evaluation* has
wrong accepted / all accepted <=5%, acceptance on in-library worlds
>=70%, rejection of stress worlds >=80%; independent calibration split
must also meet the same thresholds. Zero acceptances cannot qualify.
Threshold development and qualification precede final evaluation; no
retuning on calibration or test. Baselines original 010 gate, stricter
IID-only gate, and independent challenge gate. The underlying fit is
the same sampled active 18-acquisition degree-two ridge per world.
All gate variants are charged the same labels: 18 fit + 24 IID
validation (12 RMSE + 12 90% split-conformal calibration) + 12 challenge
(noisy widened [-1.5,1.5]^2); IID-only policies ignore challenge.
Latent test and rollout use prior 010 success definition: derivative
RMSE <=.15 and rollout RMSE <=.10. The independent test domain is
[-1.25,1.25]^2; separate noisy IID interval test 24. Widened challenge
is NOT test truth; it is paid evidence. Interval coverage in IID noisy
data is distinct from conditional admission risk and latent error.
Dev seeds 1200–1203; qualification/calibration 1204–1207; evaluation
1208–1215. Per seed 16 in-library (linear, quadratic, controlled,
shuffled) and 8 out-of-library stress systems, 24 total, alternating
noise .02/.12, random continuous coefficients. Development stress sin
and quartic, independent calibration cubic and tanh, evaluation novel
rational, mixed cubic interaction, oscillatory coupling, and shifted
saturation laws (see generator, not presented as provably impossible
models; a stress law may approximate within tolerance). Generator
formula, truth, noise and sample coordinates are independent of fit.
Old IID score max(val_RMSE/(.10+sigma),halfwidth/(.20+2*sigma)).
Old gate score <=1; stricter IID and challenge score
max(IID score,challenge_RMSE/(.15+sigma)) each choose threshold from
(.4,.5,.6,.7,.8,.9,1,1.1,1.2) on development only. Choose highest
in-library coverage among qualifying thresholds, then lower risk,
then smaller threshold. If none qualify, choose lowest threshold as
diagnostic fallback and tag development failure (promotion requires dev,
calibration and eval success). Select separately for both gates, freeze,
then evaluate qualification and final sets. The only primary is
challenge. Report each split, seed, threshold, coverage, risk counts,
correct/wrong acceptance, justifiable rejection, stress abstention
and noisy IID interval coverage, risk-coverage sweep descriptive.
Do not claim distribution-free conditional rejection guarantees.

## 013 — resource-aware frozen stopping (pilot if H12 fails)
Primary H13: variable-budget sampled acquisition meets H12 risk,
in-library coverage and stress abstention in development selection,
independent calibration and evaluation, correct acceptance over all
worlds no more than 2pp below fixed sampled18, >=10% reduction in
mean *total* observed labels compared with fixed sampled18, and no
increase in mean charged work. All are required. If H12 fails, 013 is
pilot only no matter its results. Fixed variants sampled at 6,12,18,24,
random18 and full18. Dynamic sampled uses the identical sampled8
point selector, posterior design matrix, and fixed unlabeled 3x3 probe
grid at coordinates (-1.25,0,1.25)^2. Starting at 6 acquisitions and
every 6 thereafter stop if max(sigma,.04)*sqrt(mean probe leverage)
<= target, else continue to 24. No validation labels seen until stop.
Dev candidate targets .035,.05,.065,.08,.10; select minimum total
observed labels among policies satisfying all H13 criteria on dev,
tie lower work then lower target. If none, candidate minimizing
observations among those satisfying risk constraints and correct
acceptance (tie work then threshold), else smallest target, flag dev
failure. Use same challenge gate threshold frozen by 012; no adjustment
for new budgets. Dev seeds 1300–1303, independent cal 1304–1307,
heldout 1308–1315, 24 worlds each using corresponding 012 family
strata, fresh laws' coefficients and independent observations, new
seeds (family templates repeat across versions, not external validation).
Use same independent evidence checks 36 labels for all strategies,
total cost includes training and validation. Count acquisition matrix
work, selection scores, probe scores, final model and all evidence
prediction work. Log actual elapsed time separate (not FLOPs).
Peak traced Python allocation and untraced wall time on all eval
worlds in seed 1308 (separate trace replay, exact decisions checked).
Report Pareto table of error, coverage, accepted and rejected decisions,
training and total labels, work, memory, time; seed/stratum samples
in-library vs stress and low vs high noise. Because stopping and gate
are frozen, no episode-level audit/feedback exists to delay in this
experiment (delay ablation deferred to a future online policy rather
than pretending it applies). Test distribution shift strata explicitly.
No threshold selection on evaluation, no promotion without qualifying.

## 014 — external measured data and runtime portability
Separate observational time-series benchmark, no simulated generator.
Use public-domain statsmodels bundled annual sunspots (309 observations,
1700–2008, National Geophysical Data Center) and Nile flow (100 observations,
1871–1970, Aswan, Cobb 1978). Pin statsmodels v0.14.3 files and git blob
hashes in data/external/rra014/PROVENANCE.md. Copies acquired via public
GitHub connector; raw bytes verified. No network at runtime.
H14: sampled poly2 mean *original-unit* one-step test RMSE >=5% lower than
strongest other comparison on **both datasets**, >=85% mean empirical
coverage of nominal 90% split-conformal intervals on both. Report
all errors even if gate fails, do not call either dataset evidence of
causal discovery. Fixed chronological partitions: sunspots first 180
values historical fit-pool, next 60 interval calibration, final 69 test;
Nile 60/20/20. Nonoverlapping triples (lags y[t-1],y[t-2], target y[t])
within fit pool, stride 3, so no candidate target is supplied as another
pool covariate. Target budget 18 of 60 sunspot triples and 12 of 20
Nile triples; 12 fixed replicate selector seeds (1400–1411), paired
across algorithms. Normalize predictor and target using mean/std of
visible lag covariates only (not candidate targets, cal or test).
RRA uses same poly2 features and ridge .1, random, sampled8,
full leverage acquisition. Established external sklearn Ridge
linear AR(2) and polynomial Lasso (alpha=.01, max_iter=10000,
fit_intercept=False, same poly2 features) using same random chosen
triples; also persistence y[t-1], zero fitted targets, no learned coefficient.
The two sklearn baselines use no test labels and are not claimed SINDy
or symbolic regression. Chronological calibration/test one-step
predictions use prior actual measurements only; target never reused
to fit, select thresholds, or tune models in test. Nonoverlap avoids
direct leakage in retrospective pool but this is label-efficiency
simulation on recorded data, not active experimental intervention.
Use scalar residual conformal 90% interval with heldout cal block,
all test predictions and interval coverage (temporal dependence invalidates
naive exchangeable finite-sample guarantee). No gate threshold tuning
on test. Report per-seed results and mean errors; many replicated
policies share exact same single observed series/test years. 2 datasets
is narrow external test, not general validity, no novelty claim.
Portability: rerun deterministic 012/013 via CPython 3.13 system
runtime versus 3.12 primary runtime (same host, stdlib algorithms);
compare exact deterministic records or floating precision tolerance
and discrete decisions. 014 sklearn dependencies pinned for primary
runtime; if unavailable in alternate runtime, report limitation, not
independent replication. External symbolic regression and external
active identification package comparisons remain outstanding due to
available packages; observational benchmark is an initial external
test instead. No human or neural experiment.

All protocols frozen in repository before benchmark execution.
Reproduce deterministic records locally; timings/allocation excluded.
MAP: knowledge is fallible and provenance-tracked. MODEL: evaluate
on evidence independent from search/fitting. OPTIMIZE: compare risk,
inference, and resource costs jointly. CORE: do not promote failed
strategies. PIP and Learn remain future user-controlled applications
requiring separately consented human studies.

### Implementation clarifications (before execution)
012 in-library mix 6 linear, 5 quadratic, 5 controlled per seed.
The challenge gate score is max of IID and challenge scores; thresholds
are chosen on development only and frozen before calibration and
evaluation. 013 replay instruments the assess function (including
independent evaluation) using tracemalloc, not whole-process RSS.
Wall time field measures acquisition/model/gate, not test truth scoring;
seeds may be scheduled concurrently. 014 all intervals are calculated
in original units, and error is the mean of per-seed test RMSE, not a
pooled RMSE across dependent repeated predictions. Fixed and external
methods share the same chronological pools and same target budget except
persistence; persistence needs no labeled fit examples. Portability
on the *same host* is interpreter portability only, not hardware or
independent external replication.
