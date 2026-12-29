# REA-030 — Representation laboratory

**Frozen design, before evaluation.** Hypothesis: for exact low-rank Boolean observations with a degree-2 law, automatically discovering injective coordinates for their empirical linear span can reduce proxy work of solving/predicting without degrading accuracy or selective coverage relative to direct degree-2 GF(2) elimination. H0: no meaningful savings or accuracy/coverage tradeoff. No assumption that arbitrary representation change solves hard problems. This tests a learned projection within a specified algebra, not autonomous invention of the algebra.

## World and information boundary

32 independent seeded worlds per stratum (`300000 + 1000*family_index + i`, i=0..31). Family order rank6, rank8, full, hash, noisy. Ambient 16 binary coordinates; random independent columns embed latent binary rank 6/8/16/6/6. Uniform random degree-2 polynomial on latent coordinates (including constants and linear terms). Hash control instead independently samples fair labels, noisy control flips five randomly selected observed labels among the 48 available. No clean-label leakage. Sample 64 unique latent points without replacement; first 48 public unlabeled fitting pool, last 16 held-out evaluation (not provided to fit). Nested observed budgets 24,48 identical for all arms; no label purchasing on stress. For each non-full world, sample 16 points outside the actual latent span; no defined target truth there, measure only admission (not wrong prediction). Truth, rank, embeddings and splits in manifest are evaluator-only; seed for random baselines is independent of truth-access interface. World's law/labels generated before policy evaluation. Public code/seeds, not independent blind evaluation.

## Four policies

1. `raw`: full ambient degree-2 feature map (137 features), incremental exact GF(2) elimination, particular solution with free variables zero; no separate support check. Competent direct solver, not naive exhaustive search.
2. `raw_support`: same solver plus empirical support fitting/check, using public covariates. Primary comparator isolates extra representation change at common support-check cost.
3. `random_coords`: same support fitter, random dimension-matched coordinate subset, then same solver. Rank estimate is charged; subset may be noninjective. Diagnostic not a leading external method.
4. `adaptive`: discover GF(2) pivot coordinates from public covariates, use measured rank and selected coordinates to build linear/quadratic features. On the fitted span projection is injective, so degree <=2 laws remain representable. No hidden generator rank/columns are input. Dependence on low-rank structure is intentional; test full-rank and misspecified controls too.

Predict forced binary label using a particular solution. Admit only if training equations consistent, feature row lies in fitted equation row span and (where applicable) query belongs to fitted empirical input support. A rejected prediction still counts in forced error. A contradictory training set rejects all predictions; zero admissions has undefined risk, never zero risk. Inconsistent solver's particular label is arbitrary diagnostic. For hash/noisy, identifiability conditional on wrong model/observations can be misleading.

## Cost and metrics

Record all 1,280 world/policy/budget rows, full manifest, predictions/admission masks (LSB is first heldout item), estimated rank and chosen coordinate indices, consistency, 16 test outcomes, optional 16 stress queries. `work` = fitting support + feature construction + linear solve + predicting all 16 in-domain held-out items. Counts: extracting each coordinate and pivot/RHS lookup/operation (coord), each quadratic pair AND (conjunction), word-sized chunks of fixed-width packed mask operations (64-bit equivalent chunks, highest pivot search, XOR, solution/eval AND/parity), separate distance counter unused here. This is a transparent selected-work proxy, not all language operations: loop/packing/scalar overhead, memory allocation, RNG, sorting, actual timing, energy not measured. Support fitting charged per task, no free reuse. Stress cost recorded separately. Counter components include stress; `train_work`, `work`, `stress_work` disambiguate.

Predeclared pool: clean compressed strata rank6+rank8, both budgets. Risk=wrong/accepted; coverage=accepted/n, forced error=errors/n. Relative proxy savings = 1 - total adaptive work/total raw_support work. Paired descriptive 95% percentile bootstrap (4,000 draws within strata, cluster world including both budgets, fixed seed 84017); no multiplicity adjustment, designed synthetic sample not population claim. Report contrasts to all policies, not only weakest. Compare full-rank overhead against *raw* (no unnecessary support fitter).

## Gates (all required for joint qualification; subgates separately recorded)

- Clean compressed cost reduction >=20% vs raw_support and lower paired bound >0.
- Clean compressed forced error no worse than raw_support +1 percentage point (descriptive point threshold).
- Clean compressed coverage no worse than raw_support -1 percentage point.
- Clean compressed accepted risk <=5%, coverage >=50%.
- Full-rank adaptive overhead at each budget <=10% vs raw.
- No admitted off-support clean compressed stress checks.
- Hash control coverage <=10% at both budgets.
- Noisy control coverage >=50% and non-null risk <=10% at both budgets.

These operational thresholds are investigator choices, not validated standards. Failing a robustness/overhead gate does not erase a narrower positive clean result; passing all gates still would not demonstrate general intelligence. Negative controls test whether an internally certified claim can be invalid under model misspecification. No outcome-driven tuning or changing gates.

## Reproduction

Python 3.11+ standard library only. Repository root: `python scripts/run_rea.py --experiment 030 --output /tmp/rea030` (destination must not exist). Archive manifest and row data; same-host deterministic replay and separate accounting checks. No 032 independent reviewer yet. Do not pool these synthetic rows with earlier RRA continuous-task evidence.
