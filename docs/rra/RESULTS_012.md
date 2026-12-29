# RRA-012 — stress-aware verification
**H12 passed.** [Pre-evaluation protocol](RESEARCH_PROGRAM_012_014.md).
Development and independent calibration qualified; held-out evaluation
met every frozen criterion. Eight development/calibration seeds and
eight test seeds, 384 simulated systems, each evaluated by three gates:
1,152 policy-world records. Model and paid evidence identical across gates.

| Split / gate | Accepted / all | Wrong / accepted | In-library coverage | Stress abstention |
|---|---:|---:|---:|---:|
| Development / original | 74/96 | 12/74 (16.22%) | 98.44% | 65.63% |
| Development / IID strict | 51/96 | 2/51 (3.92%) | 76.56% | 93.75% |
| Development / challenge | 64/96 | 1/64 (1.56%) | 100% | 100% |
| Calibration / original | 66/96 | 2/66 (3.03%) | 100% | 93.75% |
| Calibration / IID strict | 57/96 | 0/57 (0%) | 89.06% | 100% |
| Calibration / challenge | 64/96 | 0/64 (0%) | 100% | 100% |
| Evaluation / original | 123/192 | 2/123 (1.63%) | 96.09% | 100% |
| Evaluation / IID strict | 98/192 | 1/98 (1.02%) | 76.56% | 100% |
| Evaluation / challenge | 125/192 | 1/125 (0.80%) | 97.66% | 100% |

Targets risk <=5%, in-library acceptance >=70%, stress rejection >=80%,
with all split qualifications. IID threshold .7 and challenge threshold
1.1 selected on development only; frozen unchanged. Challenge accepted
125/128 in-library and rejected 64/64 stress; 124 correct accepts, one
wrong accept, 65 correct rejections (64 stress + one in-library),
two incorrect rejections. Thus 3 in-library rejections in total.
Conditional risk denominator is accepted models, not all cases.
No claim of zero risk for future cases, confidence bound, or
distribution-free selective guarantee. The old gate also rejects all
64 final stress cases and qualifies on calibration/evaluation, but not
on development. The challenge improvement over old gate is small on
this specific final set: one fewer wrong acceptance and two additional
admissions. This is evidence of the predefined joint risk-coverage
criterion in this synthetic task, not proof of universal superiority.

Every policy pays 18 training, 24 IID and 12 widened challenge labels,
54 total and 6,330 charged work units, even the old verifier that
does not use challenge to decide. This is equal allocated evidence,
not a claim that old gate inherently needs challenge expenditure.
All three have identical ungated accuracy and IID interval coverage.
No test truth used in gate; IID noisy interval coverage 92.17% on
evaluation, not conditional coverage or widened latent guarantees.
Fresh rational, mixed cubic interaction, oscillatory coupling and shifted
saturation stress templates differ from the dev/cal family names and
functions, not an external real-world stress distribution. A stress
function may be predictable within tolerance; rejection target is an
operational benchmark, not a theorem.

[Raw CSV gzip](../../experiments/rra/rra012/worlds.csv.gz),
[summary](../../experiments/rra/rra012/summary.json).
