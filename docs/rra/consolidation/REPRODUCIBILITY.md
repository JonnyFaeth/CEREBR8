# Reproducibility and review checklist

## Pin the evidence

- Original published experiments 001–023: GitHub commit `4d0326215d18aa81917cd1810cc577df58287fea`, tree `63c7d4c37c870f79e5d8fb823958061127a220b1`.
- Retrospective effect analysis and plan: GitHub commit `21be5869f30b2c1d05fd935915867a6ac4202fe7`. Raw archives remain unchanged.
- External pilot protocol, data snapshots, licenses, exact hash manifest and runner: GitHub commit `b71e28ee35affd52255144e9ab489e4adc82e788` (published before benchmark fit). This is an exploratory public-data hold-out, not a blind preregistered study.
- Later consolidation documentation does not replace the original results. Each method's result and threshold should be interpreted with its own prospective protocol and data.

## Run from repository root

```sh
git clone https://github.com/JonnyFaeth/CEREBR8.git
cd CEREBR8
python -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.3.5 scikit-learn==1.8.0 gplearn==0.4.3
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest discover -s tests -v
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/consolidate_rra_effects.py
python scripts/run_external_srbench_pilot.py --output /tmp/rra_external_replay
```

Use Python 3.12 for the pilot. Historical runs have their own precise environments, replay files and dependency pins in the associated result documents, and may require separate environments. The retrospective script regenerates the committed JSON; verify the diff. The external pilot output destination above is separate from its archived result; compare metrics, splits, expressions, failure statuses and provenance, excluding elapsed time and platform details. Blocked rows of a trajectory remain dependent, and test formulas are public. A same-host replay completed: all 96 records matched across all non-timing fields; splits byte-identical; 67 unit tests passed. See [replay check](../../../experiments/rra_external_pilot/REPLAY_CHECK.json). The replay is not an independent replication.

## Scientific checks for a new reviewer

- Recount all CSV data records including compressed split files (only the first part has the header); reconcile 111,180, including 96 source rows in 023. Confirm archives correspond to protocol gates.
- Independently implement the scoring from original generated/observed data where possible. Confirm accepted-risk denominator, in-library coverage and stress rejection.
- Check data segregation, candidate generation, archive provenance, selection, evaluator-only truth, repeat seeds, failure retention and actual counts. Review measured-data preprocessing and lag reuse.
- Re-run in a new environment, on new independently authored task families with a locked evaluator. For claims of comparative performance, reproduce a genuinely maintained external comparator under consistent tuning and computation, and report all results.
- Check any submitted manuscript against the full evidence audit, review primary literature and confirm human authorship, affiliations, funding, conflicts, licenses and AI assistance. Provide review comments as corrections or GitHub issues. No journal or OSF submission has yet been made.

## Follow-up 024–026

- Prefit GitHub commits: [024](https://github.com/JonnyFaeth/CEREBR8/commit/661c5ca2e5b33a01103dfb77ee3e94f849866580), [025](https://github.com/JonnyFaeth/CEREBR8/commit/be135008f6665e4992f1f1c8257c317279def393), [026](https://github.com/JonnyFaeth/CEREBR8/commit/14c486c831a7eddd8910505a635772987e03ed05).
- Result commits: [024–025](https://github.com/JonnyFaeth/CEREBR8/commit/39a2a3eb537b593df5a6d40f23116f92dee82110), [026](https://github.com/JonnyFaeth/CEREBR8/commit/40712596debd634ac75e8eb18afb8797fb4c6d1c).
- All 75 unit tests pass in Python 3.12 / NumPy 2.3.5. [024](../PROTOCOL_024.md), [025](../PROTOCOL_025.md) and [026](../PROTOCOL_026.md) specify exact runners and archived data. Run each into a fresh output directory, not the original archive. For 026 concatenate the ordered compressed pieces before decompressing; do not decompress each byte-split piece independently.
- Run `python scripts/audit_rra_024_026.py --output /tmp/rra_audit.json` to independently recompute point metrics and budgets from raw ledgers, verify hashes and transition/admission continuity. Original derived [audit](../../../experiments/rra_consolidation/audit_024_026.json). Same-host reproducibility is not independent replication.

## Follow-up 027–029

- Prefit GitHub commits: [027 and 029](https://github.com/JonnyFaeth/CEREBR8/commit/482daf0f67045a3897f14ea91ddb321eed6e5646), [028](https://github.com/JonnyFaeth/CEREBR8/commit/9c4ff86d931ccb5692332066907577d09315b34d).
- [027/029 result publication](https://github.com/JonnyFaeth/CEREBR8/commit/8f861b90d0ca78bdbda2309588d576d02975cc9f). [028 result publication](https://github.com/JonnyFaeth/CEREBR8/commit/352f0c7a2f88c22a3aa2f8566d9a44fd68347ab0).
- All 83 unit tests pass. Frozen [027](../PROTOCOL_027.md), [028](../PROTOCOL_028.md), [029](../PROTOCOL_029.md) specify runners and data sources. Run into fresh output paths. Reconstruct ordered 029 compressed chunks before decompressing; raw hashes in summary. All outcome files and replay checks retained; same-host reproduction only.
- Run `python scripts/audit_rra_027_029.py --output /tmp/rra027_029_audit.json` to independently recompute archive metrics, check scout-route decisions, source-inclusive resource counts, eligible query indices, split disjointness and chronological state/admission continuity. Original [audit](../../../experiments/rra_consolidation/audit_027_029.json).
- Retrospective [025 routeability diagnostic](RETROSPECTIVE_ROUTEABILITY_025.md) is not a fit-budget-matched test; rerun `python scripts/audit_rra025_routeability.py --output /tmp/rra025_routeability.json`.
