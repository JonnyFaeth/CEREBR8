# Recursive Epistemic Adapter (REA)

**Experimental branch, 2026-12-29.** CEREBR8 project lead Jonathan Faeth; AI-assisted internal work. The original Recursive Reality Adapter (RRA) series 001–029 stays intact on main (see [previous decision](../rra/RESEARCH_DECISION_027_029.md)). REA is a complementary, explicitly bounded investigation of discovering useful representations, testing competing hypotheses, recognizing unsupported predictions, and revising beliefs. It does not imply subjective consciousness, hidden information, P=NP, or neuroscience/clinical efficacy.

## Why change direction?

027's scout hard router lost to the strong always-memory control; 028 improved support geometry without a qualifying prediction gain and admitted a catastrophic error; 029's evidence-decay memory failed recurrence and contamination gates. We will test separate, inspectable mechanisms before connecting an autonomous loop. The long-term objective is verified artificial and eventually human cognitive extension, not a claim that better representation reveals information absent from observations.

| Stage | Question | Status at protocol freeze |
|---|---|---|
| 030 | Can a learned change of coordinates reduce counted work without losing predictive ability? | [Frozen protocol](PROTOCOL_030.md) |
| 031 | Does actively distinguishing hypotheses reduce label requirements, and does it know when to abstain? | [Frozen protocol](PROTOCOL_031.md) |
| 032 | Independent benchmark designs, hidden test seeds and external reproduction | Proposed, not run |
| 033 | Transfer across independently designed domains | Proposed, conditional on 032 |
| 034 | Human-assisted learning/problem-solving evaluation | Future, separate human research design |

The earlier suggestion to run graded resource allocation as 030 is deferred, not retrospectively relabeled a completed test. The REA pivot is documented here; previous RRA protocols and negative results remain unchanged.

## Existing research, boundaries and comparator choice

- Ellis et al., DreamCoder (PLDI 2021), https://doi.org/10.1145/3453483.3454080 — library acquisition for inductive program synthesis. REA-030 learns a much more constrained projection; no comparison to an implemented DreamCoder or novelty claim.
- Lieder & Griffiths, Resource-rational analysis, https://doi.org/10.1017/S0140525X1900061X — motivates resource-sensitive cognition; does not establish biological correspondence.
- Tong & Koller, Active Learning for Structure in Bayesian Networks (IJCAI 2001), https://ijcai.org/proceedings/2001/118 — motivates informative interventions. REA-031 is finite deterministic version-space learning, not their algorithm or a causal graph benchmark. For a uniform noiseless finite hypothesis set, balancing the two possible outcomes maximizes binary predictive entropy; it is classical active learning, not a new discovery.

Publication here means versioned GitHub research artifacts, not peer-reviewed scientific publication. No humans or personal data, external API keys, or lab intervention are involved. All synthetic generators, seeds, and test truth become public; separation is programmatic, not independently blinded. No test-run outcomes were inspected before this source/protocol checkpoint. Prospective internal exploration, not formal external preregistration.

## Results and reproducibility (post-evaluation)

- [REA-030 results](RESULTS_030.md): clean low-rank proxy savings with matched identifiable coverage; full-rank and noise gates failed.
- [REA-031 results](RESULTS_031.md): later clean secondary checkpoints improved, but primary and misspecification/noise gates failed.
- [Research decision and 032 independent confirmation / model-inadequacy plan](RESEARCH_DECISION_030_031.md).
- [Working manuscript extension](MANUSCRIPT_REA_030_031.md).
- [Archive audit](../../experiments/rea/audit.json) and [replay](../../experiments/rea/replay.json). Both protocols remain as frozen, along with all outcomes.

## 032 protocol checkpoint
- [032A external-data representation transfer](PROTOCOL_032A.md), with independently authored packaged datasets but internal selection/execution.
- [032B model inadequacy and bounded hypothesis expansion](PROTOCOL_032B.md), with separate reserved verification observations and strong static expanded grammar.
- 032A is an external-data transfer check, not 030 direct same-mechanism independent replication. Independent human evaluation and transfer across independent problem families remain outstanding.

## Results 032
[External-data results](RESULTS_032A.md) and [open-world results](RESULTS_032B.md): both joint gates failed. [Decision and revised next experiment](RESEARCH_DECISION_032.md), [manuscript extension](MANUSCRIPT_REA_032.md).

## 033 protocol checkpoint
[Cost-aware triage with repeated observations](PROTOCOL_033.md) tests whether observed disagreement is noise or framework inadequacy, developer-only threshold selection, and selection between base and broad libraries. It defers cross-domain reuse pending evidence and independent evaluation.

## Results 033
[Results](RESULTS_033.md), [research decision](RESEARCH_DECISION_033.md), [manuscript addendum](MANUSCRIPT_REA_033.md). Savings vs warmed broad static control passed; both familiar reliability gates passed; noisy expansion reduced, but structured novel error/coverage, routing and beyond-grammar rejection failed. Joint qualification failed. All original gates and raw ledgers retained; independent reproduction still outstanding.

## 033B protocol checkpoint
[Value of information](PROTOCOL_033B.md) compares repeat, novel, random mixed, predictive entropy, BALD-style, diagnostic group/rate information, predictive Brier value, and development-locked hybrid policies at equal label budgets. An explicit iid random-table alternative is a restricted model of unlearnability, not an exhaustive outside-grammar detector. Independent review is outstanding.

## Results 033B
[Value of information results](RESULTS_033B.md), [decision](RESEARCH_DECISION_033B.md), [manuscript extension](MANUSCRIPT_REA_033B.md). Diagnostic hybrid estimates homogeneous noise better but loses primary prediction and timing gates vs locked uncertainty baseline. Random and outside-grammar coverage gates passed; joint qualification failed. No independent evaluation yet.

## External discovery direction (proposed)
[Strategic review and external benchmark integration roadmap](RESEARCH_DIRECTION_034_EXTERNAL.md): pause internal iteration as the primary research direction; prioritize DiscoveryWorld, concept/library learning comparisons and eventual human augmentation, with independent verification and cost-aware metrics. No external benchmark was run in this review; 033C remains a proposed optional component test.
