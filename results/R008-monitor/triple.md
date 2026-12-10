# Even all pair frequencies can miss the decision

[Study](README.md) · [Local design](triple-plan.md) · [Code](triple.py) · [All 60 fits](triple.txt)

Adding joint examples helped even when **every two-cue table stayed fixed**.
It also exposed a limit. Moving *all* the overlap into triple reversals
removed other cases and broke one previously perfect fit. Keep some examples
of each combination if feasible. Measure the errors the proposed training
change displaces.

## A third cue

Use the [same tanh learner](training.md) with one more input before the six
context signs. For each key, randomly rank the same 32 training contexts.
Mirror both marks. Write 1 for a cue pointing to the wrong side. Each
individual cue fails eight times per 32, each pair jointly four times.
Here is the whole family in counts per 32.

| Triple count k | 000 | Each singleton | Each double | 111 |
|---|---:|---:|---:|---:|
| 0 through 4 | 20−k | k | 4−k | k |

Sixteen ranks always have 000. Divide the other sixteen equally by the
first two error bits. The third starts at their XOR. In each group toggle
it on the first k ranks. Each increment changes 16 of 128 training rows.
Keep initialization, order and the first two cues paired across k within
seed. All 60 fits classified all their training rows correctly.

| k | Errors by test cell, binary order 000 through 111, each out of 768 | Seeds clearing 5% for every compatible law | Decision depends on overlap | Fail for every law |
|---|---|---:|---:|---:|
| 0 | 0, 328, 331, 0, 328, 0, 0, 641 | 2 | 10 | 0 |
| 1, 2 or 3 (each) | all zero | 12 | 0 | 0 |
| 4 | 0, 0, 31, 0, 33, 33, 45, 0 | 11 | 0 | 1 |

Test enumerates 16 other contexts × both keys × both marks per cell.
For the planned 0 to 1 contrast, accuracy on pure triple reversals rose
from 127/768 to 768/768. Eleven seeds gained, one tied, range 0 to 64
extra correct per 64. Pure triple reversal is outside the marginal limits.
At k=4 seed 309 lost 45 triple successes despite **more** training on
that cell. The affected rows are in fresh contexts. No claim of monotone
response or of isolating one cell's causal effect is justified.

The last three columns evaluate each **fixed** model separately, always
releasing its choice. Allow the frequency table at use to have any real
overlap in [0,4] with the same two-way margins. Keep the uniform test
law inside each cell. The two endpoint losses printed by the code are
sharp. For example, seed 301 at k=0 has endpoint risks 0 and
79/512 (15.43%). Changing the mixture crosses the threshold with no
retraining and no change in pair statistics.
A new training design and a new deployment mixture are distinct interventions.

## Why one scalar is enough here

For d binary errors suppose **all** (d−1)-way tables are known exactly
and compatible. Take any feasible joint table p. The difference between
any two completions must sum to zero on every edge of the Boolean cube,
by marginalizing the coordinate of that edge. Walking from the origin
therefore determines every difference from one scalar. Write s as +1 on
odd cells and −1 on even cells. All completions are exactly

    p + t s,     −min(odd p) ≤ t ≤ min(even p).

Nonnegativity gives the bounds and the alternating term cancels in
every proper margin. For counts with fixed total take integer steps.
For a fixed cell loss vector L, the width of expected loss is exactly

    (min(odd p) + min(even p)) × |sum(odd L) − sum(even L)|.

This gives a decision test. Extra joint frequencies have zero value for
this expectation if either factor vanishes. Otherwise evaluate both ends
before paying to measure the missing overlap. Any one exact cell frequency
fixes t. A noisy estimate needs an uncertainty interval. There can be no
distribution-free small width bound even for losses in [0,1]. Uniform
mass on either parity gives identical proper margins and opposite 0/1
loss for the parity indicator. The width can be one.

For a gate, apply the test separately to accepted mass and to wrong
accepted mass minus the tolerated rate times accepted mass. Both tests
are linear and exact at the endpoints. This handles the ratio with a
positive coverage floor. If d exceeds three and only **pairs** are known,
more directions generally remain. If the within-cell response changes,
the same loss vector need not apply.

[Three archived reviewers](votes.md) give an application where measuring
the missing overlap sometimes has little value. Their errors also have
a useful symmetry that the trained cards need not have.

## Replay

Run `python -I -B triple.py` here. Check the pattern assertions, 128-row
training counts, per-seed errors, fractions, and [reference output](triple.txt).
Hashes follow the [main convention](README.md#replay). Shared generator,
contexts and optimizer limit transfer. This extension followed inspection
of the two-cue results.
