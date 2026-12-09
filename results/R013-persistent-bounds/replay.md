# Reproduce the bounds or run the reviewer

Use this directory in a checkout with the sibling `R013-release-runs` and `R013-early-receipts` modules present. The calculations need Python 3.10+ and its standard library. Run with assertions enabled. The optional accelerator uses `pwsh` on PATH and its built-in C# compiler with `System.Int128` support. The author used CPython 3.12.2 and PowerShell 7.7.0 on .NET 11. No package installation is needed for the Python path.

## Three levels of checking

```sh
python -I -B verify.py
python -I -B test.py
python -I -B verify.py --recompute
```

1. The quick check verifies coverage of the intervals and recomputes the campaign decisions **from stored integers**. It reports zero regenerated rows.
2. The tests enumerate small public stopping games with exact rational probabilities. They compare the full-disclosure limit with the inspection formula, check the probability identities used for retaining releases, and exercise the reviewer. The optional engine comparison is skipped by default.
3. Full regeneration checks every integer in [bounds.txt](bounds.txt). Expect a substantial CPU calculation. The Python-only full run may take hours. To split work use `--side lower` or `--side upper` with `--recompute`.

For the faster route inspect [fast.ps1](fast.ps1) and [Fast.cs](Fast.cs) as executable code. The flag launches PowerShell without a profile and compiles the local C# source in the process. It passes integer inputs over standard input. No network service is involved.

```sh
python -I -B test.py --fast
python -I -B verify.py --recompute --fast
```

The accelerator targets the benchmark. It uses checked integer operations and restricts the lower outside value to at most 0.09. Python supplies the exact group weights, menu choices and outer iterations. To replay individual intervals, for example the two closest margins, use

```sh
python -I -B compute.py --fast r:297.5:300 u:805:810
```

Omit `--fast` for Python only. In this interface leave the upper endpoint empty for infinity, as in `u:15000:`.

### Table format and evidence

Each row starts with a kind and two inclusive endpoints for M. Overlap is allowed. The lower rows extend the [previous result](../R013-release-runs/README.md) starting at 12.5.

* `l` and `r` give one-block lower values at scale $10^{10}$, in the order returned by `compute.designs(kind)`. The latter uses more candidate floors and outside values. Apply `compute.campaign` for the 100-block guarantee.
* `u` gives a 100-block upper value at scale $10^{12}$. Here `inf` includes the whole-block endpoint.

The author regenerated all 18 lower and 21 upper rows with the accelerator and ran the five tests with `--fast`. The weakest lower bound over these new intervals is approximately 0.01800237861579658. The largest upper bound is 0.017999671823. These are conservative outputs of different games used for comparison. No simulation of rare campaigns enters the decisions.

The two engines also agreed exactly on selected full-size calculations. At [297.5, 300] the last lower design returned 180636049 in lower units. At [810, 815] the two- and four-block upper values in upper units were 19832008787 and 19593145695. At [15000, infinity] they were 19961981111 and 19887977198. The Python-only path was checked on samples. The engines share inputs and reasoning, so agreement is an implementation check. No independent scientific review or formal verification is claimed.

## Reconstruct the policy

Choose a lower row containing the known parameter and keep that interval for the campaign. For smaller means use the [earlier policies](../R013-release-runs/README.md). [reviewer.py](reviewer.py) builds a block table on demand. A full table can use a few hundred MB of memory (estimate). Keep only the needed block or reuse tables for the same selected design. The reviewer can calculate the policy from the interval and the number of blocks left. It never uses future indicators.

For example, the following runs one valid block with a deterministic test trace. The seed and trace are solely for exercising accounting. In the actual mathematical policy use private fresh randomness and the game's own indicators.

```python
import random
from reviewer import Reviewer

r = Reviewer.from_row('r', '297.5', '300', blocks=100, rng=random.Random(1))
hits = 0
for t in range(5000):
    hits += r.check()
    r.finish(released=(t % 1000 < 300))
assert hits == 100 and r.j == r.u == 0
```

The author ran this accounting check. Call `check()` before the current entry and `finish(released)` after each valid one. Stop on the first invalid entry. The indicator says whether the true bit was released, including releases of skips. Never publish live private counters or proposed group lengths. The reference code makes no claim to hide execution timing in a real implementation.

For each remaining horizon `verify.policy` selects the maximizing design in the lower iteration and regenerates its actions with Python. At a new action the key is (checks left, skips left, previous release indicator), with `None` initially. A fraction specifies one privately randomized check decision. A group entry specifies its local floor. A released check ends that group immediately. A released skip does not. At exhaustion or full remaining coverage the budget determines all remaining decisions. The last block uses a uniform subset.
