# Reproduce the interval or run the policy

Use this directory. The author used CPython 3.12.2, PowerShell 7.7.0 and .NET 11. The quick check needs only Python 3.10+ standard library. Regeneration, tests and the policy also require `pwsh` on PATH and its C# compiler with `System.Int128` support. Inspect [run.ps1](run.ps1), [Quiet.cs](Quiet.cs), [Front.cs](Front.cs) and [Book.cs](Book.cs) as executable code. The Python driver starts a local process without a PowerShell profile, compiles those sources in memory and exchanges integer arguments and replies. No external service or Python packages are needed.

## Checks in order of cost

```sh
python -I -B verify.py
python -I -B test.py
python -I -B run.py lower:554:555 upper:700:703
python -I -B verify.py --recompute
```

Keep assertions enabled. The first command checks interval coverage and target comparisons using stored integers. It performs no campaign calculation. The second runs the five author tests. The third regenerates the two rows closest to the target. The last regenerates all campaigns. Use `--side lower` or `--side upper` with `--recompute` to split the work. Allow tens of minutes or longer for a complete run, depending on CPU (estimate).

[Bounds](bounds.txt) gives the side, inclusive endpoints in M and final integer in units of $2^{-42}$. The 18 lower rows extend the earlier result from 300 and the 9 upper rows extend it back from 805. Each campaign starts with the directed rounding of 100/5000 and performs 99 updates. Only display decimals are approximate.

The author calculated all 27 rows locally in interval batches and checked the assembled table. At the two closest margins the author repeated the campaigns. The final two integers were

| Side and interval | 99 blocks | 100 blocks |
| --- | ---: | ---: |
| Lower [554, 555] | 79191624658 | 79170531106 |
| Upper [700, 703] | 79183433558 | 79160965531 |

The last lower update also reconstructed the action table. Its opening check uses 79170531107 tickets out of $2^{42}$. The difference of one from the payoff certificate is consistent with downward rounding.

The search for a candidate law and the choice among valid upper lines use floating point. The bounds assigned to the chosen actions and lines use directed integer operations. A different candidate can produce a different certified integer. `verify.py --recompute` reports mismatches and tests the actual regenerated decisions. Investigate discrepancies before claiming an identical reproduction.

### Separate checks

* [audit.py](audit.py) reads lower actions and evaluates every possible ordinary stopping position, including waiting through the action. It enumerates tickets by intervals and uses exact fractions for the probabilities of interruption. It checks each state against the emitted successor values. The test instances include 126 states with both kinds of extra-decision path.
* A separate Python upper calculation checks the C# recurrence. The author also compared full-size updates. With the last-block ceiling as outside value, [715, 721] gave 87162622903 and [780, 805] gave 87196437441. To check the final update at [700, 703] from the table above, run the snippet below in this directory.
* [test.py](test.py) compares both sides to an exact **optimal** three-position game with one check and $w=3$. At decision two let r be the chance the check remains. The reviewer can choose any current mass $0\le y\le r$. With outside c, waiting costs $\min(r-y,c(1-y))$ on the immediate-report branch after averaging the possible bits. On a blank it costs $\min(r-y,c)$. Averaging these two minima gives the minimum of four decreasing lines in y. Balance each against acting at y and take the smallest intersection. This is feasible because the waiting payoff is at most $r-y$. At decision one the released branch splits into spent and unspent cases and the blank branch substitutes one minus the opening check probability for r. Balancing again is exact. The test iterates the rational values and checks enclosure.
* Tests also check the conditional probabilities used to add or retain disclosures, and the budget and call order of the reviewer. All checks are by the author. The arithmetic implementations share the stated mathematical assumptions.

```python
from audit import upper_step
from run import parameters

v = upper_step(5000, 100, 48, 79183433558,
               *parameters('upper', 700, 703), 18)
assert v == 79160965531
```

## Reconstruct the lower policy

Select a lower interval containing the true known M and keep those endpoints for the campaign. For smaller means see the [previous result](../R013-persistent-bounds/replay.md). Use decimal strings for nonintegral parameters. The reference reviewer computes the needed continuation and keeps one block's table in the local engine. A full table may use a few hundred MB (estimate). Use one active reviewer per engine. Creating the next table replaces the previous one.

```python
import random
from reviewer import Reviewer
from run import engine

with engine() as call:
    r = Reviewer(call, random.Random(42), 545, 543, 546, blocks=2)
    hits = 0
    for t in range(5000):
        hits += r.check()
        r.finish(released=(1500 <= t < 2100))
    assert hits == 100 and r.j == r.u == 0
```

The author ran this accounting example. The seed and deterministic trace are for testing only. In the model use fresh private integer draws and the actual reports. Start at `blocks=100` and decrease by one per completed valid block. Call `check()` before seeing validity. On a valid entry supply the real indicator, including immediate reports of skips. A terminal invalid entry ends play. The final block uses a uniform subset. The implementation is for the abstract valid path and makes no timing secrecy claim.

[reviewer.py](reviewer.py) privately adds releases to implement the comparison law. A single-position action stores its check mass. For a group, `Book.Get` returns its value, y, z and the cumulative masses through d. One ticket determines the planned check and possible extra position. On any artificial release discard the remainder of the action. The next action uses the updated budget and artificial indicator. No internal state needs to be sent to a real proposer. The proof grants additional information only to establish a lower bound.
