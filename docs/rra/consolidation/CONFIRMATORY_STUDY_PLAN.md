# RRA-024 onward: prospective confirmation design (proposal; not registered or executed)

## Decision and hypothesis

Prior experiments motivate testing *evidence-linked memory revision under budget*, not a claim that a learner accesses hidden reality. The main hypothesis is that a controlled, revisable symbolic archive improves sequential prediction and correct structural recovery on held-out families compared with a frozen archive and the strongest development-selected resource-matched non-memory learner, while maintaining predeclared admission reliability and coverage. The experiment should be staged rather than combining several new mechanisms and interpreting any gain as confirmation.

1. **024 — fair external baseline:** run the separately frozen external pilot; expand to a pinned representative selection of public known-truth and ordinary regression problems. Establish full PySR or another maintained outward-facing baseline on common operators, data and resource limits. No claim based on comparison to published scores on different splits.
2. **025 — memory vs search cost:** 2×2 memory (frozen vs empty) × acquisition (random vs disagreement); add equal-sized sham and curated archives, independently generated unrelated families, and contamination controls. Match total labels, CPU time, cores, fit/search budget where applicable, and memory. Include offline source cost and predeclared amortization horizons, plus unamortized results. Measure archive retrieval logs rather than subtree presence alone.
3. **026 — revision and verifier:** compare frozen archive, score-only eviction, random eviction and evidence-linked reversible revision with identical capacity. On a chronological task stream, log candidate, source and version, signed supporting/contradictory evidence, calibration status, and rollback; update only after permitted observations arrive. Test shifted mechanisms, deliberately incorrect source admissions, recovery from contamination, and retention on recurring tasks. Keep held-out validation truth inaccessible to the learner.

## Registration before confirmatory execution

An independent human or independent evaluator should generate and hold back entire task families and seeds, release only development observations, and run final scoring from immutable code/environment commits. Freeze operators, search spaces, preprocessing, seeds, budgets and resource limits; document unsupported domains and failure policy. Full task family is the primary generalization unit, with seed as nested repeated unit. Power/sample size and bootstrap/multiplicity procedures will be chosen from independent development variance and a practically meaningful target, not optimized against final tasks. Public archival timestamp alone does not make the existing retrospective results preregistered.

Proposed co-primary criteria to ratify before any final-data access:
- At least 10% lower paired mean held-out normalized RMSE than the strongest matched comparator selected exclusively on development, with a pre-specified confidence procedure establishing improvement; report related and unrelated groups separately.
- Accepted-model risk <=5%, upper 95% agreed family-aware risk bound <=10%, in-library coverage >=70%, and stress rejection >=80%, with a predeclared minimum admitted count per supported group and no misleading zero-risk claim for zero admissions.
- Structural recovery/falsification, forgetting, and archive contamination are key secondary outcomes; define domain-aware symbolic equivalence including singularities, coefficient tolerances and unsupported cases. Numerical agreement is diagnostic, not proof.
- No unacceptable degradation on unrelated or shifted families; confirmatory margins and group-level multiplicity to be agreed and locked. Report failures, runtime, memory, labels and all fits, not just winning rows.

Risk calibration should use an untouched calibration partition and a statistically justified selective-risk method (e.g., Learn then Test if sampling assumptions hold), not a heuristic tuned on final truths. If the required assumptions fail, report descriptive risk only. Label cost cannot be equated with model search calls; measure end-to-end compute separately.

## Gates and exit criteria

- **Go:** enough independent families, frozen protocol and reproducible comparator implementations; favorable internal results plus fair external results warrant an independent replication request.
- **Narrow:** improvement at unequal resources or only designed related families supports bounded library reuse, not general adaptation.
- **Stop/rethink:** no advantage versus matched archive controls, unreliable acceptance at useful coverage, or contamination causes negative transfer without recovery. Retain failure in the paper and do not promote to CORE.
- No human-facing autonomous action, tool access escalation, or runtime/weight modification is needed to test these hypotheses.
