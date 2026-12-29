# Recursive Reality Adapter: Evidence-Gated Symbolic Representation Adaptation and Cross-Task Transfer
### A retrospective study and prospective external benchmarking program

**Working manuscript v0.1 — 2026-12-29. Not submitted, peer reviewed, or independently replicated.**  
CEREBR8 open research initiative. Project lead: Jonathan Faeth. Human author list, affiliations, contribution statement, and approval to submit remain to be confirmed. AI research assistance contributed to code, analysis, literature search and drafting; human authors must verify all claims.

**Later follow-up available:** [manuscript v0.3 addendum (RRA-027–029)](MANUSCRIPT_ADDENDUM_027_029.md) and [manuscript v0.2 addendum (RRA-024–026)](MANUSCRIPT_ADDENDUM_024_026.md). This document retains its original experiment cutoff and claims.

## Abstract

Adaptive intelligence must form useful representations of its observations while recognizing when these representations do not justify reliable predictions. We investigate the Recursive Reality Adapter (RRA), an experimental family of bounded symbolic search, evidence acquisition, verification, solver selection and representation-memory methods. We consolidate 23 versioned experiments containing 111,180 archived records (not independent observations), predominantly simulated systems. Only RRA-001, -002 and -012 satisfied their respective full qualification gates; these gates differ across versions and do not establish a general-purpose verifier. The stress-aware gate in RRA-012 admitted 125 of 128 in-library held-out systems, including one incorrect admission (0.80% conditional risk), and rejected 64 of 64 designed stress systems. RRA-022 reduced worst-group normalized prediction/rollout error by 38.71% against the best fixed matched-label estimator, but used four rather than one fit and failed a high-noise qualification group. In RRA-023, a source-trained frozen symbolic archive paired with disagreement acquisition reduced mean held-out truth RMSE on 128 designed related target worlds from 0.8055 to 0.4368 (45.77% relative reduction; retrospective paired seed-cluster percentile interval 36.81–54.16%) compared with random search without memory. Exact nonlinear abstract-syntax-tree recovery was 20/128 versus 0/128. The archive imposed additional source-training and online expression-computation costs; 10/49 accepted target models were wrong, and in-grammar coverage was 49/192. Thus, transfer and discovery subgates passed, but joint verification failed. A frozen exploratory external-data pilot on four original Strogatz ODE benchmark datasets (four blocked folds, six methods, 96 completed evaluations) failed its primary feedback-search hypothesis: mean normalized test RMSE was 3.0240 for feedback versus 1.7390 random and 1.0741 static; independently maintained gplearn and polynomial Ridge were also run. Extreme fold-level extrapolation errors were retained. These results motivate explicit negative evidence, reversible admission, and cost-accounted, out-of-family transfer evaluation. They establish neither general autonomous self-improvement nor novelty relative to existing library learning and symbolic regression. An external benchmark pilot and a prospective confirmatory design are provided separately.

**Keywords:** symbolic regression; active learning; representation memory; selective prediction; transfer learning; system identification; reproducibility.

## 1. Introduction

A learner's ability to predict and intervene depends in part on the language in which it represents observations. A useful representation can reduce the complexity of fitting a family of problems; however, the presence of a compact or predictive expression does not establish its causal or physical correctness. The CEREBR8 project asks whether a computational learner can acquire, test and reuse candidate representations while maintaining auditable evidence of when its beliefs should be revised.

The original conceptual inspiration included altered operating states and human perception. Here an operating state is defined operationally as the learner's allowed representation library, evidence policy, search/solver budget and verification rule. A “world” is a task dataset or simulator, not a claim about hidden physical reality. This work does not measure subjective consciousness, extrasensory access, simulation cosmology, or computational complexity-class equality. P versus NP remains unrelated to demonstrating finite-instance practical improvements.

We distinguish (i) prediction improvement, (ii) structural recovery, (iii) risk-controlled acceptance, and (iv) efficient and reversible learning over successive tasks. These are different scientific outcomes. Memory reuse can improve (i) and (ii) while failing (iii); offline training can negate apparent improvements in (iv).

