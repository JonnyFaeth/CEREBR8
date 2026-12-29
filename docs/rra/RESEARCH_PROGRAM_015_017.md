# RRA-015–017 prospective protocol

Frozen before benchmark execution. The reference RRA-012 verifier is unchanged:
IID max(RMSE/(.10+sigma), conformal halfwidth/(.20+2*sigma)); challenge
max(IID, challenge RMSE/(.15+sigma)). Thresholds 1.0 old IID, .7 strict IID,
1.1 challenge. Ground truth is evaluator-only.

## 015: transfer and economy
H15: a frozen gate transfers to trigonometric and hinge model libraries on
new scalar controlled worlds (not new neural representations). Each library
has six features, 24 worlds per seed (16 in-library, eight out-of-library);
six development seeds 1500–1505, six calibration seeds 1506–1511, 16
evaluation seeds 1512–1527; noise .02/.08/.16, alternating symmetric and
skewed training support, challenge support [-1.5,1.5], evaluation [-1.25,1.25].
48 unlabeled training points, sampled variance chooses eight candidates per
step with ridge prior .1. Train 12/18, 24 IID and 6/12 independent challenge
labels; 24 separate IID audit observations (evaluation only). Derivative
RMSE <=.15 and rollout RMSE <=.10 qualify correctness. Use same worlds
and acquisition prefixes for comparisons. Primary 18+24+12 gate must meet
wrong/accepted <=5%, in-library accept >=70%, stress abstain >=80% in
each class in each split; seed-cluster bootstrap 95th percentile risk <=10%
in each evaluation class (2,000 resamples, seed 15099). No retuning.
Secondary 12+24+6 must independently pass same gates and lose at most
2 percentage points correct accepts relative to primary in evaluation,
with at least 20% fewer paid labels; report all combinations. No promotion
if a single class fails. Seed bootstrap is descriptive, not universal guarantee.

## 016: measured forecasting uncertainty
H16: rolling residual calibration, with no change to fixed point predictions,
covers >=85% on each new measured test series at <=110% mean fixed interval
width. Nominal 90%. Monthly NOAA Nino 1+2 1950–2010 and Mauna Loa CO2
1958–2001 (weekly values aggregated to monthly means when >=2 valid weekly
values; missing months remain missing, no interpolation). Use rows with
12 consecutive observed monthly lags; features from prior observations,
target month index determines chronological 60/20/20 train/calibration/test
using complete monthly calendar; fit Ridge alpha 1 on standardized lag
features with train-only scaling, compare seasonal 12-month and last
observation persistence. Fixed conformal quantile from calibration;
rolling same size residual window initialized with calibration, updated
only after each outcome is revealed. Report test dates, counts, RMSE,
coverage, interval width, and first/second half coverage. No post-test tuning.
Point forecasting and uncertainty isolated from acquisition; serial
dependence means no exchangeable conformal guarantee.

## 017: recognized system identification benchmarks
H17a: on published Lorenz equations (sigma=10, rho=28, beta=8/3),
synthetic trajectories from scipy solve_ivp with independent starting
states; 16 seeds 1700–1715, four train paths (125 samples each after
discarding first 0.5s), two held-out paths, .01-second sample grid, exact
state observations and derivative label noise .5 or 2.0 (absolute units).
Budget 48 derivative vectors. Normalize states by fixed scales 20, 20,
30, polynomial degree 2. Compare sampled variance vs random (same Ridge
alpha .1 on identical library) and actual scikit-learn Lasso alpha .02
on random AND active evidence (no intercept, library bias). Also independently
implement standard sequential thresholded least squares (threshold .25
in scaled-coordinate coefficient units, ten passes) on both. Report
held-out derivative RMSE, true support F1 (threshold .25), and 0.25s
rollout RMSE on held-out starts. H17a requires sampled-Ridge mean derivative
RMSE <=90% of random-Ridge and <=110% of best sparse comparator at both
noise levels; no inference to arbitrary symbolic law discovery.

H17b: SysIdentPy buck converter identification and validation CSVs, separate
recordings, downsample every 12 rows as upstream tutorial. Polynomial
degree 2 features from two output lags, current input and two input lags;
scale features using training coordinates only. Budget 24 labels from
identification; compare random/active Ridge and Lasso (alpha .02); full
Ridge and persistence references. 32 seeds 1750–1781. A lagged-output
feature exposes past measured output; label budget counts selected targets,
not all sensor observations. Evaluation: one-step RMSE on validation,
10-step recursive rollout with observed initial two outputs and provided
input sequence, nonoverlapping windows. H17b requires sampled Ridge
mean one-step and rollout RMSE <=90% random Ridge and <=110% best OTHER
budget-matched estimator. Report full baseline separately. No physical
intervention, no proof of causal mechanism. Data repository MIT license;
provenance upstream tutorial. This is external data, not independent
replication. PySINDy install unavailable in current runtime; report
actual sklearn baseline and independent STLSQ implementation rather than
claim PySINDy execution. Independent environment/reviewer remains open.
Both H17a/b must pass before any promotion. 

## Sources
* NOAA Nino 1+2, statsmodels v0.14.3; public domain as documented in
  https://github.com/statsmodels/statsmodels/blob/v0.14.3/statsmodels/datasets/elnino/data.py
  CSV original Git blob c692bc94567455bfc166a5975db8b15df987b442.
* Keeling & Whorf (2004), Mauna Loa CO2, statsmodels v0.14.3;
  public domain as documented at
  https://github.com/statsmodels/statsmodels/blob/v0.14.3/statsmodels/datasets/co2/data.py
  CSV original Git blob 506036d959f371d45926c7b73db297c3d73c7f90.
* Brunton, Proctor & Kutz (2016), PNAS 113:3932–3937,
  https://doi.org/10.1073/pnas.1517384113 (Lorenz, sparse identification).
  Canonical equations also at https://github.com/dynamicslab/databook_python/blob/master/CH07/CH07_SEC03_SINDY_Lorenz.ipynb.
* SysIdentPy buck data repository pinned commit
  919596b161f30176b66b449c715f678aad08fe17:
  https://github.com/wilsonrljr/sysidentpy-data/tree/919596b161f30176b66b449c715f678aad08fe17/datasets/buck
  buck_id blob 69b1b6b574fe487d3ba4e545071b7d0e457c634b;
  buck_valid blob 85affa385c40cd07ad677114623beb327bbb140e.
  Upstream tutorial https://sysidentpy.org/user-guide/tutorials/multiobjective-error-reduction-ratio-overview/
  and book https://sysidentpy.org/book/5-Multiobjective-Parameter-Estimation/.
  Repository LICENSE is preserved alongside raw data; original instrumentation
  metadata not independently verified.

## CEREBR8 connection
MAP retains competing mathematical representations; MODEL validates against
fresh evidence; OPTIMIZE measures information costs; CORE refuses to
deploy an unqualified policy. PIP and Learn are downstream hypotheses:
no inference about subjective awareness, P=NP, access beyond observations,
or human cognition follows from these numerical benchmarks.
