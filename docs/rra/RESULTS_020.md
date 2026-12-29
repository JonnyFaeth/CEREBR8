# 020 — compositional representation discovery: observed; joint FAIL

[Prospective protocol](RESEARCH_PROGRAM_018_020.md);
[summary](../../experiments/rra/rra020/summary.json);
[expression-level records](../../experiments/rra/rra020/worlds.csv.xz).
384 worlds, 1,152 method/world records, 36,864 candidate-five-coefficient
ridge fits. Search sees 24 training and 24 selection targets; verification
sees separate 24 IID and 12 wide-support challenge labels. Each method
has same 84 labels and 32 proposal fits; unequal AST-node feature cost
explicitly measured. Test uses independent 48 truth points and rollouts.

| Evaluation metric | Fixed polynomial | Random grammar | Feedback grammar |
|---|---:|---:|---:|
| Mean truth RMSE, in-grammar | .7638 | .5691 | .6241 |
| Family 0 RMSE | .9450 | .6896 | .7264 |
| Family 1 RMSE | .5826 | .4486 | .5218 |
| Nested AST selection | 0% | 32.81% | 84.38% |
| Mean roll RMSE | .0524 | .0478 | .0485 |
| Mean feature-cost proxy | 296 | 140.44 | 158.48 |
| In-grammar acceptance | 0% | 0% | 2.34% |
| Stress rejection | 100% | 100% | 100% |
| Accepted-case risk | undefined | undefined | 0/3 |

Feedback beats static on both evaluation families (23.13% / 10.44%)
and mean (18.30%), but random grammar beats feedback overall and
both families; H20 invention joint gate fails. H20 verification fails
coverage: only 3 of 128 in-grammar accepted; 0 wrong among 3 is not
evidence of general reliability. 0.0 bootstrap upper result with three
accepts should not be read as proof of zero risk; no-admission resamples
are assigned risk 1 and fewer than 5% occur here.

## Concrete structural recovery
Family 1 hidden nonlinear term (not the entire law) is tanh(2*(sin(pi*x)+u)).
The fixed primitives implement sin(z)=sin(pi*z) and tanh(z)=tanh(2*z).
Feedback generated and selected the exact two commutatively equivalent
AST forms below solely from training and selection outcomes; audit and
latent truth used afterward. Base affine/interaction coefficients learned
rather than copied from ground truth.

| Seed | Episode | Selected AST | Truth derivative RMSE | Rollout RMSE | Accepted/correct |
|---|---:|---|---:|---:|---|
| 2019 | 6 | tanh(add(u,sin(x))) | .02114 | 0.00467 | yes/yes |
| 2024 | 6 | tanh(add(sin(x),u)) | .02029 | .00199 | yes/yes |
| 2029 | 7 | tanh(add(u,sin(x))) | .10825 | .00522 | yes/yes |

Exact structural forms selected 3/64 family-1 worlds by feedback,
0/64 by random grammar, 0/64 by static. This is a bounded, pre-specified
grammar structural recovery count, not an all-equivalent-expressions
test. No novelty claim outside supplied grammar or beyond the chosen
structural forms. Nested depth is syntactic novelty proxy. No new
mathematical operation invented, no model weight/runtime self-modification.
The three recovered forms are a notable descriptive finding, but the
sample is small and joint comparative hypothesis fails.

Gate 018/019 also failed, so 020 remains exploratory standalone.
Need larger independent structural recovery test and discovery strategy
with active disambiguation, complexity penalties, and independent evidence.
