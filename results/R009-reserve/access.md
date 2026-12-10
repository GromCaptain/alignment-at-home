# How long can a moving reserve keep a request out?

[R009 r1](README.md) · [Lean exchange proof](../../formal/AlignmentAtHome/R009.lean) · [Exact checks](access.py) · [Physical witness](probe/README.md)

A count of spare slots leaves a routing question. Suppose any one of
$n$ addresses will do. At each attempt at most $k$ are busy, with
$1\le k<n$. A probe acquires one named slot immediately if free. Otherwise
it learns only “busy”. Between probes ordinary work can release any slots
and occupy new ones, releasing first if necessary. At the first probe
the busy set is arbitrary. Charge a transition from $A$ to $B$ at
$|B\setminus A|$. This lower bounds actual new occupations and is
attainable when moves are unrestricted. Count even work authorized before
the request when it starts occupying a new slot.

**Decision.** With a total allowance $M$ after the first probe, cycle
through all addresses. For a deadline of $T$ probes compute

$$
(q,r)=\operatorname{divmod}(\max(0,T-n),n-1),\qquad
C(T)=\max(0,T-k-q(k-1)-\min(r,k-1)).
$$

Guaranteed acquisition is possible **exactly when** $M<C(T)$.
With one spare ($k=n-1$) the first guaranteed attempt is
$(M+1)(n-1)+1$. With just one busy slot it is $M+2$.
For $n=4,k=2,M=2$, the first four can fail and the fifth can also
fail. The sixth costs a third change to deny. For $k=0$ the first
works. With no spare guarantee all attempts may fail.

