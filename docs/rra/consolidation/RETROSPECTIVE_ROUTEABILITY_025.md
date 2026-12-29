# Retrospective RRA-025 routeability diagnostic

**2026-12-29. Not a new fitted experiment, not an equal-budget router.** Data cutoff already published for 025. This post hoc exercise checks whether paired predictions had differing utility and whether observed scores contained plausible information about which to choose. It does not tune or amend prospective RRA-027. No new model fitting. Run `python scripts/audit_rra025_routeability.py`. [Full paired aggregate](../../../experiments/rra_consolidation/retrospective_routeability_025.json).

On 256 evaluation target worlds, pair previously fitted memory_disagreement and empty_disagreement predictions. Compare each fixed choice against hypothetical selection-MSE, challenge-RMSE, and composite gate-score choices (lowest, empty on tie), and an oracle choosing lowest latent evaluation NRMSE (hidden truth; **not attainable**). Each policy model saw different allowed label counts/selection acquisition; both were already paid for separately, nominally 252 labels/128 fitted candidates including source amortization if summed. Shared observations not reconciled. This diagnostic does not establish that scouting/routing can be accomplished at a matched resource budget.

| Group | N | Memory strictly better than empty | Always empty | Always memory | Gate score chooses | Oracle |
|---|---:|---:|---:|---:|---:|---:|
| All | 256 | 116 | .9374 | .8847 | .7771 | .7590 |
| Related | 128 | 76 | .7904 | .5740 | .5016 | .4893 |
| Related sin | 64 | 26 | .5800 | .5698 | .4453 | .4333 |
| Related tanh | 64 | 50 | 1.0008 | .5782 | .5579 | .5453 |
| Unrelated | 64 | 12 | 1.0613 | 1.2982 | 1.0609 | 1.0372 |
| Rational stress | 64 | 28 | 1.1074 | 1.0927 | 1.0441 | 1.0201 |

Composite observed gate-score choice among two fully fitted alternatives reduces pooled NRMSE about 12.2% vs memory-only and is close to the unachievable hindsight oracle. No statistical significance or generalization claim: four designed families, eight paired seed blocks, post hoc scoring, no control for extra cost. In particular, choosing the model with better observed score does not establish that selected prediction is trustworthy or structurally true. The new prospective 027 must charge scouting and archive construction and fit within a fixed total budget. Preserve all negative transfer and risk results.
