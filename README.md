# CEREBR8 — Open Neuroscience Research Orchestrator (v0.1)

> **Working title / unincorporated project.** Name clearance needed: another UK nonprofit publicly uses CEREBR8 (https://www.cerebr8.com/). This repository is an independent proposed initiative, not that organization.

**Mission:** Unify verifiable neuroscience datasets, models, and reproducible computational benchmarks to accelerate research in brain mapping, neural modeling, and computational efficiency. Human enhancement and persistent cognitive augmentation are long-term research aspirations, **not demonstrated capabilities**.

## The three engines + CORE

1. **MAP** — a versioned source catalog, data/model/claim provenance, reusable mappings across NWB/BIDS/openMINDS, species and brain-region ontologies.
2. **MODEL** — reproducible simulations, hypotheses, benchmark data and model-to-observation comparisons; never imply a synthetic network is a biological brain.
3. **OPTIMIZE** — compare time, memory, verified accuracy, and (when meters are available) measured energy per equivalent task.
4. **CORE** — orchestrate evidence discovery, source validation, hypothesis proposal, reproduction, independent verification and human review.

## Try it with Python 3.10+ (no dependencies)

```sh
python -m cerebr8.cli sources
python -m cerebr8.cli model --neurons 64 --steps 200
python -m cerebr8.cli benchmark --neurons 100 --steps 350
python -m cerebr8.cli palace-demo
python -m unittest discover -s tests -v
```

**Optional network operation** (connects to DANDI's public API; no private records):

```sh
python -m cerebr8.cli dandi-sync --limit 10
```

Network operation stores *metadata only*, not datasets or personal neurodata. No automatic crawling, experiments on people, invasive applications, or clinical predictions are included.

## Why this first release matters

- A curated seed catalog of authoritative data standards, archives, simulation software and research indexes.
- A real (though deliberately elementary) deterministic leaky integrate-and-fire neural-network simulator.
- A dense vs. sparse simulation benchmark with **identical network and stimuli**, validating equivalent outputs. Elapsed time and process memory are measured; **power is NOT measured**, and speed does not prove energy savings.
- A toy software-only spatial memory palace illustrating retrievable external memory, **not a brain upload, implant, or memory engram**.
- Governance and evidence gates needed before multi-agent scientific discovery can be trustworthy.

## Source selection and license policy

All external references are linked, not copied. Every upstream code repository and dataset requires checking the **specific release's license, citation requirements, and human-data access terms** before import, redistribution or model training. 'Public' and 'free to view' are not automatically 'openly redistributable'. The seed catalog uses `license_status: review_required` intentionally.

## Suggested next milestone

Select one **small legally reusable published connectome edge list** (e.g., an excerpt of FlyWire). Record exact snapshot/version and citation. Compare a clearly stated graph statistic against a randomized null model. Use NEST or Brian2 for a separate, validated neural simulation. Keep morphology, synaptic graph, activity, and cognition claims distinct.

## Repository layout

- `cerebr8/registry.py` — source catalog and provenance
- `cerebr8/simulator.py` — deterministic reference neural simulator
- `cerebr8/benchmark.py` — equivalent-task correctness and performance
- `cerebr8/palace.py` — external spatial memory demo
- `cerebr8/dandi.py` — optional public DANDI metadata connector
- `data/sources.json` — reviewed starter source map
- `docs/` — design, roadmap, governance, and measurement rules
- `tests/` — reproducibility and correctness checks

## Development

Issues and pull requests welcome once published. The code is MIT-licensed (see LICENSE). External resources retain their own licenses. Any human research requires independent ethics review and proper consent; do not upload patient data or identifiable brain measurements into public issues or this repo.

## Recursive Reality Adapter (RRA) — experimental module v0.1

A bounded, evidence-gated computational experiment in representation adaptation,
not a claim of altered consciousness. RRA-001 searches a fixed grammar of
composable representations, verifies on separate validation observations, and
reprioritizes successful representations across worlds without test feedback.

```sh
python -m cerebr8.cli rra --output experiments/rra/my_run
python -m unittest discover -s tests -v
```

See [the protocol](docs/rra/PROTOCOL.md), [experiment results](docs/rra/RESULTS.md)
and [RRA roadmap](docs/rra/ROADMAP.md). No API keys, network access, GPU or
third-party Python dependencies required.

### RRA v0.2 — symbolic representation synthesis

```sh
python -m cerebr8.cli rra2 --output experiments/rra/my_rra002_run
```

RRA-002 constructs expression trees using a bounded mathematical DSL, reuses
verified subprograms, and compares against both the old fixed menu and a
from-scratch synthesizer. See [protocol](docs/rra/PROTOCOL_002.md) and
[results](docs/rra/RESULTS_002.md). Synthesis is constrained and evidence-gated;
no claim of unbounded invention, conscious experience or general self-modification.

### RRA v0.3–v0.5 — representation transfer, interventions, metareasoning

The [cumulative research program](docs/rra/RESEARCH_PROGRAM_003_005.md) defines
why each test follows the previous one, with prespecified hypotheses and
acceptance gates. All three primary gates were missed; partial improvements,
negative results, baselines and raw records are retained.

| Version | Experiment | Primary result |
|---|---|---|
| v0.3 | [Learn parameterized macros and transfer](docs/rra/RESULTS_003.md) | 36/48 novel laws vs archive 0/48; missed 80% gate |
| v0.4 | [Choose informative interventions](docs/rra/RESULTS_004.md) | 100% verified accuracy; 10.59% fewer observations vs random, missed gate |
| v0.5 | [Select strategy under resource costs](docs/rra/RESULTS_005.md) | Adaptive costs 7.60% more than fixed random; sampled is stronger overall |

```sh
python -m cerebr8.cli rra3 --output experiments/rra/my_rra003_run
python -m cerebr8.cli rra4 --output experiments/rra/my_rra004_run
python -m cerebr8.cli rra5 --output experiments/rra/my_rra005_run
python -m unittest discover -s tests -v
```

See [research decision record](docs/rra/RESEARCH_DECISION_003_005.md) for the
end-goal alignment, deterministic repeatability checks, limitations and
proposed next hypotheses. The 4,080 policy-world records are synthetic and
not independent validation. The project does not claim access to hidden
reality, altered consciousness, solved complexity classes or clinical benefit.

### RRA v0.6–v0.8 — stronger transfer and continuous noisy discovery

Frozen [research program](docs/rra/RESEARCH_PROGRAM_006_008.md), code,
all results and [research decisions](docs/rra/RESEARCH_DECISION_006_008.md)
are public. All three primary gates were missed; sampled active acquisition
substantially improved verified success under the common gate, but
recursion was not superior to the benchmarks.

- [v0.6](docs/rra/RESULTS_006.md): scratch beam 55.56% vs recursive 38.89%
  on novel tasks at the high budget.
- [v0.7](docs/rra/RESULTS_007.md): sampled active 73.15% vs random 20.37%
  on simulated continuous in-library systems, with a stress rejection shortfall.
- [v0.8](docs/rra/RESULTS_008.md): fixed sampled outperformed adaptive on
  heldout verified accuracy and penalized cost.
- 7,056 new records, deterministic second local run; no independent replication.

```sh
python -m cerebr8.cli rra6 --output experiments/rra/my_rra006_run
python -m cerebr8.cli rra7 --output experiments/rra/my_rra007_run
python -m cerebr8.cli rra8 --output experiments/rra/my_rra008_run
python scripts/reproduce_rra678.py
python -m unittest discover -s tests -v
```

All use Python standard library only. RRA-008 reference CSV is stored
losslessly as gzip; replication creates ordinary CSV.

### RRA v0.9–v0.11 — representation reset, independent verification, audit

[Research specification](docs/rra/RESEARCH_PROGRAM_009_011.md) and
[research decisions](docs/rra/RESEARCH_DECISION_009_011.md).
All three primary gates missed. 12,288 new records, 42 unit tests.
- [v0.9](docs/rra/RESULTS_009.md): gated reset 29.17% vs frozen 12.50%,
  tied scratch at higher total work.
- [v0.10](docs/rra/RESULTS_010.md): ungated success sampled active
  97.22% vs random 90.97%, but missed stress rejection and gain targets.
- [v0.11](docs/rra/RESULTS_011.md): independent audit penalizes incorrect
  admission and unjustified rejection; adaptive still misses cost gate.
  Pilot only because H10 missed.

```sh
python -m pip install -r requirements-rra-010.txt  # external ridge baseline
python -m cerebr8.cli rra9 --output experiments/rra/my_rra009_run
python -m cerebr8.cli rra10 --output experiments/rra/my_rra010_run
python -m cerebr8.cli rra11 --output experiments/rra/my_rra011_run
python scripts/reproduce_rra91011.py
python -m unittest discover -s tests -v
```

010 requires the external scikit-learn baseline; otherwise standard-library
implementation. 011 raw CSV stored losslessly as gzip. Deterministic
replay excludes wall time and traced allocation fields. See the decision
record for prospective 012–014 and why no adaptive policy is promoted.

### RRA v0.12–v0.14 — challenge verification, stopping and real measurements

[Prospective protocol](docs/rra/RESEARCH_PROGRAM_012_014.md) and
[decision record](docs/rra/RESEARCH_DECISION_012_014.md).
012 passes the predeclared three-split risk/coverage criterion on
synthetic data. 013 and 014 miss joint gates. 10,632 new deterministic
records reproduced, 48 tests.
- [012](docs/rra/RESULTS_012.md): challenge verifier 0.80% accepted-case
  risk, 97.66% in-library coverage, 100% stress rejection, evaluation.
- [013](docs/rra/RESULTS_013.md): variable budget 0% observed evaluation
  accepted-case risk but misses resource and development thresholds.
- [014](docs/rra/RESULTS_014.md): public-domain sunspot and Nile observations;
  active sampled beats random but not best fixed comparator on both;
  012/013 replay exact in CPython 3.13.5 on the primary host.

```sh
python -m pip install -r requirements-rra-010.txt  # external ridge/Lasso
python -m cerebr8.cli rra12 --output experiments/rra/my_rra012_run
python -m cerebr8.cli rra13 --prior-summary experiments/rra/my_rra012_run/summary.json --output experiments/rra/my_rra013_run
python -m cerebr8.cli rra14 --output experiments/rra/my_rra014_run
python scripts/reproduce_rra1214.py --alternate-python /usr/bin/python3.13
python -m unittest discover -s tests -v
```
Alternate runtime argument optional; reference CSVs losslessly gzip-compressed.
No evidence of consciousness or clinical/cognitive benefit. No automatic
promotion of unconstrained adaptive policy.

### RRA v0.15–v0.17 — novel classes, prequential uncertainty and external dynamics

[Prospective protocol](docs/rra/RESEARCH_PROGRAM_015_017.md) and
[decision record](docs/rra/RESEARCH_DECISION_015_017.md).
All three joint hypotheses missed. See [015](docs/rra/RESULTS_015.md),
[016](docs/rra/RESULTS_016.md) and [017](docs/rra/RESULTS_017.md).
Frozen 012 gate did not transfer; rolling intervals increased coverage
but missed width bound on CO2; external system identification shows
active sparse methods promising but unstable recursive prediction.

```sh
python -m pip install -r requirements-rra-015.txt
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/run_rra_015_017.py --output /tmp/rra1517
python scripts/reproduce_rra1517.py --output /tmp/rra1517
python -m unittest discover -s tests -v
```

Source data, raw lossless gzip records, summaries and unsuccessful
hypotheses retained. Independent external replication remains open.

### RRA v0.18–v0.20 — representation-aware verification, stability and grammar search

[Prospective protocol](docs/rra/RESEARCH_PROGRAM_018_020.md),
[decision record](docs/rra/RESEARCH_DECISION_018_020.md) and
[replay](docs/rra/REPLAY_018_020.md). All three joint gates failed.
[018](docs/rra/RESULTS_018.md): combined noise/support shift breaks the
new verifier. [019](docs/rra/RESULTS_019.md): active Lasso passes two
of five conditions, including measured vibration. [020](docs/rra/RESULTS_020.md):
feedback grammar recovers exact hidden nonlinear term structure in
3/64 evaluation worlds of one family, but loses to random grammar
overall and verifier accepts too few. All failures and expression
histories preserved; no promotion. Reproduced exactly 24,992 records,
59 tests, same host only.

```sh
python -m pip install -r requirements-rra-015.txt
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/run_rra_018_020.py --output /tmp/rra1820
python scripts/reproduce_rra1820.py --output /tmp/rra1820
python -m unittest discover -s tests -v
```

### RRA v0.21–v0.23 — adaptive disconfirmation, solver choice and compositional memory

[Prospective protocol](docs/rra/RESEARCH_PROGRAM_021_023.md),
[decision](docs/rra/RESEARCH_DECISION_021_023.md),
[replay](docs/rra/REPLAY_021_023.md). All joint gates fail.
[021](docs/rra/RESULTS_021.md) disconfirming queries reduce erroneous
acceptance but lose coverage. [022](docs/rra/RESULTS_022.md) adaptive
solver choice improves worst-group error 38.7% with four fits; one
condition fails. [023](docs/rra/RESULTS_023.md) frozen source-only memory
archive + disagreement reduces related evaluation error 45.8% vs random
grammar, 20 exact structural recoveries vs zero; 10/49 accepted models
incorrect. No promotion. 21,392 records and archive exact replay;
67 tests passed same host; independent review remains open.

```sh
python -m pip install -r requirements-rra-015.txt
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/run_rra_021_023.py --output /tmp/rra2123
python scripts/reproduce_rra2123.py --output /tmp/rra2123
python -m unittest discover -s tests -v
```

### RRA research consolidation — manuscript and external pilot

[Research consolidation index](docs/rra/consolidation/README.md) brings together
all 23 versions, the evidence audit, working manuscript, prior-art review,
retrospective intervals, frozen external-data pilot, and proposed confirmation
plan. Three full version-level gates passed; recent memory and solver gains
passed subgates but not the joint verification requirements. Manuscript is
a draft, not peer-reviewed or independently replicated.

### RRA 0.24–0.26 — external generalization, total-budget transfer, revision

[Research program](docs/rra/RESEARCH_PROGRAM_024_026.md),
[024 external results](docs/rra/RESULTS_024.md),
[025 source-inclusive transfer](docs/rra/RESULTS_025.md),
[026 evidence-linked revision](docs/rra/RESULTS_026.md),
[decision and proposed next tests](docs/rra/RESEARCH_DECISION_024_026.md),
[manuscript v0.2 addendum](docs/rra/consolidation/MANUSCRIPT_ADDENDUM_024_026.md).
All three integrated gates failed. Related transfer improved 27.38% at a fixed
32-target horizon with source-inclusive label/fit equality; unrelated-task
regression and verification failed. Reversible memory did not beat simpler
random eviction. This is exploratory bounded symbolic learning, not a trusted
CORE update or independently replicated claim.

### RRA 0.27–0.29 — applicability, coverage-seeking acquisition, decay

[Program](docs/rra/RESEARCH_PROGRAM_027_029.md),
[027 routing](docs/rra/RESULTS_027.md),
[028 acquisition](docs/rra/RESULTS_028.md),
[029 revision ablation](docs/rra/RESULTS_029.md),
[decision](docs/rra/RESEARCH_DECISION_027_029.md),
[manuscript v0.3 addendum](docs/rra/consolidation/MANUSCRIPT_ADDENDUM_027_029.md).
All joint gates failed. Routing discriminated related vs unrelated tasks but
lost to fixed memory after charged scouts; better covariate coverage did not
qualify prediction or verification; global decay improved recurrence only
modestly and retained tainted priors. No trusted CORE promotion.

## Recursive Epistemic Adapter (REA) — experimental research branch

[Design, frozen protocols, and boundaries](docs/rea/README.md): an exploratory complement to the Recursive Reality Adapter. REA starts with separately measured representation discovery and observable hypothesis-discriminating experiments. Historical RRA findings, including negative outcomes, are retained. REA does not establish consciousness, access to hidden reality, P=NP, or human/clinical efficacy.

REA first-cycle outcomes: [030 representation lab](docs/rea/RESULTS_030.md), [031 evidence seeking](docs/rea/RESULTS_031.md), [next research decision](docs/rea/RESEARCH_DECISION_030_031.md), [working manuscript extension](docs/rea/MANUSCRIPT_REA_030_031.md). Neither full gate passed. 91 unit tests pass; same-host replays and archive checks do not replace independent confirmation.
