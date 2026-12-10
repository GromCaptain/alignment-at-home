# What if the pause proxy itself restarts?

[Recovery](README.md) · [Scheduled process exits](proxy_probe.md) · [Checker](proxy.py) · [Lean reduction](../../../formal/AlignmentAtHome/R009Calendar.lean)

A durable pending request can survive loss between a busy reply and
recording which address to try next. The pending bit alone cannot say
whether the previous probe encountered a busy writer or acquired a free
one and then lost the uncommitted write. Trying only the other address
can miss. For instance let R stay busy throughout while an acquisition
on L rolls back. The [fixture](proxy_probe.md) also tests a missed retry
after a genuine busy reply and delayed recovery. **Restart the whole pair** when uncertain,
provided there is enough budget from the original intent. The extra
time changes which ordinary schedules are acceptable.

## What must survive

Keep the [calendar ordering](../calendar.md#contract). Start counting at
intent tick t after ordinary starts. Suppose a private pending record
survives or an equivalent source resubmits. A committed pause at either
address is permanent and suffices. A replacement can check both afresh.
Exclude old proxies and lingering holds before retry. Include finding
intent, replay, drain and any failed rounds in a bound G to the **start**
$v\in[t,t+G]$ of a final uninterrupted pair. This can be the pair that
already registered before loss of its acknowledgement. Its first address
a belongs to F. On busy, try the other after any 1 through D ticks.
Successful acquisition holds that writer through registration after
starts at most J ticks later. A double miss fails. Thus receipt is due
by $t+G+D+J$. There is no assumption that a clock restarts at recovery.

Before the final pair, abandoned proxy attempts can suppress ordinary
starts. Allow **any subset** of the original serial appointments to
remain, each at its original time and lane. No catch-up, duplication,
overrun, delayed side effects or earlier visible pause. Absent intervals
leave no occupancy. Retained intervals can have known weight zero or
one. After acquisition the original visibility and skip rules apply.
All combinations of deletion, timing and order above are in the test
class. This makes the test conservative for a specific implementation
with fewer feasible combinations. It cannot cover a writer held beyond
the bound or another effect path.

A pending journal adds a resource with its own availability obligation.
If every ordinary gate can consult it reliably and promptly, test using
it directly as a stop latch. Here it is private to the proxy. The
[process experiment](proxy_probe.md) imposes G and tests actual recovery
operations. It cannot establish that bound for an operating system.
If intent is lost or remains invisible, no finite effect bound is
possible when indistinguishable no-request prefixes can contain
arbitrarily many productive completions before observation. Long
downtime by itself need not permit many effects.

## Two exact worst cases per possible final start

First enforce the original opposite-lane separation for D. This is
necessary since zero delay and no deletions are allowed. It suffices
for receipt since every remaining opposite pair still respects the gap.
For each v and permitted a, take $t=\max(0,v-G)$ and the full commit
lag J. Write b for the other lane. Test the following two sets of
jobs, always requiring finish **strictly after t**.

| Case | Include on a | Include on b |
|---|---|---|
| Immediate acquisition of a | finishes by v | starts by $v+J$ |
| Retry on b, only if a could be busy at v | starts by $v+D+J$ | finishes by v |

In the first row delete any job covering v on a and keep everything
else. In the second keep everything and retry at the latest time.
Separation means no job on b can be active at v or start through
$v+D$ in that case. These two scenarios attain the sets. Any other
successful insertion has a later or equal intent, shorter or equal
time to commitment within its row, and possibly further deletions.
Its late effects form a subset. Consequently the test is exact for
any downward closed acceptance condition, including the unit count.
For renewal of ordinary work use the resulting stronger test on the
concatenation. The earlier G=0 restart summary alone need not suffice.

**Formal scope.** AlignmentAtHome.R009Calendar.robust_iff proves
equivalence between all subsets, intent times, final starts and retries
on the one hand, and separation plus these two tests on the other.
The immediate predicate explicitly removes covering jobs. The retry
predicate uses the original late rule at full delay. Separation reduces
it to the table. Both use the same maximum-lag execution semantics as
exact_test. The proof covers arbitrary downward closed predicates.
Direct Lean 4.35.0 reported propext and Quot.sound. The physical mapping,
event sweep, pair formula and throughput result are informal.

For finite jobs it suffices to visit zero and the nonnegative values
$s_i,f_i,f_i+G,s_i-J,s_i-D-J$ for each start and finish. These are
all possible change points in v of the integer membership and case
tests. [The checker](proxy.py) evaluates the sets directly in quadratic
time. For sums, one can instead sort endpoints and maintain running
totals and active counts in time of order $N\log N$ for N jobs.

**Deletion can increase exposure.** Let L be first, $G=2,D=1,J=4$.
Schedule R at $[0,1),[1,2),[5,6),[6,7)$ and L at $[2,4)$.
Without deletions at most three effects finish late over all insertions.
For $t=0,v=2$ the retry on R blocks the two final R jobs.
Remove the L job. Immediate acquisition of L leaves R usable through
the delayed registration, so **four** effects finish late. The receipt
still arrives. An earlier failed proxy holding L during the scheduled
start can cause precisely this deletion. Treating recovery as just a
longer initial wait on an otherwise unchanged calendar misses this case.

## Exact spacing for one late effect

Assume every retained ordinary job is productive and $G\ge1$.
For **each ordered pair** of jobs on lanes x then y, require the gap
from the first finish to the second start to be at least the maximum
of the applicable rows.

| When | Required gap |
|---|---:|
| Always | G |
| The opposite of y is permitted first | $G+J$ |
| x is permitted first and y differs | D |
| x is permitted first and y equals x | $D+J$ |

Here is necessity. Retain only the pair and request on the last tick
of the first occupation. A gap below G permits deferring the final
pair until the second job has started, so both count. At a gap of at
least G but below $G+J$, the first job has released by $v=t+G$.
Trying the opposite of y then lets the second job start by registration.
The other rows follow by setting $v=t$, trying x and taking full retry
and registration delays. Equality is safe at each boundary.

For sufficiency suppose two jobs count, taking the earliest late one
on x. The G gap forces the second to start strictly after v. With
immediate acquisition it can only run opposite the chosen writer,
violating the second row. On retry the occupation forcing the miss
is itself late and covers v. No earlier late job can precede it by
the G gap. Thus x was tried first. Separation excludes an opposite
start before retry and the hold excludes it thereafter until commit.
A second late job on x would violate the last row. For $G=0$ use
the original calendar result. In particular one cannot always arrange
immediate acquisition just after the first occupation in that case.

## What service is possible under permanent demand?

Suppose ordinary jobs all last s ticks, may freely choose their lane,
and any mix is useful. Compare limiting no-pause ticks per completion
under the one-effect contract. Name a permitted first lane L. Add s to
each required gap to get minimum **start** separations A (LL), B (RR),
C (LR), E (RL). Then $C+E\ge B$ by substitution.

The optimum is the smallest of pure A, pure B and

$$
\min_{r\ge1}\frac{\max(A,C+E+(r-1)B)}{r+1},
$$

interpreting the limit B as already available. Between consecutive L
starts with r intervening R jobs the numerator is a lower bound. If
r is zero use A. Initial or final runs of R cost B per spacing, losing
only constant boundary terms. Hence even nonperiodic schedules cannot
beat the minimum asymptotically. Repeat L followed by r copies of R,
using minimum adjacent separations and adding any missing time before
the next L. Across L, successive R starts are far enough apart by
$C+E\ge B$. More distant constraints follow from the nearest starts
of each kind. This attains each candidate. On either side of the
crossing the ratio is monotone, so test one, the adjacent positive
integers around the crossing and the pure choices.

For $s=1,D=J=8$ the following are exact. No queue fairness, preparation
cost or proxy downtime frequency enters this saturated comparison.

| G | L first, optimal ticks per job | One optimal period | Either first, optimal ticks per job |
|---:|---:|---|---:|
| 1 | 22/3 | LRR | 10 |
| 2 | 25/3 | LRR | 11 |
| 4 | 9 | LR | 13 |
| 8 | 13 | LR | 17 |

At G=1, fixed L first, alternating at the minimum adjacent gaps would
return to L after 12 ticks, violating the required 17. Slowing simple
alternation costs 17/2 per job. Pinning all work to R costs 10. A second
R job between L starts improves both. With either order and $G\ge D$
both repeat and change need $G+J$. Lane choice then has no timing value
under this contract.

Run python -I proxy.py here, CPython 3.12.2 standard library. The author
run checked 4,056 small cases against enumeration of every deletion and
intent, both retry bounds in the grid, and the pair test where applicable.
It checks the deletion reversal and excludes strict improvement for
6,696 small periodic orders by enumerating potentially better integer
spacings. An initial assertion that A always exceeded or equaled B
failed when G exceeded D with only L first. For example $G=4,D=1,J=2$
gives gaps four and six. The corrected argument includes both pure
choices and needs only the displayed inequality on C and E.

**Next test.** Fix an actual mechanism for surviving intent, fencing
a lost proxy and bounding the start of the final pair. Charge the
intervention path for its own contended resources. Try to violate
the inferred G with one shared outage while the ordinary path can
still commit. If G cannot be justified, test expiring positive work
authority independently of pause delivery.
