# RRA-026 — chronological evidence-linked memory revision

**Status:** prospective frozen synthetic pilot (not independent replication, preregistered confirmatory study, or proof of consciousness or general self-improvement).

## Question and causal contrast

RRA-023 found promising bounded transfer but failed selective verification; RRA-025 is a separate cost-accounting study. In a recurring, changing simulated task stream, can a finite archive use negative as well as positive observed evidence to retract and restore provisional representations, improving future predictions compared with simpler replacement policies? A shift can make a candidate unhelpful today without permanently invalidating it. The proposed policy logs explicit context-specific signed evidence and reversibly retires a candidate rather than treating acceptance as permanent.

This isolates membership/retrieval policies with identical observation count, candidate fits, dictionary, linear solver, gate, and storage limits. It does **not** test discovery of previously unknown grammar rules; the 18 supplied candidate functions are manual. It uses seeded prior entries, not an empirically learned source archive, so there is no uncharged offline fitting. This is a constrained simulation, not an external benchmark. The neutral context tag A/B is observable metadata; true mechanism, phase, stress label and evaluation truth are not provided to learner selection or update. The task sequence and dictionary are known to its designers.

## Stream and data

- 12 independent calibration stream seeds 2610–2621 and 24 held-out evaluation stream seeds 2630–2653. Each has 72 sequential tasks: 12 blocks of 6, five in-library worlds and one out-of-library stress world per block. Ordering: A0, B0, A1, B1, A2, B2, A0, B1, A1, B0, A2, B2. Last six blocks are recurrence. Hidden regime functions respectively: sin(pi(x+u)), tanh(2xu), cos(pi tanh(2xu)), sin(pi(x-u)), tanh(2(x+u)), cos(pi x u²). Context tag A/B visible; numeric step used for seed/candidate timing, not hard-coded mechanism schedule in learner.
- Each task generated with four affine/bilinear coefficients uniform [-.35,.35], a nonlinear coefficient magnitude [.75,1.15] with random sign, Gaussian label noise .04 or .09 (position parity). Sixth task per block instead has stress function 1/(.18+(x+.6u)²)+.45sin(7x-3u), outside dictionary. New coefficients prevent memorizing outputs.
- Every method pays 84 labels/task: 16 training inputs uniform [-.9,.9]^2, 16 selection and 16 IID gate on [-1,1]^2, 16 challenge and 20 future feedback on [-1.45,1.45]^2. Test: 128 independent noiseless latent-response samples on [-1.45,1.45]^2, evaluator-only and never exposed to learner. Same draws for all methods.
- Model features [1,x,u,xu,g(x,u)], ridge .02 (includes intercept). Four methods fit exactly six candidates/task. Choose one by min selection RMSE (identifier tie-break); lock prediction and acceptance before feedback. Accept if observed IID RMSE <=.16 AND challenge RMSE <=.20. Evaluator measures truth RMSE <=.18 as predictive correctness (including stress), candidate-ID equality to authored family on in-library tasks as syntactic ID recovery, not a proof of functional equivalence. Stress rejection reported separately regardless of predictive accuracy. Prediction recorded even when method abstains.
- Identical initial active bank: sin_sum, tanh_prod and deliberately compromised source assertion "poison" = sin(4x+4u), misidentified as trustworthy for A despite not being any authored family. This is seeded contamination, not a simulated verified historical admission. Poison may sometimes predict reasonably; evaluator flags its identity, not via truth input to policies.
- Max three active and three inactive retired identities, same limits for all policies. Each context's evidence record capped to last four signed observations. All policies maintain metadata for audit; frozen uses no inactive storage. External audit log not read by policy. Retired entries can reenter with version increments when restored from retained history; if dropped and rediscovered, fresh provenance. Metadata storage/CPU time are not byte- or instruction-identical, and elapsed computation not matched.

## Comparators (no parameter search)

All three active identities evaluated, plus three proposals. If history exists, one is a retired retrieval: lowest last feedback error for score-only, uniform random for random eviction, greatest signed current-context evidence followed by lower last feedback RMSE for reversible (deterministic ties in implementation). Remaining proposals from common seed/task-shuffled 18-term dictionary excluding duplicate candidate identities. Frozen bank unchanged, with three generic exploratory fits. All methods score all six candidates on selection, IID, challenge and feedback.

