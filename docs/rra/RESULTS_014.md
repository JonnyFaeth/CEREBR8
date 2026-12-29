# RRA-014 — external measured forecasting and interpreter portability
**H14 not met.** [Pre-evaluation protocol](RESEARCH_PROGRAM_012_014.md).
First independent recorded physical data in this sequence:
[provenance](../../data/external/rra014/PROVENANCE.md).
Both upstream public-domain CSV git blobs reproduced exactly. No
test-label fitting/tuning. 2 series, 12 paired selector seeds,
6 policies, 69 sunspot and 20 Nile final chronological test years:
6,408 predictions (not independent data points).

| Policy | Sunspots mean test RMSE | Sunspots interval coverage | Nile mean test RMSE | Nile interval coverage |
|---|---:|---:|---:|---:|
| Random poly2 | 38.33 | 63.04% | 165.40 | 89.17% |
| Sampled poly2 | 22.81 | 77.17% | 141.49 | 89.58% |
| Full poly2 | 22.48 | 81.16% | 140.52 | 90.00% |
| External linear Ridge | 24.78 | 66.91% | 136.22 | 85.83% |
| External polynomial Lasso | 34.27 | 65.70% | 163.51 | 89.58% |
| Persistence | 32.78 | 68.12% | 153.09 | 90.00% |

Annual sunspot count RMSE in source units; Nile flow RMSE in source
10^8 m^3 units. Mean per-seed RMSE, not pooled across repeated years.
Sampled reduces error versus random by 40.49% on sunspots and 14.45%
on Nile, but is 1.48% worse than full on sunspots and 3.87% worse than
external linear ridge on Nile. The heldout interval coverage requirement
>=85% fails for sunspots. H14 required >=5% lower mean RMSE than the
strongest other comparator on both datasets and adequate interval
coverage. Neither dataset meets RMSE criterion. Preserve the result.

Training triples are non-overlapping in chronological history, visible
lag features exclude all candidate target years. Fit budget 18/60
labeled triples for sunspots, 12/20 Nile; persistence no fit labels.
Normalization from visible lag features only, no calibration/future
targets. Calibration 60 and 20 following years, test 69 and 20 final
years respectively; prior observed actual lag values allowed for
one-step forecasts, no test target reused to fit or select model.
No multi-step forecasting guarantee. The same historical years
recur across policies/seeds. Empirical interval undercoverage on
sunspots reflects temporal and distribution-shift limitations;
exchangeability cannot be assumed. Retrospective labeled subset
selection is not physical intervention, and time-series forecasting
is not causal system identification. Linear Ridge/Lasso are external
numerical references, not PySINDy or symbolic regression. Stronger
external identification and symbolic regression benchmark remains
outstanding due to missing implementations. Only two external series,
not evidence of broad transfer.

## Portability and replay
Primary environment CPython 3.12.16; reran all 10,632 deterministic
records and summaries exactly in same environment. Separate CPython
3.13.5 executable on same host replicated all 1,152 RRA-012 and
3,072 RRA-013 non-instrumentation rows and summaries exactly. 014
external sklearn 1.8.0 comparator only run in primary runtime; not
claimed alternate-runtime replication. CPU host and code shared,
not independent external replication. Exclude elapsed time and traced
allocation from exact comparisons. Pinned sklearn environment reused
from requirements-rra-010.txt.

[Raw CSV gzip](../../experiments/rra/rra014/worlds.csv.gz),
[summary](../../experiments/rra/rra014/summary.json).
