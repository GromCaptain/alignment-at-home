# How many messages survive another restart?

[Recovery](README.md) · [Lean lower bound](../../../formal/AlignmentAtHome/R009Restart.lean) · [Exact search](timers.py)

A replacement may get a compact message saying how long to wait.
A code good for one handoff can lose service under repeated loss.
We can count exactly in several regimes. The distinction matters
when asking whether adding slack actually saves persistent state.

## One transfer on a known time axis

Consider only ordinary jobs on a single lane, with no opposite embargo.
All are productive and last at least $s$ ticks. The pause still has both
inboxes. Write $B=J+D\,1[\text{lane allowed first}]$ as in the
[calendar](../calendar.md). At a drained cut $c$, let $x_m$ be the
earliest possible start of future productive job $m$, **minus**
$c+(m-1)s$, for $1\le m\le K$. A decoder receives one message and
must recover these effective delays conservatively to within $L$
integer ticks per coordinate. Equivalently, it must permit only safe
plans and accept each safe plan after some common shift of at most L.
Indeed the packed earliest prefix realizes every minimum, and uniformly
shifting an internally safe plan preserves its internal gaps. For an
arbitrary acceptance rule take its coordinate minima and close under
the [threshold test](README.md). Every true cross-cut constraint is a
lower bound on one start, so this remains conservative.

Exactly the weakly increasing integer vectors in $[0,H]^K$ occur, where

$$
H=\max(0,B-(K-1)s).
$$

The upper bound follows from the spacing of past finishes in the blind
restart calculation. Monotonicity follows by packing. Conversely, for
$H>0$ take K past jobs of duration s with finishes
$c-B+(m-1)s+x_m$ for m from 1 to K, choosing c sufficiently large.
They fit by c and any such prefix is safe. The indicated thresholds
follow directly. For $H=0$ the empty history suffices. Fix the same c
across witnesses. There is no other informative side channel.

Put $q=L+1$. The exact minimum number of messages is

$$
\binom{\lfloor H/q\rfloor+K}{K}.
$$

Round each coordinate to the upper endpoint of its width-q bin,
clipped to H. Count sorted bin vectors by combinations with repetition.
For necessity use all sorted vectors on the grid $0,q,2q,\ldots$.
Any two differ by more than L somewhere, so their permissible decodes
are disjoint. Take the ceiling of the base-two logarithm for fixed bits.

## Repeated idle loss with only relative time

Freeze the ordinary workload during recovery. Each tick the receiver
can replace its message using only that message and knowledge that
**one tick** elapsed. Allow arbitrarily many such transitions. There
is no persistent absolute clock, boot index, outside state or hidden
phase. An arbitrary interval of known length can be handled by iteration.
This tests memory of past obligations before new work. It does not
guarantee processor time to act.

At elapsed time t require sorted nonnegative outputs between
$(x_m-t)_+$ and $(x_m-t)_++L$. Require eventual permanent zero so
old debt cannot keep regenerating. Subtraction is correct because
only c advances and no new jobs enter the summary. Use deterministic
encoding, transition and decoding. Compare two service contracts.

* **Eventual clearance** as above. The upper delay at each read can be
  conservative even on expired coordinates.
* **Timed clearance** additionally requires each coordinate permanently
  zero by $x_m+L$. An outstanding wait must clear even if every restart
  forgets the earlier recommendation. This still permits slack at
  the first read.

For either contract, **K=1 requires exactly H+1 messages**, for any L.
Start at H. Before expiry the same message cannot recur or determinism
would force a positive cycle. Through time H the trajectory therefore
has at least H+1 distinct messages. An exact countdown attains this.
For example H=60 and L=9 need seven messages once and 61 under repeated
idle loss. Rounding a residual back up at every step can get stuck.
Even a very small message may suffice if a trusted absolute deadline
survives elsewhere. That changes the information boundary.

### General bounds

For either contract, for each $0\le l\le H$ a lower bound is

$$
(l+1)\binom{\lfloor(H-l)/(2L+1)\rfloor+K-1}{K-1}.
$$

Start the last coordinate at H. Choose the K−1 gaps below it in sorted
order on a grid of spacing $2L+1$ up to $H-l$. Through time l none
clip. A shared message would put the two true last coordinates within
L, and likewise every earlier pair. Their gaps would then differ by
at most $2L$. So trajectories for different grid vectors stay disjoint.
Each needs at least $l+1$ states by the positive cycle argument.
The one-transfer lower bound applies as well.

An upper bound is

$$
(H+1)\binom{\lfloor H/q\rfloor+K-1}{K-1}.
$$

Keep the last residual exactly, and round each initial gap **down**
to a multiple of q. Decode by subtracting those fixed gaps from the
decreasing last residual, clipping at zero. This overstates each
coordinate by at most L and clears it in time. Together the bounds
give order $(H+1)(1+H/q)^{K-1}$ for fixed K (take l near half of H).
This construction leaves the gaps unchanged during idle recovery.
Blindly quantizing them again after new admissions needs a new argument.