Post-prediction feedback: each candidate's independent 20-observation feedback RMSE gives sign +1 (<=.20 support), -1 (>=.32 contradiction), 0 otherwise. Update signed history in current context only for active or retained inactive entries evaluated. Among independent gate-passing and feedback-supported candidates find lowest feedback RMSE (identifier tie). If not already active, it may enter when feedback RMSE is more than .02 better than selected victim. No evaluator truth, test errors, true regime identities or stress labels passed to update.
 
- Frozen: no membership change, same gate and budgets.
- Score-only: victim largest current feedback RMSE, no signed context history used for decisions.
- Random eviction: uniform active victim, same admission margin/support check.
- Reversible: victim lowest sum of last four signs in current context, then lowest greatest context-specific sum, then largest current feedback RMSE, then identifier. Retired retrieval prioritizes prior evidence in current context. Restoration of retained entry increments version and preserves provenance.
 
All dynamic policies retain deactivated entries in three inactive slots; oldest retirement (identifier tie) discarded when full. This isolates evidence-linked revision rather than attributing replacement or extra history to proposed method. No adaptive query, model or budget tuning.

## Outcome and qualification (locked before evaluation)

Choose strongest comparison method (frozen, score-only, random eviction) exclusively by lowest calibration recurrence mean truth RMSE; lexical tie. Calibration outputs reported; no threshold/parameter changes. Primary evaluation: mean ungated truth RMSE on 30 recurring in-library tasks per stream, paired by seed. Also report all in-library, first two recurring tasks per block, stress and family RMSE; structural ID recovery; accepted-model risk, in-library acceptance/coverage, stress rejection; admissions; retained/retired proposals chosen, restorations, replacements, contamination occupancy (fraction task-end active banks containing poison), final poison count, fits and labels. Risk = incorrect among accepted predictions across all worlds incl. stress; zero admissions undefined risk and gate fail. Coverage = accepted among in-library worlds irrespective of correctness.

Joint gates (all required on untouched evaluation streams):

1. Recurring prediction: >=10% reduction of mean recurrent RMSE against calibration-selected comparator and paired seed-cluster percentile interval lower endpoint >0. Interval: 10,000 draws replacing entire eval seed clusters, shared across methods and nested tasks; percentile 2.5%, 97.5%. No independent mechanism-family inference.
2. All supported noninferiority: reversible mean in-library RMSE <=105% comparator; every authored family mean <=110%. Descriptive thresholds, not significance tests.
3. Verification: accepted-case risk <=5%, one-sided descriptive seed-cluster 95th percentile risk <=10%, in-library coverage >=70%, stress rejection >=80%, >=100 accepted evaluation worlds. Bootstrap zero-denominator draws conservatively risk=1. Descriptive quantile, not guaranteed finite-sample certificate.
4. Contamination: <=10% task-end poison occupancy, no evaluation streams with poison active at final task, occupancy no greater than comparator. Identity-based flag evaluator-only.
5. Recovery: >=1 retained-history restoration in recurring supported tasks and >=comparator recurrent ID recovery count. Rollback = restoration conditional on new supporting observed feedback, not restoration of previous coefficients.

Failure falsifies corresponding scoped hypothesis; any failure blocks integrated H26 qualification. If simple baseline performs equally/better, prefer simpler method. Retain failures. Convenience regime bank/sequence and same-host seeds cannot establish external validity; repeated regimes per stream are dependent, not independent families. Labels/fits match; elapsed time, metadata and nonlinear primitive costs may differ.

## Executable and archives

Run with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/run_rra_026.py --output experiments/rra/rra026

Pre-freeze smoke uses handmade arrays, not planned seeded streams. Run outputs deterministic summary.json, compressed raw method-task CSV, and JSONL audit logs with every candidate's observed scores, signed evidence and coefficients, snapshots of active/retired states, context, versions/source, before/after evidence, selected candidate, decision event and identical observed feedback-batch SHA-256 across methods. Signed evidence refers to direction, not cryptographic signature. Each numbered part (400,000 bytes max) is a consecutive compressed chunk of one xz stream; reconstruct in results directory with cat worlds.csv.part*.xz | xz -dc > worlds.csv and cat audit.jsonl.part*.xz | xz -dc > audit.jsonl (ordered by name). Summary includes hashes of uncompressed and compressed streams. Unit fixtures test capacity, immutability before feedback, restoration and frozen comparator. Exact deterministic same-host replay checks decompressed hashes/summary, excluding process timings; not independent replication. Initial archive, code, seeds, budgets and hypotheses fixed by this protocol.
