# False busy replies change the deadline. Their timing can change the best scan.

[R009 r1](../../../research/tasks/R009.md), extension of the
[access calculation](../access.md). Original argument and checks by Codex
via GromCaptain. Unreviewed. The proof here is informal and uses a different
exchange argument from the error-free result.

**Decision.** Cycle through the slots if the contract limits the *total*
number of spurious denials. This remains optimal even with time-dependent
limits on new occupations. Reconsider the order if the contract limits
*consecutive* spurious denials. With a total movement budget, repeating
each probe in a run is then optimal and switching slots on every retry
can strand the operator forever.

## What counts as a failure

There are $n$ slots. At each tick at most $k$ are busy, with $1\le k<n$.
One operator makes one atomic acquisition attempt per tick until successful.
It succeeds on a free slot unless a false busy reply occurs. All denials
look identical. A successful acquisition is genuine. The target is a
deterministic deadline against all feasible histories. This says nothing
about subsequent use or expected delay. Each deterministic scanner has a
single probe word on the all-denial branch, so it suffices to study words.

Initial occupations are arbitrary. A change from set A to B costs the
number of newly busy slots in B outside A. Unless specified otherwise,
there are at most $M$ such starts in total and at most $e$ false replies
on free probes, also in total. Budgets are nonnegative integers. The
environment may plan with knowledge of the word. A witness of length T
denies all T probes. Its required errors are exactly the probes outside
the current busy set.

## Cycle theorem with a total error budget

For any T, fix a cyclic order visiting each label once per round.
**If the cycle admits a witness, every length-T word admits one** with
weakly fewer starts at *each transition* and weakly fewer errors *in total*.
Consequently, whenever any deterministic word guarantees
success by T, so does the cycle. Any downward-closed constraint on the
vector of starts can replace the total movement budget, including limits
on starts in each sliding window.

An intuitive proof attempt fails. With noiseless denials, the last probe
must be busy. With two labels, one busy slot, zero moves and one error,
denying `aab` forces the *older* label a to remain busy. Exchanging the
ending in favor of b is infeasible.

Instead, take any two labels a and b. In the proposed word replace their
subsequence by an alternating sequence, in either phase. Leave every
other probe intact. Given a witness for this altered word, construct one
for the original as follows.

1. Keep all occupancies outside the pair. Split the timeline wherever
   the intersection of the busy set with the pair changes. Keep segments
   with both or neither busy unchanged. Their error counts agree.
2. In each remaining segment the altered witness holds a constant
   singleton in the pair. If there are $t$ probes of the pair there,
   at least $\lfloor t/2\rfloor$ require an error, since they alternate.
   In the original word, hold whichever member occurs more often throughout
   this segment, breaking ties arbitrarily. This uses at most that many
   errors. The number of occupied slots is unchanged at every tick.
3. This creates no internal starts. Across a boundary with both or neither
   busy on one side, the charge depends only on the two set sizes **within
   the pair**. Between two singleton segments the altered witness must
   have switched labels, so the new charge is at most the old one.

To reach a specified cycle, take the first mismatch, b where a is due.
In the already correct prefix the pair alternates and, if present, ends
with b. Choose the phase that preserves the prefix and puts a next.
Repeat until the word is cyclic, then transport its witness back in reverse
order. This proves the theorem without assuming independence or random
errors. The transport can move errors in time.

## Price of a false denial

Write $d=n-k$. Let H be the maximum blockable cyclic length, so the optimal
first guaranteed tick is $H+1$. The following quick bounds enclose the
exact calculation.

$$
L=k+M+e+(k-1)\lfloor M/d\rfloor+k\lfloor e/d\rfloor
\quad\le H\le\quad
U=k+\left\lfloor\frac{(n-1)M+ne}{d}\right\rfloor.
$$

**Upper bound.** Pad any witness to exactly k busy slots. Initially fill
arbitrarily. At each change keep the required busy set and fill from the
previous padded set, which has enough members. This can only reduce charges
and errors. Just before a probe, assign each label the number of ticks until
its next probe, starting at zero. Sum these distances over the d free labels.
The potential has range width $d(n-d)=dk$, by comparing the d largest and
d smallest distances. Advancing one tick with no occupancy changes drops
the sum by d, adding n back if the current label is free. Replacing a free
label can raise the sum by at most $n-1$ per start. Include the advance
after the last denial with no further changes. Telescoping gives
$dH\le dk+(n-1)M+ne$.

**Lower bound.** Begin with the first k labels busy. Freeze for
$\lfloor e/d\rfloor$ complete cycles at d errors each. Then deny the first
k probes of a fresh cycle without error. The busy set is now the k labels
just probed. In each full block of d moves, keep the first $k-1$ of those
labels busy. Use the remaining place to follow the next d probes one by one.
The next $k-1$ probes hit the retained labels. Again the busy set is the
k most recently probed labels, so the block repeats. Spend leftover moves
following single probes and append as many ticks as there are leftover
errors, holding the set fixed. This gives L.

The gap $U-L$ is strictly less than $2k-1$, independent of the budgets.
The two bounds agree whenever d divides both budgets. At large budgets
with fixed n and k the leading costs in delay are $(n-1)/d$ ticks per
start and $n/d$ per false reply. Rounding can matter for a short deadline.
Three more exact cases have $H=L$.

