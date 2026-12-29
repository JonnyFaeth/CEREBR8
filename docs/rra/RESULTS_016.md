# RRA-016 — Rolling uncertainty on new measured temporal series

**Joint gate FAIL (one of two datasets passes).** Frozen
[protocol](RESEARCH_PROGRAM_015_017.md); [summary](../../experiments/rra/rra016/summary.json),
[records](../../experiments/rra/rra016/worlds.csv.gz).
253 held-out months, 1,012 prediction/interval method rows. All point
model parameters and scaling fixed from training; rolling residual updates
use past outcomes only. Raw public-domain inputs preserved.

| Dataset | Train/cal/test n | Ridge RMSE | Seasonal RMSE | Last RMSE | Fixed coverage/width | Rolling coverage/width | Gate |
|---|---:|---:|---:|---:|---:|---:|---|
| El Niño (°C) | 427/146/147 | .5271 | 1.4383 | 1.1641 | 91.16% / 1.7851 | 92.52% / 1.8560 | PASS |
| Mauna Loa CO₂ (ppm) | 277/94/106 | .6137 | 1.7874 | 1.2683 | 83.96% / 1.7605 | 86.79% / 1.9414 | FAIL |

Ridge beats both persistence baselines on both series. Rolling increases
interval coverage on each while keeping identical point estimates, but
CO₂ intervals widen 10.28% (limit 10%). Nino width increases 3.98%.
CO₂ rolling first/second half coverage 83.02%/90.57%; El Niño
94.52%/90.54%. Test periods: 1998-10 to 2010-12; 1993-03 to 2001-12.
CO2 calendar gaps excluded without interpolation; complete 12-month
lag rows only. These are retrospective one-step forecasts, not
predictions issued historically, and no coverage guarantee under serial
dependence. No retuning on these test blocks.
