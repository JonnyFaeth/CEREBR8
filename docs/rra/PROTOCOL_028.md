# RRA-028 — Covariate-guided coverage-seeking acquisition (prospective internal protocol)

**Question and falsifier.** RRA-024's hard support gate rejected 11/24 held-out blocks;
simply relaxing this gate would not justify trusting difficult extrapolation. Does allocating
a fixed budget of genuinely eligible observations to the largest public target-covariate
support gaps improve ungated prediction and qualification versus equally costly random and
space-filling acquisition? Primary test is heldout-file prediction with the same strong,
simple kernel learner across acquisition policies. A favorable geometry metric alone is **not**
evidence of predictive improvement or epistemic reliability.

## Data and fixed design

- All inputs are external published data from existing snapshots and four new original
  byte-identical files. [Manifest](../../data/external/rra028/manifest.json), [source provenance
  and license](../../data/external/rra028/README.md). Simulation data are labeled as such.
  Source hashes and Git object IDs are verified before each run.
- Development only: all ten prior Strogatz derivative files (lv1, vdp1, glider1, barmag1,
  bacres1, bacres2, predprey1, predprey2, shearflow1, shearflow2). The four previously
  unacquired second-derivative files lv2, vdp2, glider2, barmag2 are the **new-equation/file
  heldout-file evaluation**, not unseen system families or independent trajectories. Their
  first-derivative family members appeared in prior experiments. No new file outcomes inspected,
  fitted or scored before code/protocol freeze. Public, internally designed retrospective
  experiment, not external blind confirmation. Four families/four dependent folds per equation
  do not provide independent draws for reliable population intervals.
- For each 400-row derivative file, four geometric holdouts: 100 lowest x, highest x, lowest y,
  highest y public covariates (stable original-row tie order). Every fold's held-out target set
  is disjoint from its eligible label pool. Jitter-free ties/duplicates may reduce geometric
  separation; folds are not independent and can overlap across folds. From remaining rows,
  seeded permutation (seed 280000+100*task_index+fold, exact task order above then new files
  in listed order) provides disjoint initial train 32, selection 32, calibration 32 and
  remaining 204 eligible unlabelled candidates. Candidate pool sorted by source index.
  Selection and calibration **never queried or used in train**. Test labels are used only
  in scoring after all fitted model choice and admission decisions for that method.
- Test features are publicly observable **transductive** target inputs, not unknown future
  inputs. Geometry-only selection may target those features, but cannot query them or read
  their outcomes. This tests offline coverage-seeking observation allocation; new physical
  experiments or interventions are not enacted. All normalizers (both features and target)
  fitted on common 32 initial observations only: identical across acquisitions in the same
  fold. A zero std falls back to 1. This fixes NRMSE denominators rather than allowing the
  acquisition policy to change the scaling via chosen labels.
- Secondary measured robustness: prior buck-converter identification/validation recordings
  (input[t], observed y[t] predict observed y[t+1], teacher forced); four disjoint contiguous
  200-row blocks of the validation record, first 800 test targets. Seeds 289000–289003 choose
  32/32/32 from identification record, remaining rows eligible; zero test-target identity
  overlap across records, but adjacent rows can share observed inputs/outputs. This is an
  offline supervised next-step problem, not a claim about total sensing costs, closed-loop
  control or independent new measured validation. All prior files disclosed before testing.

## Acquisition and matched budgets

Every policy has the same initial train 32, acquired labels 32, model selection 32, calibration
32 (=128 total available labeled pairs). Selector receives **only** standardized initial train,
eligible and target feature matrices; no label inputs. Label retrieval occurs only after the
index list has been selected. The initial train plus selected eligible labels (64) fit models;
calibration labels never select models or modify the gate.

1. Random: seeded choice without replacement, seed+12345.
2. Space filling: greedy maximum nearest-initial-and-already-chosen distance on eligible pool,
   with stable first pool row tie; update nearest distances each step.
3. Target coverage-seeking: greedily choose the eligible candidate giving greatest decrease
   in summed **squared nearest-training distance to target covariates**. After each choice
   update those nearest distances; stable tie by smallest eligible source row. Does not use
   labels, predictive disagreement, residuals or test scores. A task can lack any well-placed
   eligible candidates so distortion of train distribution can degrade prediction. This is
   a straightforward coverage objective, not a claimed new active-learning method.

