# REA-033 — Cost-aware epistemic triage with repeated observations

**Prospective internal protocol (2026-12-29).** Follow-up to failed joint gates 032A/B. Hypothesis: simple observable evidence about observation noise versus systematic model misfit can route between cheap and broad hypothesis spaces, preserving accuracy/coverage while reducing charged search and measured warm time. This is a test of resource-aware model selection, not unbounded invention, physical or biological perception, P=NP or consciousness. REA-032C independent review remains uncompleted; data and evaluator authored internally. Original cross-domain 033 was contingent on 032 qualification and is deferred. No human/real-life study. Related work: [Russell & Wefald, Principles of metareasoning (1991)](https://doi.org/10.1016/0004-3702(91)90015-C), [Geifman & El-Yaniv, Selective Classification (2017)](https://arxiv.org/abs/1705.08500). These prior areas motivate computation-selection and risk/coverage tradeoffs; no implementation of their algorithms or novelty claim.

## Data and information boundary
Seven families, 16 development and 40 evaluation worlds each (112 development, 280 eval), independent seed namespaces `330000+1000*family_index+i` and `340000+1000*family_index+i`. Order: base_clean, base_noisy, broad_clean, broad_noisy, beyond_broad, random, heterogeneous. All inputs seven-bit states. Known base 1,416 rules; broad space 29,750 additional distinct two-primitive compositions from 032B. Base worlds draw uniformly from base; broad worlds draw uniformly from broad-only; thus designed positive control. Beyond broad samples a three-primitive nested AND/OR/XOR composition conditioned outside both sets. Random samples uniformly from 128-bit truth tables conditioned outside both libraries. Heterogeneous uses base truth and a hidden randomly chosen bit, label flips with p=.03 or .35 depending on bit. Base_noisy/broad_noisy use independently sampled constant p from .10,.20,.30; other families clean. Repeated labels are independent Bernoulli corruptions conditional on input, not structural contradiction. Test labels are clean truth; estimating observation noise is not claiming real uncertainty in true law.

Shuffled disjoint states: first 16 each queried twice (32 observations); next 8 each once (triage, then available to final fitting); next 8 each once (reserved verification, never fit or route); last 64 test, unobserved. 32 additional unused. 48 equal observation labels charged per arm including validation even when ignored; 40 fit labels, 24 distinct fit states. Every method sees identical observations, noise estimate and final labels. Test state membership passed only for final prediction; truth used only after learner returns. Family, noise parameter, and hidden truth evaluator-only; duplicate conflict observed. No label-selection advantage and no alternative acquisition control with 40 distinct points: cannot conclude repeats beat additional unique observations. Synthetic seeds public at freeze; no independently blind evaluation.

## Noise and model
Estimate pair conflict d=(conflicts+.5)/(16+2), cap .455, solve low-noise branch p=(1-sqrt(1-2d))/2, clip [.02,.35]. Assumes independent homogeneous noise below .5; heterogeneous tests violation. Count duplicate mismatch via two separate masks. Rank finite candidates by training mismatch then integer mask, keep 256 per group. Discrete scoring weights proportional to (p/(1-p))^(mismatch-min), uniform nominal mass within each retained group, equal group nominal mass. Data-selected truncation, not calibrated Bayesian posterior. Estimate latent prediction p via weighted vote, round 12 decimals, forced class >=.5. Final admission confidence >=.90 and not unknown. Unknown when guard enabled and either min training mismatch fraction>p+.15 or mean reserved observed-label log loss > ln2 using p+(1-2p)*latent vote; no fitting to verification observations or threshold calibration on them. Unknown rejects all test predictions, does not change forced predictions. Fixed score threshold .9, not formally calibrated.

Staged diagnostic (charge extra base scoring/votes): fit on first 32 labels. Compute conflict-corrected agreement misfit=(best mismatch-conflicts)/max(1,2*(16-conflicts)); expected agreeing-wrong p²/((1-p)²+p²). Predict eight triage observations; compute forced triage error minus expected error (p+(1-2p)*min(vote,1-vote)). Score sum of positive excess agreement misfit and positive excess triage error, rounded 12 decimals. Route broad if score>=t; refit final model on 40 with the routed grammar. Do not infer inadequacy merely from noisy observed disagreement.

Six policies:
1. base_no_guard: fixed base with soft confidence, no unknown guard.
2. base_guard: same with reserved/training unknown guard.
3. broad_guard: always base plus prebuilt broad candidates, same guard, strong warmed comparator.
4. naive_stage: route broad when initial best base mismatch>=2; same guard.
5. decision_engine: score threshold learned on development only; same guard.
6. decision_no_guard: same routing but no guard (ablation).

Compare against broad cold versus warm costs; because libraries shared and warmed for all episode-policy timing, report cold common library construction time separately, no measured cost of building only base/no-library independent. No generative candidate expansion here: dynamic *selection of representation library*, not discovering new operators. Training fit/triage/validation/evaluation functions use finite candidate tables.

## Development lock / qualification rules
Run dev mode only. Grid t=0,.025,.05,.1,.15,.2,.3,.5,1; use paired cached final fits on dev worlds, calculate loss = (wrong admitted + .15*abstained + .25*forced errors)/64 + .02*(initial+final candidate evals)/(base+broad library size), average across all dev worlds. These are investigator-defined utility costs, not user preferences or measured monetary costs. This tune uses clean dev truth only. Pick min loss, tie higher threshold; commit dev records and threshold lock before evaluation. Evaluation takes locked threshold and verifies runner SHA. No tuning to test. Utility tuning itself is offline, not included in per-episode warm time, report dev record count and amortization limitation.

Primary predeclared evaluation joint gates (all needed):
- >=30% mean candidate-evaluation savings pooled vs warmed broad_guard (includes initial computation).
- >=20% median paired warm elapsed-time savings vs broad_guard across eval worlds.
- pooled broad_clean + broad_noisy forced error no more than +2 percentage points vs broad_guard.
- pooled broad_clean + broad_noisy coverage>=50%, non-null admitted risk<=10%.
- base_clean coverage>=70% and non-null risk<=5%.
- base_noisy coverage>=50%, risk<=10%.
- base_noisy routing broad <=20%.
- pooled broad_clean/broad_noisy routing broad >=70%.
- random coverage<=10%.
- beyond_broad coverage<=10%.
Last two are rejection tests, not guarantee of reliability; report actual wrong/admitted even if low coverage. Heterogeneous stress diagnostic reported (not gate), no post-hoc exclusion.

All evaluator rows, distribution by family, forced error, Brier, risk/coverage, unknown, route, true-rule retention, mean candidate/vote evaluations, elapsed median paired ratio, retrospective matched 50/70% coverage risks (unknown ranked last, count forced unknown), paired world-cluster 4,000 bootstrap intervals stratified by family for candidate savings & structured forced-error contrast vs broad/naive. Non-significance not equivalence, point noninferiority thresholds not powered equivalence tests. Repeated labels/test points within a world dependent. Work counts= candidate scoring evaluations (one per candidate, internal two mask checks, top-k overhead excluded) and weighted vote entries; actual elapsed from after shared library construction through noise estimate, route, fit, verification, and test predictions (excludes truth scoring, generation, I/O). Same single-process environment with random execution ordering per world to mitigate time bias; wall time host-dependent, one timing per policy/world, no RAM/energy claims. Dev selection time not included; common library cold time separately recorded. All arms equal label budget, not compute budget. No claim of speedup based only on proxy counts.

Run from repository root:
```
python scripts/run_rea033.py --mode dev --output experiments/rea/rea033_dev
# Commit frozen threshold lock (no eval seed data generated yet).
python scripts/run_rea033.py --mode eval --lock experiments/rea/rea033_dev/threshold_lock.json --output experiments/rea/rea033
```
Destinations must be absent. Standard Python library + prior REA modules. Replay non-timing fields exactly; separate archive accounting checks. Intended to qualify a bounded resource-aware router or falsify it; if joint gate fails, no automatic escalation, report subgates and strong comparator results.
