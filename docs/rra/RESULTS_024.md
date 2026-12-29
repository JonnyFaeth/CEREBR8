# RRA-024 results — extrapolation-sensitive symbolic search
**Joint qualification FAIL.** The prespecified robust feedback objective reduces error vs the unchanged feedback variant, but not vs the development-selected random search. Reliability is obtained at insufficient coverage. These are useful failure data, not a basis for automatic CORE promotion.

## Frozen comparison and reproducibility
- [Protocol](PROTOCOL_024.md), [data manifest](../../data/external/rra024/manifest.json), [runner](../../scripts/run_rra_024.py) were committed before execution (GitHub freeze `661c5ca2e5b33a01103dfb77ee3e94f849866580`).
- [All 356 raw method rows](../../experiments/rra/rra024/runs.csv), [exact splits and transformations](../../experiments/rra/rra024/splits.json), [summary, frozen hashes and gates](../../experiments/rra/rra024/summary.json). All executions succeeded; no warning or nonfinite row, no exclusions.
- 4 previously published Strogatz derivative tasks (16 development folds), three additional system families (6 derivative tasks, 24 test folds), and the independent-source measured buck identification/validation records (4 folds). All methods within a fold have the same labeled observations; no target from the test block enters selection or gate. GP program count, RRA coefficient fit count and kernel fits are not interchangeable compute metrics; timings from one host and cores are descriptive. Rows are not independent observations; there are three novel simulated system families, not 24 statistically independent systems.

## Held-out derivative prediction
Macro family mean normalized RMSE and median of 24 test blocks; lower is better. Error >2 is catastrophic. Coverage and risk are from the *same fixed* separate calibration and support gate in each method. Accepted risk uses accepted rows as denominator.

| Algorithm | Mean NRMSE | Median | Max | Catastrophic /24 | Accepted /24 | Wrong /accepted | Mean CPU s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Static RRA | 87.5140 | .4562 | 1995.4815 | 6 | 12 | 1/12 | .00134 |
| Random RRA (development-selected comparator) | .7682 | .3257 | 3.9746 | 2 | 12 | 0/12 | .00133 |
| Feedback RRA | 1.1494 | .3721 | 6.1882 | 4 | 11 | 0/11 | .00130 |
| Robust feedback RRA | .8762 | .3721 | 5.1522 | 2 | 11 | 0/11 | .00231 |
| gplearn32 | 1.1607 | 1.0175 | 3.7937 | 3 | 1 | 1/1 | .00789 |
| gplearn2560 | 1.1164 | .5544 | 4.4981 | 4 | 9 | 1/9 | .56424 |
| Polynomial Ridge | 16.6028 | .2420 | 326.3964 | 6 | 11 | 0/11 | .00347 |
| Kernel Ridge | .6830 | .3152 | 3.8117 | 1 | 12 | 2/12 | .00284 |

Candidate choice and gate are independent of calibration and evaluation labels respectively. Robust feedback lowers macro mean by **23.77%** vs feedback, halves catastrophe count (4 to 2), and has equal median to displayed precision. But it is **14.06% worse** than random; kernel Ridge is retrospectively strongest on the heldout primary error metric, not promoted as a development-selected winner. The robust search used ~1.78x mean process CPU of unchanged feedback due to extra validation geometry and unlabeled candidate probes; equivalent proposal/label budget is not equivalent computation.

### Family means (each family two derivatives × four test blocks)
| Method | Bacterial respiration | Predator/prey | Shearflow |
|---|---:|---:|---:|
| Random RRA | .04075 | .44029 | 1.82346 |
| Feedback RRA | .04474 | .64433 | 2.75910 |
| Robust feedback RRA | .04909 | .64886 | 1.93050 |
| Kernel Ridge | .07996 | .75957 | 1.20939 |

The adverse shearflow1 fold (seed 240801) again illustrates the extrapolation mechanism: static chose degree-seven monomial with selection NRMSE .1614 and calibration .3969 yet final 1995.4815; polynomial Ridge degree four had calibration .1054 and final 326.3964. Both were rejected based on covariate support, even though calibration alone would admit them. Robust error 5.1522 on this block still exceeded the catastrophic threshold; unchanged feedback 6.1882. The robust search's growth prior dampened but did not solve extrapolation. On all 24 heldout blocks, the support check alone failed 11 (a ceiling of 13/24 coverage); calibration disallowed two additional robust predictions. The gate caught both robust catastrophes and admitted 11/24 (45.83%), all within .5 NRMSE. This is selective performance on a tiny serially dependent set, not a population risk bound. Improving coverage requires independently supported evidence, not retrospective threshold relaxation.

### Frozen gate decision
- 10% improvement over strongest development-selected comparator: **FAIL**.
- 10% improvement over unchanged feedback: **PASS**.
- No family >10% worse than comparator: **FAIL**.
- No increase in catastrophes vs comparator: **PASS**.
- Observed accepted risk ≤5%: **PASS** (0/11); no claim of population risk control.
- Coverage ≥70%: **FAIL** (11/24).
- No catastrophic accepted blocks: **PASS**.
- Zero robust execution failures: **PASS**.
- Joint: **FAIL**.

On development-only data robust .89588 vs random .99606, prior feedback 1.23913, kernel Ridge 1.01216. Random was locked as comparator (best non-robust mean) before heldout fitting, irrespective of later outcomes.

## Separate measured-record finding: one-step buck converter
Observed current input and output predict next observed output in a separate validation record; not a rollout or controller. Unchanged and robust feedback each .13772 normalized RMSE (.18064 mean physical RMSE in recorded output units), static .13573; gplearn2560 .11844 (.15541 physical); persistence .11501 (.15089 physical). Robust accepts 1/4 with no bad acceptances. Dependence on observed previous output makes persistence particularly strong; no symbolic method superiority or new measurement-efficiency claim follows. Additional methodology work should evaluate longer horizon against persistence and linear state-space, with appropriately isolated recordings.

## Interpretation and next test
P1's extreme blocked-fold errors were real, not an evaluation glitch. Extrapolation-aware selection can dampen catastrophic feedback behavior, but the simpler random search and a kernel baseline remain competitive or stronger. Evidence favors measuring input coverage and explicit abstention before trusting a model. It does not justify tuning the gate on these test families or asserting a new general-purpose algorithm. Future observation acquisition should target uncovered *input regions* on development/calibration data and assess heldout families unseen by the tuning procedure; compare to strong non-symbolic analogues as well as symbolic systems. A credible confirmatory program needs more independent system families, external review, matched end-to-end costs, and prospective power analysis. RRA-025 and -026 separately test memory and revision; 024 does not establish those capabilities.

Same-host repeat of the frozen full run reproduced all 356 rows exactly on every non-timing field, identical split JSON and identical summary excluding timing. See [replay check and archive hashes](../../experiments/rra/rra024/REPLAY_CHECK.json). The original fit remains archived untouched; this duplicate is computational repeatability, not independent replication or a second confirmatory experiment.