The research contribution at this stage is an auditable experimental record, including failures, and a testable integration hypothesis: evidence-provenanced reusable representations with disconfirmatory acquisition and reversible, calibrated verification may yield robust sequential transfer when all resources are accounted for.

## 2. Related research

DreamCoder learns reusable compositional program abstractions and a search-guidance model [1]. AI Feynman and PySR search symbolic expressions, and SRBench provides shared evaluation datasets and algorithms [2–4]. Sparse identification of nonlinear dynamics (SINDy) estimates sparse governing equations over candidate feature libraries [5]. Query by committee formalizes disagreement acquisition [6]; Robot Scientist work provides a precedent for automated hypothesis generation and empirical testing [7]. Selective classification, Learn then Test, and conformal risk control address the reliability–coverage trade-off under explicit assumptions [8–10]. Belief revision and continual learning are established fields [11–12].

These precedents constrain our novelty claim. Symbolic discovery, reusable libraries, active querying, abstention, and persistent learning are not themselves new. RRA's present source archive is frozen during target evaluation, not continually revised; provenance is inherited from admitted source models and does not individually validate stored subexpressions. Whether evidence-linked revision improves transfer or reliability beyond ordinary library learning remains unestablished. See [extended related work and reference list](RELATED_WORK.md) for the primary sources and benchmark alignment.

## 3. Methods

### 3.1 Experimental series and audit

We use the originally archived protocols, version-level summaries, code and raw CSV records, without retroactively redefining a qualification gate. [Evidence audit](EVIDENCE_AUDIT.md) provides per-version counts, comparators, limitations and gate status. Results across versions cannot be pooled as if drawn from a common design: task generators, policies, seeds, measured variables and qualification rules change. Raw rows include repeated policies on worlds and measured records, rather than independent experimental units.

### 3.2 Operational architecture

Each task has observations and a candidate representation grammar; a bounded search proposes expressions (and fits coefficients), optionally informed by an archive or feedback. Evidence acquisition chooses a finite set of paid labeled observations; separate selection/verification observations and held-out evaluator truth are used according to each protocol. The verification layer can accept or abstain. A future extension would append evidence-linked candidate entries and track supporting and contradictory observations, retiring or restoring entries under a specified update rule. That recursive revision extension is proposed, not implemented by RRA-023.

### 3.3 Representative designs

**RRA-012:** identical fitted models and allocated evidence evaluated under original, IID-strict and widened challenge gates. Thresholds were chosen on development only, then unchanged for calibration and final evaluation. Risk is wrong admissions divided by admissions, in-library coverage is admitted in-library worlds divided by in-library worlds, and stress rejection is rejected stress worlds divided by stress worlds. Each gate had 54 labels and 6,330 charged work units; the original gate did not need to consume challenge evidence for its decision.

**RRA-021:** compare random evidence and model-disagreement acquisition for two modeled families under original and development-calibrated verification thresholds. This separates the effect of acquiring labels from the decision threshold, subject to the simulated design.

**RRA-022:** Ridge, Lasso, orthogonal matching pursuit and a local sequential thresholded least-squares implementation use the same selected training labels. The adaptive portfolio fits all four and chooses from a distinct selection trajectory. Gate and final held-out rollouts are separate. Four simulation groups (Duffing/FitzHugh–Nagumo at two noise levels) and one measured DC-generator recording are evaluated. The simulations include analytic derivative targets; the measured recording uses lag-coordinate outputs, with repeated acquisition seeds sharing the same recording. No physical experiment or control is performed.

**RRA-023:** 96 disjoint source worlds with 96 candidate fits each generate an archive of 16 expressions/subtrees (9 at depth >=2). Twenty source models passed admission, including one incorrect model. No target information enters the archive, which stays frozen for 384 calibration/evaluation target worlds. Six policies include static, random, feedback, disagreement, memory + random and memory + disagreement. All have 84 online paid labels and 32 candidate fits per target, but expression complexity and amortized source costs differ. Held-out evaluator measures latent truth RMSE and structural recovery on two related families, an unrelated family and stress tasks. Exact nonlinear-term AST matching uses restricted canonicalization of commutative operators; it is not full semantic equivalence or complete-model recovery.

