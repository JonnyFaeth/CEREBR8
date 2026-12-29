# Architecture proposal: source → evidence → experiment → review

```mermaid
flowchart TD
  D[DANDI / OpenNeuro / Allen / FlyWire] --> M[MAP: metadata ingestion + access registry]
  P[PubMed / OpenAlex] --> M
  M --> K[Knowledge graph: papers, datasets, models, regions, species, claims]
  K --> O[CORE: research question + evidence retrieval]
  O --> H[Hypothesis & protocol with explicit falsification criteria]
  H --> E[MODEL: reproducible computational experiment]
  E --> B[OPTIMIZE: equivalence / runtime / memory / energy benchmarks]
  B --> R{Independent reproducibility and reviewer gate}
  R -->|Pass| PUB[Publish code, results, limitations, provenance]
  R -->|Fail| X[Record negative result & limitations]
  PUB --> K
  X --> K
```

## Claim provenance contract

Every derived research claim must link to a source ID, source version/snapshot, DOI or URL, species, brain region, measurement modality, analysis code version, data license, statistical uncertainty, and a reproducibility status. Do not treat a computational hypothesis as an empirical discovery.

## AI agent roles

- **Scout:** suggests relevant papers, datasets, and software. Never downloads restricted data.
- **Verifier:** checks original sources, licenses, version lineage, and whether claims actually appear in cited work.
- **Mapper:** harmonizes species/region/measurement metadata; never silently conflates homologous structures.
- **Modeler:** produces a proposed model and test protocol, then runs sandboxed code.
- **Optimizer:** benchmarks only against accuracy-equivalent implementations; records machine and power-meter metadata.
- **Skeptic:** seeks counterevidence, negative results and failure modes.
- **Human reviewer:** approves publication, ethical decisions, and high-impact claims.

Agents should operate in separate least-privilege sandboxes. Tool output is untrusted. No autonomous implant experimentation, research participant recruitment, or clinical advice. No ingestion of identifiable neural or medical data without an approved protocol and access controls.

## First data model

Objects: `Source`, `Dataset`, `Paper`, `Model`, `Experiment`, `BrainRegion`, `Species`, `Claim`, `License`, `Contributor`, `Benchmark`.
Relations: `uses_dataset`, `implements_model`, `tests_claim`, `contradicts_claim`, `cites`, `measures_region`, `measures_modality`, `reproduces`, `derived_from`.

Default implementation: JSON catalog + immutable provenance records. Upgrade to SQLite for repeatable local use, then a graph database only if actual cross-source queries demand it.