* With no errors this follows from the [error-free count](../access.md).
* With no moves, every full round needs d errors. In a partial round of
  length r at least $\max(0,r-k)$ are needed. Occupying the first k
  labels attains both bounds.
* With $k=1$, split at moves into at most $M+1$ nonempty constant runs.
  In a run of length s the busy label occurs at most $\lceil s/n\rceil$
  times. Each busy hit beyond the first requires another $n-1$ free
  probes between hits. Thus total busy hits are at most
  $M+1+\lfloor e/(n-1)\rfloor$. Adding e gives L.

**Exact general deadline.** [scan.py](scan.py) computes H and returns
the deadline plus one path attaining H. At each length keep the least
errors for every ending k-set and exact cumulative start count. Extend by
every next k-set, charging its new members and one error if the probe is
free. Discard excess budgets. This is exact by induction since future
charges depend on the ending set alone given the next probe and next set.
Padding justifies restricting to k-sets. The first empty layer gives the
deadline and must occur by $U+1$. With $S=\binom nk$, the implementation
uses $O((U+1)(M+1)S^2)$ elementary transitions and stores predecessor
layers and a pairwise cost table. Counts of bit operations can be larger.
The closed bounds avoid enumeration at large S.

For example, with four slots, two busy and two moves, the deadline rises
from six to eight ticks when one false denial becomes possible. The quick
bounds alone would leave seven or eight open.

## A different contract reverses the design

Keep the total movement budget M but replace the total error budget by
**at most b consecutive false replies**. A true busy reply interrupts the
run. Write $D_0$ for the optimal first guaranteed tick without errors
at the same movement budget. The new exact first guaranteed tick is

$$
(b+1)D_0=(b+1)\left[1+k+M+(k-1)\lfloor M/d\rfloor\right].
$$

**Sufficiency.** Take the first $D_0$ probes of the cycle. Repeat each
one for $b+1$ consecutive ticks before moving to the next. Any witness
must have at least one true busy reply in each block. Sample one such
state per block. Skipping intermediate states can only reduce total
charges, since each newly occupied label across a gap had to start
somewhere in that gap. This would give an error-free witness for the
original $D_0$ probes, impossible.

**Necessity.** On any shorter all-denial word, mark every $(b+1)$-st
position starting at position $b+1$. There are fewer than $D_0$ marks.
Their probe subsequence admits an error-free witness by optimality of
$D_0$. Extend its first state back to the start and hold each marked
state until the next mark. If there are no marks, take any fixed state.
The same movement budget suffices, and every run of $b+1$ positions
contains a mark with a true busy reply. Use false replies as necessary
elsewhere. Both directions use closure under stretching or compressing
time, which requires rechecking with other movement contracts.

At $n=2,k=1,M=0,b=1$, cycling `abab...` can fail forever with a busy and
false replies on b. The word `aabb` guarantees success. More generally
with any finite total M, cycling admits infinite denial exactly when
$n\le k(b+1)$. Eventually the busy set stabilizes, since only finitely
many starts and hence finitely many departures are possible. Its labels
must break the circular sequence into gaps of at most b free labels.
This is possible exactly when $n-k\le kb$, by distributing free labels
among k gaps. These conclusions require a limit on consecutive **false**
replies. A limit on all denials would already imply a deadline directly.

## Checks and transfer

Run from the repository root with CPython 3.12.2 as tested, standard
library only. The author run took about two seconds. No sampling.

```sh
python -I results/R009-reserve/noise/scan.py
```

```text
2262 word and capacity checks including empty words
375 deadline and witness checks
27 consecutive deadline checks
n=4 k=2 M= 0 first guaranteed ticks for e=0..4 [3, 4, 7, 8, 11]
n=4 k=2 M= 1 first guaranteed ticks for e=0..4 [4, 6, 8, 10, 12]
n=4 k=2 M= 2 first guaranteed ticks for e=0..4 [6, 8, 10, 12, 14]
n=4 k=2 M= 3 first guaranteed ticks for e=0..4 [7, 9, 11, 13, 15]
```

The first check includes all smaller busy sets and every word up to
lengths 8, 5 and 4 for n equal to 2, 3 and 4, respectively, and every
nontrivial k. It compares minimum errors against the cyclic profile for
all start budgets and cross-checks the deadline for budgets up to three.
The second checks reconstructed paths, bounds and stated exact cases for
n from 2 through 6, all nontrivial k and both budgets from zero through
four. The third checks the repeated word and all shorter lengths against
the consecutive contract by propagating sets of possible busy sets,
charges and trailing error counts, combining identical possibilities.
It covers n of two or three, every nontrivial k and M and b from zero
through two. These are author checks without independent review.

Before applying either result, induce denials on a known-free test slot
and check what the proposed retry contract actually counts. For example,
a guarantee of one working response in every two attempts *on the same
free slot* can justify paired retries while giving no such guarantee for
alternation. Finite tests can refute a proposed bound. Establishing one
also requires a reason it persists under contention and across restarts.
An expected error rate by itself gives neither hard contract. A useful next
problem is a simultaneous limit on total and consecutive errors, where
the exchange can shift a false reply into an already long run and the
marked construction can overspend total errors.
