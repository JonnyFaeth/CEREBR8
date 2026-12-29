# RRA-028 snapshot additions

Four previously unacquired second-derivative benchmark files, copied verbatim
from [lacava/ode-strogatz pinned commit](https://github.com/lacava/ode-strogatz/tree/9e24b3ab8594cf4d32af27f09b5d800fd6b7130b).
Each contains 400 independently published simulated observations, not physical measurements.
All four systems' first derivatives appeared in RRA-024 development; these are new file-level
targets, **not unseen system families or blind external replication**. Git connector blob IDs
and exact local SHA-1 Git object IDs matched at acquisition. See the original
[README and citations](../srbench_pilot/UPSTREAM_README.md) and [GPL-3.0 license](../srbench_pilot/STROGATZ_LICENSE).
The [manifest](manifest.json) covers the new files and old reused snapshots.
Secondary buck-converter measured records are unchanged from prior work under
[MIT](../buck/LICENSE).