### 3.4 Statistical reporting

Original prospective thresholds govern version-level pass/fail, unchanged. We conducted a separate explicitly retrospective descriptive analysis ([analysis plan](RETROSPECTIVE_ANALYSIS_PLAN.md), [script](../../../scripts/consolidate_rra_effects.py), [outputs](../../../experiments/rra_consolidation/retrospective_effects.json)). Ten thousand paired seed-cluster bootstrap resamples estimate descriptive percentile intervals, retaining families/methods within seed clusters. RRA-022 resampling is stratified by simulated systems versus single-recording acquisition seeds; its interval is not a population inference over physical recordings. RRA-023 resamples 16 evaluation seed clusters, not 128 independent draws of task family distributions. Intervals are not multiplicity-adjusted, preregistered confirmatory tests, or guarantees under unseen distribution shift.

## 4. Results

### 4.1 Full experimental ledger

Of 23 version-level designs, only three passed their own complete gates (001, 002, 012). The qualification targets differ; no pooled pass probability is meaningful. See the [complete audited ledger](EVIDENCE_AUDIT.md). RRA-012's held-out challenge gate had 1/125 erroneous admissions (0.80%), 125/128 in-library coverage (97.66%) and 64/64 stress rejection. The original gate already rejected all evaluation stress cases and had 2/123 wrong admissions; it failed the development criterion. The difference is small on this specific held-out set.

The initial 001 known-rule-menu experiment observed 69.87 versus 247.44 mean counted primitive evaluations on the changing mixture (71.76% lower pooled proxy work), with 100% exact accuracy on 1,440 positive changing worlds for both compared methods. RRA-002 recovered 64/64 first-novel composed expressions versus 0/64 for the primitive-menu baseline; both scratch and frozen synthesis also achieved 64/64, so the result is representation-menu expansion, not superiority to synthesis generally. Adaptive proxy work was 8,848 versus 29,194 from scratch, but was 2.16% higher than frozen synthesis on first-novel tasks. Versions 003–011 introduced recursive macros, active querying, strategy switching and prediction with gates but repeatedly missed combined accuracy, reliability or work requirements. Versions 013–020 tested budget economy, historical forecasting, cross-family verification and bounded grammar composition; the historical sunspot/Nile runs in 014 failed their primary comparative accuracy/coverage gates. These results demonstrate that early constrained gains do not imply robust recursive gains. The full audit preserves the precise version-level comparators and denominators.

RRA-021 demonstrates why a low admitted-case risk is insufficient alone. In the cubic family replacing random with disagreement under the original gate lowered risk from 8.63% to 2.44%, while coverage fell from 87.50% to 53.39%. In the wave family risk fell from 2.72% to 1.11% while coverage fell from 95.83% to 94.01%. The development-calibrated approach failed its full requirements. A reject-everything policy would not demonstrate reliable knowledge.

### 4.2 Adaptive solver portfolio

| Method | Worst group normalized error |
|---|---:|
| Ridge | 1.5546 |
| Lasso | 1.0781 |
| OMP | 2.2913 |
| STLSQ | 12.6606 |
| Adaptive | 0.6608 |

Relative reduction against best fixed matched-label method: 38.71% (retrospective descriptive interval 9.48–46.79%). The adverse Duffing group admitted 75% with support F1 0.7853, below the gates of 80% and 0.8. Numerical divergence count was zero on the tested adaptive rollouts; this is not a stability guarantee. The adaptive method always selected Ridge on the single generator recording and matched fixed Ridge. Four model fits instead of one were required.

### 4.3 Source-trained symbolic memory

