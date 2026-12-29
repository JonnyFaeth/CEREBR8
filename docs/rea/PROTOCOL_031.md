# REA-031 — Evidence-seeking within competing explanations

**Frozen design, before evaluation.** Hypothesis: balanced disagreement queries will reduce hidden-test forced error at 8 observed intervention labels by at least 10% relative to *each* comparator, under equal label budget; they must also sustain useful calibrated abstention and reject unsupported worlds. H0: no gain over strong disagreement/random or space-filling controls, or unacceptable false admission. This is a finite deterministic version space, not new hypothesis invention or causal graph discovery. It models controlled interventions by choosing input states of a simulated rule, not external scientific experiments.

## Domain and information boundary

Binary inputs 7 bits (128 states). Candidate grammar supplied in advance: constants, signed literals, signed pairs/triples AND/OR/parity, signed triples majority and multiplexer. Deduplicate exact truth tables on entire generic input domain; retain name and table for audit. Truth table column bitsets precomputed once equally for each arm (not counted in incremental proxy; common construction cost and library size disclosed). No candidate generated using evaluator test labels. 32 worlds per stratum with seeds `310000+1000*family_index+i`: in_library uniform draw, skewed draw from literals/AND/OR, out_of_library random table conditioned not in library, noisy uniform in-library truth with eight flips among 64 eligible states. Independent random world and policy streams. Every world uses shuffled disjoint 64 candidate query states and 64 test states. First 4 common observed labels (same order); then 12 queries, nested checkpoints 4,8,12,16. Policy sees pool, history and returned labels only, never hidden truth or test state list. Generic grammar is known over all possible input states; held-out states never selectable. Evaluation predictions at checkpoints do not update model, votes, policy state or counted later acquisitions.

## Four policies (same learner, same initial observations)

All exactly eliminate hypotheses inconsistent with acquired labels. Empty version space => forced training majority with ties 0, abstain; otherwise forced majority of remaining candidates with ties 0; admit only unanimous nonempty version space. This is a logical guarantee conditional on truth being in the supplied library and noise-free, not a calibrated probabilistic guarantee in general. Do not count abstentions as correct; aggregate risk only on admissions.

- random: uniform unused state.
- spacefill: maximize minimum Hamming distance to prior observed states; RNG-shuffled tie-break. Strong simple geometry control.
- random_disagree: uniformly sample from unused states with nonunanimous surviving hypotheses, random fallback. Isolates selecting disagreement at all vs optimizing split.
- balance: maximize smaller side of candidate vote partition (uniform-weight binary entropy/minimax split); random tie-break. Classical active learning, not a new algorithm. If version space empty select unused state at random; all see same count of labels even if already unanimous or empty. Ties determined by seed plus policy index.

## Metrics, cost and gates

All 2,048 checkpoint rows, 8,192 interrogation trace rows (same observations across checkpoints), 128 manifests and grammar. Record exact selected state, label, number of surviving models, chosen score (for relevant policy), query work, forced predictions and admissions, empty sets, whether known truth survives (evaluator-only). Incremental work proxy counts fixed-width 64-bit-equivalent mask AND/XOR/popcount operations and Hamming distance checks. Prior common table construction, sorting, shuffling, Python CPU/memory, and other overhead excluded. Label budgets exact; computation *not* matched. `work` is cumulative query/observation work plus one checkpoint prediction cost; earlier evaluations not counted as acquisitions. Report error, risk, coverage and cost trade-offs. Predeclare paired world-cluster (stratified by family) bootstrap for primary contrast (4,000 percentile draws at seed 84017). Conservative requirement to beat each comparator by point threshold and positive lower bound; intervals descriptive (no multiplicity adjustment). Pool in_library/skewed equally. Primary checkpoint 8 labels, final 16. All labels charged, no free extra verification labels.

Joint qualification (all required):
- At 8 labels, relative forced error reduction >=10% versus each of random, spacefill, random_disagree and each paired lower bound >0.
- Primary 8-label coverage >=70% and non-null selective risk <=5%.
- Final 16-label coverage >=85% and non-null selective risk <=5%.
- Out-of-library control balance coverage <=10% at each of 8,12,16 labels (no truth-in-library guarantee).
- Noisy control at 16 labels coverage >=50% and non-null risk <=10%.

Thresholds are internal investigator choices. Report exact and incremental costs: extra compute to select evidence is a potential tradeoff, not general speedup. A clean gain with stress failure is an informative mechanism result, not a reliable general epistemic adapter. No tuning thresholds or seeds after inspecting outcomes.

Reproduce: `python scripts/run_rea.py --experiment 031 --output /tmp/rea031` (output absent). Python 3.11+ standard library. Independent human-authored domain and held-out evaluator still missing, planned 032; same-host replay is not independent validation. Human and physics claims outside scope.