Three learners for each of the three acquisitions: primary **RBF Kernel Ridge**
(alpha .05 or .5; gamma .1 or 1; exactly four fits), secondary polynomial Ridge
(degree 1–4, alpha .05; exactly four fits), and secondary unchanged RRA-024 robust symbolic
feedback search (exactly 32 coefficient fits, same grammar/proposals/validation objective,
see [024](PROTOCOL_024.md); direct import of frozen module). All are selected exclusively by
their prescribed selection losses; no calibration fit or refit. The RRA learner's 32 fits are
not compute-matched to simpler four-fit baselines. Within each learner acquisition arms have
identical counts. Report wall/process CPU, actual pairwise query-distance evaluations and
score-cell counts (geometric calculations, not FLOPs; random has zero geometry query ops),
fit/program counts and all warnings. Acquisition executed once per policy and shared across
learners, with hypothetical cost charged per learner; do not sum across repeated method rows
as actual unique labels or hardware time. Completed fit/program counts are logged, failure
rows retain error and sentinel 1e6 (unknown partial attempted fits if fit fails); no dropping.

## Reliability, support ceilings and matched coverage

Use unchanged RRA-024 selective gate: accept a test block only if calibration NRMSE <=.5 and
test-feature nearest-training distance Q90 <=2 * max(calibration-feature Q90,1e-8).
Combined ranking score = max(calibration NRMSE/.5, test/calibration distance ratio with floor).
No random-label assumption or statistical guarantee. Compute Q90 of test distances to
**initial+all eligible pool** as an optimistic lower bound; initial calibration Q90 is an
upper bound on its value after adding any subset. Thus if even the optimistic test Q90 exceeds
twice initial calibration Q90 (floor), support qualification is impossible for any acquisition
subset, even using all eligible labels. Count all such test blocks; the remaining fraction is
an optimistic *coverage ceiling* under this support condition, not necessarily jointly attainable.
Report initial/test/calibration distances, attained coverage, score, and optimistic bound.

Independently score normalized equation error on every block, rejected or accepted.
Bad = NRMSE>.5; catastrophic >2; errors/nonfinite are bad catastrophic with explicit
1e6 sentinel. Accepted risk is number bad accepted / accepted (null if zero accepted).
Count all catastrophes and accepted catastrophes. Retrospective **matched coverage** comparison
ranks blocks by their covariate/calibration-only combined score, lex ties task then fold, per
model/policy within stage; risk among top ceil(50%) and ceil(70%) blocks, including failures
if needed to reach that count. This rank comparison does not replace or relax prospective gate.

## Frozen criteria and comparison

Run 40 development task-folds, lock comparator before new-file evaluation:
strongest random/spacefill control for kernel by macro system mean ungated NRMSE (equal
family weights), lexical tie; separately strongest simple control pair from
random/spacefill × kernel/polynomial (same criterion). New-file: 16 heldout-file folds
(primary), four measured folds (secondary); nine rows each = 540 records. Report every method
and stage separately. No claims that these are independent experiments. No test-family tuning,
no results-based comparator switch; 024 outcomes are background only.

Primary H28: target kernel >=10% lower macro mean NRMSE than development-selected kernel
query control. Joint additionally requires:
- no worse than either kernel control or the development-selected strongest simple pair;
- >=10% lower mean test feature Q90 than development-selected kernel query (note geometric units);
- no family >10% worse than that query control; catastrophic count <= control;
- accepted-case risk <=5% (nonempty), coverage >=70%, no catastrophic accepted;
- matched-70%-rank risk <= query control, zero target-kernel execution failures.

No false-positive control or confidence guarantee is claimed; a small public retrospective
dataset and dependent folds cannot satisfy the independent confirmation requirements.
Secondary outcomes compare robust RRA and polynomial data efficiency and measured prediction,
not used to override a failed primary or joint gate. A support lower bound can imply a failed
coverage requirement before observing labels; that is informative rather than a justification
for changing the gate after scoring.

## Execution

Pinned numpy 2.3.5, scikit-learn 1.8.0, gplearn 0.4.3. Single computational thread.
From repo: python scripts/run_rra_028.py --smoke and toy-only unit tests before freeze.
Only after publication freeze: python scripts/run_rra_028.py --output experiments/rra/rra028.
Retain split IDs, exact query lists, raw metric rows, all stage summaries, code/protocol/source
hashes and independent same-host replay comparison of all non-timing columns. Replay is not
independent external replication. No outcome-dependent amendments, no cognition or neuroscience claim.