**Lean scope.** In AlignmentAtHome.R009Restart, distinct_times proves
the no-repeat implication even with the weaker assumption of arbitrarily
late zero outputs. packing proves injectivity across trajectory and
time indices given separated gaps, bounded outputs and the common
deterministic transition. Instantiate G with the sorted grid choices,
I with earlier positions, limit with l and error with L. Counting,
realizability, upper bounds and the next results are informal.
Direct Lean 4.35.0 reported propext and Quot.sound for distinct_times,
also Classical.choice for packing. See the [formal guide](../../../formal/README.md)
and submission checks for the exact library replay.

## An exact finite optimization for timed clearance

Select a set of sorted message vectors in $[0,H+L]^K$.

1. Cover each possible x by some y in the set with $x\le y\le x+L$
   componentwise.
2. Whenever y is selected, include its one-tick saturated decrement.
3. Minimize the number selected.

The vectors themselves implement the contract by counting down.
Conversely take any valid machine and ignore unreachable states.
Associate to a state the vector of **times until permanent zero**
under continued idle transitions, counting zero if already permanently
clear. Sorted outputs make these times sorted. The associated vector
decrements exactly. At encoding it covers x by safety and timed
clearance. Its entire future path stays inside the box. Merging
duplicate vectors therefore gives a feasible selection no larger
than the machine. This proves the reduction even if the original
outputs sometimes increased. Eventual clearance alone lacks the
upper bound on those times.

[timers.py](timers.py) performs exhaustive branch and bound. Start
with the gap code and all its descendants. Pick an uncovered input
and try every compatible vector, charging its entire countdown path.
A selected set determines all uncovered inputs. Prune repeats and
sets already as large as the incumbent. This is exponential and meant
for small checks.

## Sharp separation at H = L + 1

Take $H\ge1$ and any $K\ge1$. The exact counts are

| One transfer | Repeated, eventual clearance | Repeated, timed clearance |
|---:|---:|---:|
| $K+1$ | $K+H$ | $1+K+(H-1)\lceil K/H\rceil$ |

For eventual clearance encode coordinates equal to H as H and all
others as $H-1$. There are K high messages with at least one H.
After one tick from any high message use the constant vector $H-1$,
then count down uniformly. Start at that constant vector for inputs
without H. The error stays within slack. For necessity, the K sorted
zero/H inputs ending in H require K distinct high initial states.
Take one nearest to permanent zero along its idle path. It needs at
least H further transitions before permanent zero. Those states through
first permanent clearance are distinct and outside the high initials
by minimality and determinism.

For timed clearance use the reduction. Assign the same K witnesses
to covering vectors. Let $a_j$ count those ending at height j,
$H\le j\le 2H-1$. Witnesses at the same height remain distinct through
the first H heights of descent including the initial one. Where one
true coordinate is zero and another H, the respective covers are at
most $H-1$ and at least H, still distinct after fewer than H decrements.
At each positive height y we therefore need at least
$\max_{y\le j<y+H} a_j$ states, extending counts by zero.
Sum by levels of the counts. For each nonempty set of heights with
$a_j$ at least a given level, expanding each height left by H−1
adds at least H−1 positions to the union (include the positions below
its minimum). Thus the sum is at least $K+(H-1)\max_j a_j$.
Include zero and use $\max_j a_j\ge\lceil K/H\rceil$.

**Matching construction.** Partition the possible positive counts of
trailing H entries, 1 through K, into $\lceil K/H\rceil$ groups of
size at most H. Within a group write $i_0<\cdots<i_{r-1}$. Make one
chain from height $H+r-1$ to zero. A coordinate first included among
the last $i_t$ positions at index t starts at $H+r-1-t$.
A coordinate never included starts at $H-1$. The chains cost at most
the claimed total with shared zero.

For x having $i_l$ trailing H entries, start on that chain at height
$H+l$. Its high positions are covered within slack and all other
decodes are at most $H-1$. Raise the height minimally until the
vector dominates x. The top always suffices. If raised to $H+m$,
some formerly deficient low position now equals its true value,
at least m (even outside positions decode to $H-r+m$ or more).
Any low position now decoding above $H-1$ lies to its right, so
has true value at least m by ordering. It entered at index at least
one and decodes at most $H+m-1$, within slack. High positions stay
within slack throughout.

For x without H use the group containing K, raising minimally from
zero. At heights below H the slack bound is automatic. At height
$H+m$ the formerly deficient position now equals its true value
and is at least $m+1$ since every position entered this chain.
Thus all positions decoding above $H-1$ have true value at least
$m+1$, sufficient even for the maximum decode $H+m$.

For H=2, K=3 and one tick of slack the counts are **4, 5 and 6**.
The distinction is operational. A machine promising eventual
clearance can defer a previously clear coordinate on restart.
A deadline measured from the first cut removes that freedom.

## Checks

Run python -I timers.py here on CPython 3.12.2. The author check
tests the grouped construction on all inputs for H from 1 to 7 and
K from 1 to 11. It prints 48 small exact searches, including the
packing bound and size of the simple gap construction after sharing.
For H=6, K=2 and L=1 the one-cut count is 10, packing gives 8,
exact timed clearance needs 16 and the gap construction uses 19.
These are state counts. They omit storage for authentication, clocks,
implementation and evidence that ordinary work has actually drained.
