# RRA-028 — Acquisition improves geometric proximity, not the joint gate

**Decision: primary and joint H28 FAIL. No promotion to trusted CORE update.**

[Prospective protocol](PROTOCOL_028.md), public prefit commit
[9c4ff86d](https://github.com/JonnyFaeth/CEREBR8/commit/9c4ff86d931ccb5692332066907577d09315b34d),
[raw method rows](../../experiments/rra/rra028/runs.csv),
[all split and queried-label IDs](../../experiments/rra/rra028/splits.json),
[complete metrics](../../experiments/rra/rra028/summary.json),
[replay and raw checks](../../experiments/rra/rra028/REPLAY_CHECK.json).

## Primary (16 new-equation task-folds; four previously seen system families)

Each arm uses the same common initial 32 labels, 32 selected eligible labels,
32 model selection labels, and 32 calibration labels = 128. Fit count is four per
kernel or polynomial row and 32 per robust-RRA row. All target quartile rows
remain inaccessible to the query sampler. The target-covariate method has access
to test **features**, not labels, and is transductive. It optimizes geometric support;
it cannot know whether new nearby observations are scientifically informative.

The development-selected simple comparator pair and primary kernel query control
were both **random acquisition with Kernel Ridge** (fixed before new-file fitting).

| Query policy, Kernel Ridge | Macro NRMSE ↓ | Mean test D90 ↓ | Supported | Accepted | Wrong accepted / accepted | Catastrophic total / accepted |
|---|---:|---:|---:|---:|---:|---:|
| Random | 2.447246 | 6.315023 | 4/16 | 2/16 | 0/2 | 7 / 0 |
| Space filling | 2.560564 | 5.234890 | 3/16 | 3/16 | 2/3 | 7 / 1 |
| Target coverage | 2.394923 | 5.219967 | 5/16 | 3/16 | 2/3 | 7 / 1 |

Targeting improves test-covariate D90 by **17.34%** relative to random, but the
ungated macro NRMSE improves only **2.14%**, below the frozen 10% objective.
The target arm passes the descriptive no-family-degradation >10% subgate but
fails 5% accepted-risk (66.67%), 70% coverage (18.75%) and zero accepted catastrophe
gates. The optimistic geometric ceiling is only **6/16 = 37.5%** for ALL query
methods; even using every legally eligible pool covariate cannot meet the gate
for at least 10/16 folds. This bound is necessary but not sufficient and ignores
the calibration-error gate. It proves the combined gate cannot reach 70%
within this particular disjoint geometric holdout design, not that real-world
coverage can never improve. In development the bound is 14/40 = 35%.

| Family | Random mean NRMSE | Target mean NRMSE |
|---|---:|---:|
| Barmag | 2.499306 | 2.394509 |
| Glider | 1.410282 | 1.324291 |
| Lotka–Volterra | 4.637496 | 4.756342 |
| Van der Pol | 1.241899 | 1.104551 |

An admitted target-kernel Lotka–Volterra fold (lv2 highest-y, fold 3) had
calibration NRMSE 0.290805 and feature-distance Q90 0.011400 vs calibration
0.305146, yet test NRMSE **13.06334**. This is counterevidence to treating
geometric closeness plus internal calibration error as sufficient reliability.
No labels were used by the selector/gate to decide this outcome, and no
post-outcome threshold change was made. Max error random=12.50930,
spacefill=13.06418, target=13.06334. All three have seven catastrophic test blocks.
At matched ceil(70%) coverage (12/16=75%), target and random both have
8/12 wrong predictions (66.67% risk), compared with spacefill 9/12 (75%).
Rank-based matching is a descriptive comparison, not a revised deployment rule.
Zero bad among two random admissions is not safety evidence.

## Secondary and negative evidence

| Stage and learner | Random macro NRMSE | Spacefill macro NRMSE | Target macro NRMSE |
|---|---:|---:|---:|
| Development kernel | 10.871841 | 10.906896 | 10.779340 |
| Development polynomial | 26.674829 | 63.812339 | 32.903321 |
| Development robust RRA | 4.204033 | 2.628944 | 2.692167 |
| New equation kernel | 2.447246 | 2.560564 | 2.394923 |
| New equation polynomial | 7.546395 | 156.237106 | 19.559103 |
| New equation robust RRA | 3.089760 | 7.198539 | 5.801716 |
| Measured buck kernel | .216176 | .278607 | .226424 |
| Measured buck polynomial | .135227 | .179544 | .126296 |
| Measured buck robust RRA | .136677 | .139337 | .126219 |

The target-acquired robust RRA and polynomial learners are worse than their
random-acquisition controls on new equation files. Improvements on the existing
buck recordings for these secondary learners do not override primary failure;
all three target learners pass support on just one of four buck blocks, each
with zero bad accepts; random/spacefill admit none. Measured task has different
target construction and NRMSE scale and may not be pooled with simulated
derivatives as a common predictive objective. It uses current measured input
and output to predict next output from a separate reused validation recording,
not closed-loop control or new physical interventions.

## Resource and reproducibility audit

40 development folds, 16 new-file folds and 4 secondary measured folds yield 60
split records, 180 acquisition lists and 540 method rows. All 128 paid-label
availabilities, disjoint partition IDs/eligible queries and fit counts checked;
7,200 completed candidate fits across method rows, no execution failures or
warnings. Method rows are dependent and not independent experiments; repeated
label availability and acquisition costs across model rows should not be
mistaken for unique physical observations or CPU time. In new-file primary:
target geometry required 377,600 computed pairwise distance entries and
10,444,800 score-cell evaluations versus spacefill 208,896 and 104,448, random
zero selector geometry. Query actual process CPU over 16 folds: .0225s target,
.00761s spacefill, .00126s random; fit CPU .0500/.0443/.0475s respectively.
These are descriptive same-host timings (not FLOP or hardware-matched evidence).

Full replay on same host reproduced all 540 rows x 38 non-timing fields exactly;
split JSON byte-identical, summaries equal excluding timing. Raw check verifies
all 180 query lists contain 32 distinct eligible rows only and same-record
test IDs disjoint from train/selection/calibration/pool; all gate flags recomputed.
Unit toy tests verified heldout-target perturbation leaves query selections,
model expressions and gate decisions unchanged. No evaluation outcome used for
comparator selection, model selection, acquisition or gate design; no post-freeze
changes. New files' original Git SHA1/SHA256 and licenses verified. Prior Strogatz
families already seen, measured files reused, dependent geometric folds;
the experiment is **not** blind or independent confirmation.

## Decision and next steps

- Label count and geometric support are both distinct from model error and meaningful
  reliable prediction. The new-file primary and joint gates fail. A larger free
  unlabelled pool or nominally closer inputs alone is not an established solution.
- A future separately frozen study should contrast (1) genuinely newly obtainable labeled
  evidence in a target-adjacent domain with an independent still-unqueried test set,
  (2) disagreement/error-aware acquisition from already eligible domains,
  (3) simple random- or space-filling alternatives and domain-specific conventional learners.
  In an actual scientific system, acquiring an observation requires a legitimate obtainable
  measurement; one cannot relabel fixed test rows after observing the failed result.
- Isolate whether near-duplicate covariates with divergent targets, distribution shift, or
  model misspecification weaken the gate; this study cannot distinguish those causes.
  A small retrospective public test does not establish selective probability guarantees,
  generalization, exact structural truth, or neuroscience/AI-consciousness claims.
