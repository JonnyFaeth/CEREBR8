# RRA-017 — External system-identification benchmarks

**H17a and H17b both FAIL.** Frozen [protocol](RESEARCH_PROGRAM_015_017.md);
[summary](../../experiments/rra/rra017/summary.json);
[records](../../experiments/rra/rra017/worlds.csv.gz).
384 records (192 Lorenz, 192 buck; full/persistence duplicated as fixed
references across seeds). Published Lorenz equations simulated on new
initial states; external buck identification/validation recordings from
SysIdentPy data repository, MIT license and original blobs preserved.
See protocol for citations.

## Lorenz — mean held-out derivative RMSE (48 derivative vectors)
| Method | Noise .5 | Noise 2.0 |
|---|---:|---:|
| Random Ridge | 14.9803 | 14.1917 |
| Active Ridge | 10.8524 | 10.6866 |
| Random Lasso | 2.9480 | 2.2113 |
| Active Lasso | .7693 | .9104 |
| Random STLSQ | 1.3584 | 2.7962 |
| Active STLSQ | .3568 | 1.2968 |

Active-Ridge improves over random-Ridge by 27.56% and 24.70% but
fails the best matched sparse comparator criterion. Active sparse
methods outperform their random variants at both noise levels; this
is a predeclared comparison, not permission to promote the best on test.
Active STLSQ has very low derivative RMSE in low noise yet only .415
mean support F1, so good local prediction is not exact structural
identification. Support threshold .25 applies in scaled library units.

## Buck converter — mean validation RMSE (V)

| Method | Selected training targets | One-step | 10-step recursive | Divergence flags |
|---|---:|---:|---:|---:|
| Random Ridge | 24 | 1.4102 | 2532.3787 | 219 |
| Active Ridge | 24 | .7149 | 943.5267 | 53 |
| Random Lasso | 24 | .4501 | 93.6315 | 3 |
| Active Lasso | 24 | .3410 | 70.2949 | 4 |
| Full Ridge | 82 | .4815 | 1.0619 | 0 |
| Persistence | 0 | .5166 | 1.7270 | 0 |

Active Lasso wins budget-matched one-step comparison, but does not
support recursive use. Very large rollout losses include predeclared-in-code
numerical blow-up penalty (10,000 V sentinel; not actual measured voltages);
counts are flagged forecast steps, not distinct apparatus failures.
All methods use observed past target values as covariates (available
sensor readings); selected-target count does not capture the total
measurement cost. The feature standardizer sees training coordinates
only, including lagged observations. This is retrospective modeling,
not physical control or causal validation. Three sklearn Lasso solver
convergence warnings (20k iterations, tol 1e-6) recorded in each run;
results retained rather than quietly retuned. Actual scikit-learn
Lasso/Ridge and independent STLSQ, not PySINDy. Registry install of
PySINDy 2.0.0 failed; external independent researcher/environment
replication is still outstanding.

## Implication
Active evidence selection may be complementary to sparse symbolic
identification instead of replacing it. Recursion amplifies model error;
a one-step accuracy gate is not a deployment criterion. Next test
active+sparse with genuine stability/rollout qualification on new
held-out systems and complete acquisition accounting.