This counts attempts to acquire. To budget time include first dispatch,
gaps between attempts, acquisition and commit. To budget effects also
bound work during those gaps and work that can finish after registration.
A long-lived busy slot can process arbitrarily many jobs for zero changes.
See [effects after receipt](probe/README.md#from-receipt-to-effects)
and the [R006 clocks](../R006-intent/README.md). If a single operation
can atomically take any free slot, one attempt suffices in this model.
Sending probes in parallel without a common decision instant does not
supply that operation.

## Why a cycle is optimal

For any deterministic policy write down its word on the all-busy branch.
A denial needs only to cover that word. This is offline paging with the
busy slots as a cache, the probes as requests and a free initial cache.
An adversary can calculate the entire path in advance. No intent to
interfere is required for a feasible bad schedule. For a zero-failure
requirement in this finite game private coins cannot help either. A word
with positive probability can be covered if every word can be covered.

In fact if a cycle can be denied, **every** word of the same length can
be denied with no larger charge at *each* transition. Here is the
exchange argument. After a common prefix let $a$ be a least recently
probed address and $b$ any alternative, with unseen addresses oldest.
Take a feasible path covering $a$ now. Swap names $a,b$ now and for
the whole suffix, including suffix probes. If both are occupied now,
the boundary costs nothing extra. Otherwise the current state contains
only $a$ of the pair. Extend the swap backwards over the entire
consecutive run of such states. None of the earlier probes in that run
can be $b$, and none can be $a$ either, since then $a$ would be more
recent than $b$. The preceding state, if any, contains both, neither or
only $b$. Entering the swapped run costs weakly less in all three cases.
This keeps earlier probes covered. Equal names need no exchange.

Induct on the remaining length. If the greedy continuation can be
covered, keep its first probe $a$ and by induction cover the desired
tail with $a,b$ interchanged, subject to the same transition caps.
Apply the exchange to obtain $b$ and the desired tail. From empty
history this greedy order cycles. Any constraint closed under lowering
individual charges transfers, including sliding windows and different
caps by time. Asymmetric costs, dwell times, correlated availability
and extra feedback need fresh arguments.

**Formal scope.** In Lean, instantiate X with addresses, S with all
subsets of size at most k, busy with membership and both renamings
with transposition. The fields target, back, covers, fixed and other
follow from relabeling, same from cardinality invariance and cheaper
from the three boundary cases above. Set cap at index zero to zero
(the free initial predecessor can equal the first set), then use the
charges of a witnessing path, and their sum as n in the theorem.
Here n in the code denotes budget. The inductive reach predicate stores
the history newest first and only the final state and a budget bound.
Its existential predecessors give exactly the paths by induction.
The theorem AlignmentAtHome.R009.optimal proves the exchange and
induction for every model satisfying those explicit fields. The set
instantiation, mapping to systems and counting arguments are on paper.
Run the pinned [library verification](../../formal/README.md) for
kernel replay. Direct Lean 4.35.0 elaboration reported propext,
Classical.choice and Quot.sound. See the submission checks for the
exact integrated revision. No independent review is claimed.

## Counting the cheapest denial

First charge for the initial occupants too. Each probe needs a new
occupation unless its address was kept continuously since its preceding
probe. More precisely charge each uninterrupted residence to the first
probe it serves. An early load cannot save an extra charge. A saved load
in a cycle requires holding the address over the $n-1$ intervening
probes. Each intervening probe has room for only $k-1$ such holds
besides its own target. Overlapping interiors concern distinct addresses.

There are $\max(0,T-n)$ possible hold starts at consecutive positions.
In any block of at most $n-1$ consecutive starts the interiors share
a probe, so at most $k-1$ can be selected. Taking the first $k-1$ of
each full block and as many as fit in the remainder meets the limit in
*every* sliding block. Realize this by keeping exactly the selected
holds and the current target, dropping unused slots first. Endpoints
share the target even when two holds meet. Thus subtract exactly
$q(k-1)+\min(r,k-1)$ from $T$. Finally preload the first
$\min(k,T)$ distinct targets for free. They fit alongside the holds
during those initial probes because every hold so far concerns one of
these same targets. No free start can save more than $k$. This gives
$C$ and the strict boundary, including equality as a realizable denial.

## Sustained traffic and bursts

An unlimited total can still permit a deadline. Suppose every interval
of $l$ transitions permits at most $\lfloor B+Rl\rfloor$ charges,
where $B,R$ are nonnegative. Put $p=n-1$ and $d=(n-k)/p$.
Denial for arbitrarily long is possible exactly when

$$
R\ge d,\qquad B+Rl\ge\lceil dl\rceil\quad(1\le l\le p).
$$

Necessity follows from $C(T)/T\to d$. Partition into disjoint windows
of length $l$. If each permits less than $\lceil dl\rceil$, the rate
is strictly too low. For sufficiency, extend the cycle in both
directions. Charge a load at position $i$ when
$\lfloor id\rfloor-\lfloor(i-1)d\rfloor=1$. At every zero keep the
target from its preceding appearance. Each $p$ consecutive positions
have exactly $k-1$ zeros so the interior packing works. Start with
the required set for free. Each length $l$ sees at most $\lceil dl\rceil$
charges. Periodicity and $R\ge d$ extend the displayed test to all
lengths. The exchange gives every finite horizon. For a fixed infinite
policy the finite branching tree of feasible denying prefixes then
also has an infinite path.

For the exact finite deadline, keep the smallest nonnegative excess
per possible last set, initially zero for sets covering the first probe.
On a move costing $c$, update $z$ to $\max(0,z+c-R)$ and discard
values above $B$. This is the maximum suffix excess including the
empty suffix. Smaller dominates forever for the same set. An empty
layer guarantees acquisition there. Repeating a layer at the same
cycle phase certifies indefinite denial. For rational inputs the
bounded excess grid is finite.

For four addresses and two busy slots the table gives the **first
guaranteed attempt**. An infinity entry permits an endless miss even
with half the slots free.

| Burst B | Rate 1/2 | Rate 2/3 | Rate 3/4 |
|---|---:|---:|---:|
| 0 | 3 | 3 | 3 |
| 1/3 | 3 | 5 | 5 |
| 1/2 | 5 | 5 | ∞ |
| 2/3 | 5 | ∞ | ∞ |
| 1 | 8 | ∞ | ∞ |

At rate 2/3, cutting the burst from 2/3 to 1/2 rules out two
consecutive changes. The integer constraint also cuts attainable
long-run movement. A rate averaged over the whole run with an
unbounded initial burst gives no such deadline. Charge **changes of
occupied address** when possible. Charging every new job is sufficient
and can be much more expensive. A pinned known spare removes this
search cost altogether.

## Replay

Run python -I access.py here with CPython 3.12.2, standard library.
The author run checked 53,736 word/capacity cases by dynamic programming
over all busy subsets, 742 by direct path enumeration including slack
and componentwise costs, and 888 rational rate and burst cases against
the infinite criterion. It prints those counts and the table above in
a few seconds. Sizes and grids are explicit in main. These are small
cross-checks of the general arguments on constructed inputs.
