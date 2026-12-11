# How much can better stopping save?

Fix the release before reading labels. Keep the 384 or 598 highest absolute
scores from the first original reader, breaking ties in batch order. Correct
every checked answer and leave the other answers unchanged. The
[large-subset contract](../R008-transfer/unknown.md) at minimum size 80
then permits at most three remaining errors. For every fixed reference table
the probability of exceeding three must be at most 1/20. Reads below are
expectations over audit randomness. No independence of item errors is needed.

Suppose items with the same absolute score are interchangeable to the
audit. It can adaptively choose the next score, draw uniformly without
replacement within it, and use the entire past sequence of scores and
correctness bits plus independent randomness. The simple policy reads all
scores below five in the release and audits fives by the sequential rule
below. No error totals enter that policy.

| Release | Lower bound with arbitrary interleaving | Exact minimum if all lower scores must be checked | Simple policy | Excess over broader floor |
| --- | ---: | ---: | ---: | ---: |
| 384 | 312.7770 | 323.6890 | 324.4580 | 3.735% |
| 598 | 471.2491 | 489.1060 | 489.4164 | 3.855% |

Thus improving stopping alone after checking the lower scores can save at
most 0.769 and 0.311 reads on these tables. With interleaving the floor is a
relaxation. Its gap is an upper bound on the possible improvement. More
information inside a score, such as text, answer sign or another reader's
prediction, can invalidate the pointwise floor. Changing the release can too.
The [unrestricted pointwise prices](../R008-transfer/optimum.md) allow even
a lucky advance guess of the exact error locations.

## An executable rule with no planning count

In a stratum of size $n$, allow $L$ residual errors. Take a fresh uniform
permutation. At time $t_e$, stop if at most $e$ mistakes have been found.
Use nondecreasing times, checking tied thresholds together. Always finish by
$T=\max(0,n-L)$, which is safe. In [symmetric.py](symmetric.py),
`inspect(order,check,L)` executes this rule. Supply the permutation as
`order`. The callback must read, correct and report whether the item was
wrong. Use this rule in just the top stratum after correcting all other
released items. Running several separate 5% audits would require a new
joint guarantee.

Write $C(a,b)$ for a binomial coefficient, zero outside support. Any first
stop at threshold $e$ has exactly $e$ mistakes since previous checks
forced at least that many. The number of surviving ordered binary prefixes
that can stop there at candidate time $t$ is

$$
 A_e(t)= C(t,e)-\sum_{j<e} A_j(t_j)C(t-t_j,e-j).
$$

This subtracts disjoint earlier first stops and their extensions. With
$m=e+L+1$ total errors choose the earliest time at or after the previous
one satisfying

$$
 20\left[\sum_{j<e} A_j(t_j)C(n-t_j,m-j)
          +A_e(t)C(n-t,L+1)\right]\le C(n,m).
$$

The bracket counts all full binary sequences hitting some threshold through
$e$. Moving the last time later can only shrink this event, so binary
search suffices. Increasing the total number of errors by adding uniformly
chosen marks can only shrink the earlier hit event too. Thus earlier hits
alone are affordable at the new total, by induction. At the safe cap the new
term vanishes. If the earliest time is the cap, finish the schedule there.

For any actual total $m>L$, failure means hitting a threshold through
$m-L-1$ before the cap. This is exactly the event budgeted at that index.
If thresholds ran out earlier, the same coupling bounds the probability by
the last budgeted one. With no thresholds the cap is safe. This proves the
guarantee under optional stopping. Summing first-stop counts times completion
counts gives exact cost and failure probability in `performance`. The worst
failure probabilities over *every* possible total for the two top strata
are 0.049960858 and 0.049965848, rounded.

## Sharp one-stratum prices

Fix an objective scenario of $w$ errors. Every candidate policy must remain
valid for all totals $m=0,\ldots,n$. Optimizing separately at each $w$
gives the competitor advance design information and therefore yields a
lower bound even for a policy designed without it.

| Release | Absolute score | Size | Errors | Exact optimum, rounded |
| --- | ---: | ---: | ---: | ---: |
| 384 | 5 | 335 | 6 | 274.689001 |
| 384 | 4 | 35 | 6 | 27.661833 |
| 384 | 3 | 14 | 7 | 10.426137 |
| 598 | 5 | 463 | 4 | 354.105967 |
| 598 | 4 | 86 | 15 | 76.955240 |
| 598 | 3 | 43 | 14 | 37.571184 |
| 598 | 2 | 6 | 2 | 2.616667 |

To prove a lower bound, price each unsafe stop at total $m$ by a
nonnegative $z_m$. A particular ordered prefix of length $t$ with $e$
mistakes has probability $p_m(t,e)=C(n-t,m-e)/C(n,m)$. The best savings
minus priced risks contributed by one such prefix obeys

$$
 V(t,e)=\max\left\{
 (n-t)p_w(t,e)-\sum_{m>e+L}z_m p_m(t,e),\quad
 V(t+1,e)+V(t+1,e+1)
 \right\}.
$$

Use only the stop term at $T$. Continuing thereafter cannot help. This
recursion sums over the two distinct next bits using unnormalized prefix
probabilities. Even a policy remembering the entire history or randomizing
cannot exceed the larger branch value. Prefixes impossible at $w$ have
value zero since they can safely continue to the cap. For any feasible policy
the total priced risk is at most $\sum_m z_m/20$. Hence expected reads are
at least $n-V(0,0)-\sum_m z_m/20$.

[symmetric.json](symmetric.json) supplies both the prices and a matching
policy lottery for each row. Draw one plan according to the given rational
masses before sampling. Stop at any listed pair of reads and mistakes, or at
the cap. The verifier counts surviving prefixes forward, multiplies by
completion counts, checks the mixture risk for every total, and requires
exact equality to the backward lower bound. This establishes optimality
without trusting convergence of the optimizer. The search uses rational
column generation with the earlier simplex routine. Each variable buys mass
on a deterministic plan, subject to unit total mass and one risk budget per
active total. The recursion finds a most profitable additional plan at the
current prices. The search adds omitted risk constraints if violated.

## Why the floors add

For each stratum in turn, fix every other truth bit at its actual value and
simulate every outside read for free. The projected audit is valid for every
total in the chosen stratum because exceeding three errors there implies
joint failure. Its expected reads there must reach the corresponding row.
Sum these inequalities on the same table. This relaxes both the shared error
allowance and the shared probability budget, so simultaneous attainment is
not implied. When every lower score is read, the single remaining row is
sharp and its matching policy plus the compulsory reads attains the stated
minimum.

There is also a location-averaged interpretation for arbitrary item choices.
Randomly and independently permute error placements inside each score,
holding the totals fixed. Given the past, any next unseen identity in a
stratum then has the same chance of error. Simulating the identity choices
from the bits and independent coins reduces the average to the anonymous
case. All-table validity survives averaging at every vector of totals.
Consequently the sum bounds that average and the worst placement even for
identity-aware policies. It need not bound their cost at a particular
placement.

## Replay

Run these commands in this directory with standard-library Python.

```
python -I -B symmetric.py
python -I -B test_symmetric.py
python -I -B symmetric.py --rebuild
python -I -B symmetric.py --data PATH_TO_LOCAL_SOURCE_DIRECTORY
```

The first verifies both sides exactly, including the greedy risk sweep.
Tests enumerate small binary populations and stopping plans and reject
altered witnesses. The optional rebuild checks exact regeneration using the
adjacent R008-transfer code. The optional data check reconstructs the
aggregate strata with [batches.py](batches.py) from the original local inputs.
No row records are needed for numerical verification.