| Policy | Related family 0 | Related family 1 | Pooled related truth RMSE | Exact nonlinear AST / 128 |
|---|---:|---:|---:|---:|
| Static | 1.2069 | 0.9591 | 1.0830 | see raw records |
| Random | 0.9744 | 0.6365 | 0.8055 | 0 |
| Feedback | 0.9909 | 0.6569 | 0.8239 | 1 |
| Disagreement | 0.9655 | 0.6192 | 0.7924 | 1 |
| Memory + random | 0.4912 | 0.4144 | 0.4528 | 18 |
| Memory + disagreement | 0.4407 | 0.4329 | 0.4368 | 20 |

Against random, the primary policy improves pooled RMSE 45.77% (36.81–54.16% retrospective percentile interval), exact nonlinear AST selection +15.625 percentage points (9.375–21.094 pp). Its incremental improvement against memory + random is 3.54% (−7.65% to 12.42%) and exact selection +1.56 pp (−1.56 to 4.69 pp). That interval spans no improvement: memory, rather than disagreement, is the dominant observed difference, not proof of an independent acquisition benefit. Numerical probe equivalence was 22/128 and compound archive subtree presence 61.72% on related targets; presence is not direct causal proof of retrieval.

**Verification:** 10/49 wrong admissions = 20.41% (retrospective interval 12.20–28.57%); 49/192 in-grammar coverage = 25.52% (19.79–30.73%); all 64 stress worlds rejected. The full risk, coverage and upper-risk gate failed. We do not recommend promotion to a production CORE or automatic trusted-memory update.

**Costs:** 9,216 extra source fits, 8,064 extra source paid labels and 2,144,976 source AST-node-row proxy units. Every target method has 84 online labels and 32 fits; mean related-target work proxy is 10,545 for memory + disagreement, 8,142 for memory + random and 7,584 for random. At 128 future tasks, source amortization adds 63 labels and 72 fits per task, giving 147 labels and 104 fits; at 256, 115.5 labels and 68 fits. Counts are arithmetic scenarios, not demonstrated break-even points. Actual CPU, memory and total data acquisition must be matched in external tests.

### 4.4 External benchmarking

The [external benchmarking protocol](EXTERNAL_BENCHMARK_PILOT_PROTOCOL.md), unmodified upstream source data, hashes and executable runner were published before fitting in GitHub commit `b71e28ee35affd52255144e9ab489e4adc82e788`. Four original Strogatz ODE simulation datasets (400 rows each; quadratic, cubic and trigonometric targets) were acquired from the benchmark authors' pinned upstream repository. The four blocked folds each use the same 64 training, 32 validation and 100 test labels across six methods; remaining rows are unused. Four public task formulas match all original source rows within stated tolerance. These trajectories are correlated, with overlapping training data across folds; the benchmark is neither blind nor a random sample of all SRBench tasks.

| Method | Mean test NRMSE | Median test NRMSE | Fit/program count |
|---|---:|---:|---:|
| Static RRA | 1.0741 | 0.7107 | 32 |
| Random RRA | 1.7390 | 0.7384 | 32 |
| Feedback RRA | 3.0240 | 0.6470 | 32 |
| gplearn 0.4.3 | 3.4623 | 0.9984 | 32 |
| gplearn 0.4.3 | 2.8831 | 0.8998 | 2,560 |
| Polynomial Ridge | 51.4426 | 0.3295 | 4 |

