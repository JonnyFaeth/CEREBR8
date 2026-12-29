# RRA-007 — active continuous noisy identification
**H7 not met.** [Prospective protocol](RESEARCH_PROGRAM_006_008.md).
Six seeds; 108 in-dictionary systems and 36 stress worlds per policy,
720 policy-world records. Gate combines noisy validation error and
predictive leverage; heldout tests use latent derivatives and rollouts.

| Policy | In-library verified success | Mean observations (incl. validation) | Mean charged work | Stress abstention |
|---|---:|---:|---:|---:|
| Passive | 26/108 (24.07%) | 41.87 | 2,386.83 | 35/36 (97.22%) |
| Random | 22/108 (20.37%) | 42.00 | 2,394.00 | 36/36 (100%) |
| Sampled active | 79/108 (73.15%) | 40.96 | 7,392.67 | 26/36 (72.22%) |
| Full active | 86/108 (79.63%) | 40.31 | 27,025.83 | 29/36 (80.56%) |
| Sparse random | 23/108 (21.30%) | 42.00 | 4,338.00 | 35/36 (97.22%) |

Sampled active adds 52.78 pp accuracy over random but misses the 80%
absolute threshold, obtains 2.47% fewer observations, and misses 80%
stress abstention. Its cost proxy is ~72.65% lower than full active
and ~3.09x random. Low/high noise in-library results: sampled 46/56
and 33/52; random 13/56 and 9/52; full 50/56 and 36/52.
All stress-world verified accuracies are zero; sampled incorrectly
accepted 10/36 stress laws and 2/108 in-library laws. Full incorrectly
accepted 7/36 stress laws and 2/108 in-library laws. The primary
objective is joint; the large improvement is a component result only.

Acquisition deliberately optimizes predictive leverage, which is also
part of the acceptance gate. More active cases passed the gate (81/108
sampled vs 23/108 random); this is a valid verification-efficiency comparison
under the shared gate, but does **not** isolate ungated prediction accuracy.
We did not retain the ungated coefficients or holdout error for rejected
cases; a new protocol should log them and report risk/coverage curves.
Random abstention is useful safety behavior, not necessarily bad underlying
model fit. No true externally collected continuous data, no exact recovery
of governing terms asserted, and the sparse regression comparator is only
SINDYc-inspired (not a validated full implementation). Latent simulated
derivatives observed with noise are easier than real derivative estimation.
Stress laws are not guaranteed impossible to approximate on the finite
domain. Work is a fixed arithmetic accounting proxy, not physical energy,
runtime, or actual FLOP instrumentation. The result justifies testing
active discovery against stronger external identification baselines
and measuring out-of-library uncertainty.

Raw [CSV](../../experiments/rra/rra007/worlds.csv) and
[summary](../../experiments/rra/rra007/summary.json). Reproduce:
`python -m cerebr8.cli rra7 --output experiments/rra/replication007`.