All 96 evaluations completed, but **the predefined exploratory feedback hypothesis failed**: mean NRMSE was 73.9% worse than random (8 wins / 1 tie / 7 losses), 181.5% worse than static (9/2/5, using the protocol's tie rule). The median was better for feedback, not the prespecified primary mean. One barmag1 fold had normalized errors 35.431 (feedback) and 809.383 (polynomial), emphasizing sensitivity to extrapolation and the difference between average and typical behavior. Do not discard these observations. GP2560 outperformed feedback on mean but used many more search programs; polynomial Ridge had the best median. The cost units and operators are not equivalent. No exact symbolic equivalence or ranking of global methods follows. [Raw run rows](../../../experiments/rra_external_pilot/runs.csv), [splits](../../../experiments/rra_external_pilot/splits.json), [summary](../../../experiments/rra_external_pilot/summary.json) are preserved. The unchanged runner reproduced all 96 rows across all non-timing fields and identical splits on the same host ([replay check](../../../experiments/rra_external_pilot/REPLAY_CHECK.json)); 67 unit tests passed. The small pilot tests standalone search rather than frozen-archive transfer, disagreement acquisition or ongoing revision. It narrows, rather than validates, broader external generalization. A full SRBench evaluation and common-task DreamCoder/PySR evaluation remain to be performed.

## 5. Discussion

The most informative evidence is a dissociation: acquiring reusable representations improved predictions and structural recovery on deliberately related targets while correct admission remained poor. An intelligence system can therefore become more useful as a predictor without becoming more trustworthy as a knower. Learning a productive candidate language is potentially valuable, but candidate provenance and challenge evidence should be kept separable; the confidence of a compound expression cannot be inherited automatically from its source.

The observed source–target transfer fits a known library-learning mechanism, not a new theory of consciousness. The external pilot’s poor mean feedback performance warrants targeted investigation of domain coverage and extrapolation, with fold-specific negative results preserved, before more complex search is added. Our next contribution should investigate whether revisable evidence-linked memory and calibrated acceptance jointly improve sustained accuracy, retention and uncertainty under distribution shift at matched total resources. A negative result against a simpler frozen archive is publishable information and should prevent unjustified architectural expansion.

## 6. Limitations and threats to validity

1. Most worlds are generated by researcher-designed simulator families. Related targets intentionally share source substructures; transfer on unknown natural families is unproven.
2. Multiple versions, changed gates, repeated seeds and selected recent success metrics preclude treating the series as one confirmatory study. Retrospective intervals are descriptive only.
3. Equal online labels/fits do not equal equal offline cost or computation. Query label counts can omit history availability; work proxies differ from elapsed CPU.
4. Structural match uses incomplete canonicalization; numerical probes are not equivalence proofs. Accurate prediction does not establish causality.
5. Gate performance is design-specific. Poor coverage and high incorrect-admission risk in RRA-023 make current trusted autonomous revision unsafe.
6. The DC generator recording is not multiple independent physical recordings; repeated acquisition seeds share tests. RRA-014 historical forecast series likewise reuse final years across acquisition seeds and did not pass. No human subjects were studied.
7. Deterministic same-environment replay checks reproducibility, not independent replication. External comparators do not establish state of the art from a small pilot.
8. The related-work scan was targeted, not exhaustive. Novelty and scientific priority are not established.

## 7. Future research and falsification

The [prospective confirmation plan](CONFIRMATORY_STUDY_PLAN.md) identifies explicit cost-matched archive and acquisition ablations, calibration assumptions, unsupported-family abstention, adversarial contamination, and chronological memory revision. The strongest planned test is a hidden task-family sequence using identical total budgets and independent evaluation of a frozen baseline, frozen archive and revisable archive. No final tasks may be examined before locking procedures, code, comparator and hypotheses. If risk cannot be reduced at worthwhile coverage or memory cannot beat resource-matched controls, reject or narrow the proposed hypothesis.

## 8. Data, code, and declarations

Repository: https://github.com/JonnyFaeth/CEREBR8. Original experiments are in `experiments/rra/`; protocols and version reports in `docs/rra/`; all consolidation files, negative findings, public benchmark provenance and analysis scripts are tracked in Git. See [consolidation index](README.md) and [reproduction instructions](REPRODUCIBILITY.md). Original results snapshot tree: `63c7d4c37c870f79e5d8fb823958061127a220b1`. No claim of external independent replication. Public source-data terms are retained with the benchmark data. No human participation or private experimental data are involved in the described computational study. Funding, conflicts, human authorship and affiliations are pending project-lead verification. AI systems assisted with literature review, implementation and analysis; no AI system is an accountable human author.

## References

Numbered citations [1–12] refer to the complete verified bibliographic list in [Related work](RELATED_WORK.md#references-and-primary-source-links). This split is intentional for the repository working draft; integrate the verified references directly in any submission format.
