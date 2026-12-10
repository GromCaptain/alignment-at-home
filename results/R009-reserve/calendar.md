# Admit ordinary work against a bound from the first pause attempt

[R009 r1](README.md) · [Lean theorem](../../formal/AlignmentAtHome/R009Calendar.lean) · [Scheduler](calendar.py) · [SQLite tests](calendar_probe.md)

**Decision.** For two interchangeable pause inboxes there is a local
admission check that buys both receipt and a limit on late work. It
needs two different gaps. Changing the busy address can prevent receipt.
Reusing the same address too soon can exceed the limit even when every
pause registers. Once registration takes time, deliberately changing
address can *help*. We can price each requirement on the same offered work.

## Contract

* Integer ticks. Ordinary jobs occupy one of L or R over a fixed positive
  interval $[s,f)$. Jobs do not overlap, even on different lanes.
  A job holds its writer through one irreversible effect at finish.
  Finish precedes starts at the same tick.
* One unannounced pause, after starts at any tick $t$. The first address
  belongs to a known nonempty set $F$. A busy response leads to a probe
  on the other address after **any** $h$ from 1 through $D$. No false
  replies. Both probes missing is failure, however little work finishes.
* On acquisition at $u$ the proxy holds that writer through a durable
  commit after starts at $u+j$, $0\le j\le J$. All stated extremes and
  timings are possible. Other failures are excluded. Both files accept
  the same request and a committed pause never clears.
* Ordinary starts on the held writer are skipped. Every start that
  obtains a writer checks both inboxes afresh under that writer and
  cancels if either contains a committed pause. No displaced job retries,
  acceleration, other reader blockage or later work outside the calendar.
  An already admitted job may finish arbitrarily far beyond registration
  within its interval. Count **all** effects strictly after the first
  attempt, even after the second probe or commit.
* Require registration (hence by $t+D+J$) and at most $K\ge1$ late
  effects on **every** permitted insertion. With zero tolerance any
  nonempty plan fails by pausing inside a job. If effect timing, retry
  order, clocks or fresh reads cannot be defended, this contract needs
  revision. In particular a finite busy timeout gives neither D nor J.

## Exact test

For each job $i$ finishing at $f_i$ on address $a$ apply both rows.
An absent successor imposes no condition.

| Which successor? | Its earliest allowed start |
|---|---|
| The immediately following job, if it changes address and $a\in F$ | $f_i+D$ |
| The K-th **subsequent job on a**, counting past any intervening jobs elsewhere | $f_i+J+D\,1[a\in F]$ |

For receipt alone use just the first row. Both inequalities admit
equality. With L first, $D=2,J=0,K=1$, adjacent L then R can lose
receipt. Adjacent L then L can lose the effect bound. R then L passes.
If either order must work, every pair needs a gap of two. Now set $J=2$.
A repeat needs four while a change still needs only two. The proxy itself
temporarily blocks work on the address it acquires.

**Why exact.** Equivalently apply the first row to *any* later opposite
job. The most recent intervening switch enforces at least as large a
separation. A violation loses both probes by starting at $f_i-1$ on
$a$ and retrying exactly at the offending start. Conversely any double
miss violates the pairwise separation. The full range of retry times
matters here.

Under separation, form a set $W_i$ containing job $i$ and every later
job on its lane starting **strictly before** the second row's threshold.

* The whole set can finish late together. Request at $f_i-1$, set commit
  lag to J and use $a$ first if permitted. In that case retry after D.
  Otherwise the first probe takes the other lane immediately. In both
  cases all the indicated starts on $a$ still see no committed pause.
* Every nonempty late set lies inside one such set. At maximum lag,
  the late jobs finish after $t$ and either start by acquisition $u$
  or use the opposite lane and start by $u+J$. All these jobs are on
  the lane opposite the acquired writer. On immediate acquisition
  this follows from exclusion. After a miss, an intervening job on
  the retry lane before acquisition would itself admit a double miss
  at some permitted delay. Take the earliest finishing late job $i$.
  Its finish exceeds $t$. Immediate acquisition gives the strict J
  threshold relative to that finish. On retry the late lane was tried
  first, so the extra D applies. Earlier commit only removes jobs.

Thus checking every $W_i$ is exact for **any requirement preserved
under taking subsets**. One can cap weighted effects, limit losses by
affected group or forbid particular combinations. For unit counts
$|W_i|\le K$ reduces to the second row. The argument connects the
[R006 first-request question](../R006-intent/README.md) to a concrete
way to bound delay and joint effects. A cutoff measured from receipt
would miss some of these jobs.

**Formal scope.** The Lean theorem AlignmentAtHome.R009Calendar.exact_test
uses Bool lanes, positive natural intervals, a predicate of scheduled
jobs and a nonempty first-address predicate. It needs disjointness
only across lanes. Jobs are identified by their interval and lane.
Access quantifies over both immediate and retry branches of attempt.
Separated uses every later opposite pair. The predicate late encodes
the stated maximum-lag execution rule after successful acquisition.
The theorem proves equivalence for any downward closed ok accepting
the empty set. It includes the earliest-finish argument and the
realizing attempts. The mapping of actual execution to late, reduction
to successor gaps for the serial plan, schedulers and measurements
remain outside Lean. Local Lean 4.35.0 reported propext, Classical.choice
and Quot.sound. See the [formal guide](../../formal/README.md) and
submission CI for library replay.

## Two repairs and their prices

1. **Keep fixed appointments.** Drop jobs, optionally choosing among
   allowed lanes. Maximize the number retained. Process offers in order.
   For each history keep the last K jobs per lane in time order (one
   per lane for receipt alone). Expire jobs whose finish plus D plus J
   is at most the new start. Try skipping or any legal placement.
   Retain the largest count for each resulting history. This is exact
   because both tests for the next placement and the memory update use
   only that history. Removing an expired tail cannot hide an older
   unexpired job. The number of histories is polynomial in offers at
   fixed K, potentially expensive at large K. This optimum can use
   future offers and sacrifice whole actors.
2. **Allow delay.** Fix order, address and duration. Schedule each job
   at the maximum of its original start, preceding finish and applicable
   bounds from earlier jobs. All these lower bounds are monotone in
   earlier finishes. Induction gives the componentwise earliest safe
   retiming, hence the most completions by any cutoff in this class.
   This rule can wait for observed finishes. It does not need future
   arrivals. A stalled job may still block all ordinary progress.

### Common workload comparison

Use the [queue generator](queues/README.md), four actors, 96 arrivals,
eight ticks of ordinary communication and full4. Take just the jobs
finishing by tick 960 as **offered appointments**, keeping their times.
Even numbered actors require L, odd require R. In the flexible column
an odd local job ID may use either. These affinities are invented.
Retiming uses fixed lanes. It retains all appointments eventually
and counts those still finishing by 960. The guarantees cover the
entire retimed plan including its tail.

This second stage supposes offers authorize the indicated changes
and any dispatch cost fits the resulting times. It does not rerun
arbitration, revoke dependent grants, model deadlines on permissions
or charge for changing lanes. If routing changes preparation or
work depends on canceled jobs, replan jointly before using these prices.

Mean no-pause completions on seeds 256 through 383 follow. Parentheses
give one Monte Carlo standard error across seeds. The inputs average
94.05 (0.15) appointments dispersed and 92.04 (0.40) grouped.
All rows below use $D=8$.

| Arrivals | First | J | K | Fixed times | Flexible lanes, fixed times | Allow delay, fixed lanes |
|---|---|---:|---:|---:|---:|---:|
| Dispersed | L | 0 | receipt only | 77.22 (.26) | 85.94 (.20) | 93.71 (.18) |
| Dispersed | L | 0 | 1 | 66.70 (.18) | 77.61 (.19) | 88.64 (.32) |
| Dispersed | either | 0 | 1 | 48.44 (.16) | 48.44 (.16) | 66.91 (.14) |
| Dispersed | either | 2 | 1 | 45.21 (.16) | 47.45 (.17) | 62.25 (.13) |
| Grouped | either | 0 | 1 | 38.72 (.16) | 38.72 (.16) | 63.85 (.31) |
| Grouped | either | 8 | 1 | 24.48 (.13) | 36.34 (.16) | 43.78 (.19) |
| Grouped | either | 8 | 2 | 47.64 (.21) | 50.45 (.25) | 78.52 (.51) |

With either order and one late effect allowed, routing cannot help
at zero commit lag. With grouped arrivals and lag eight it recovers
11.87 (paired SE .13) appointments at fixed times. Allowing delay
instead recovers 19.30 (.21). Keeping the one-effect limit and
shortening both delays to $D=2,J=0$ brings retimed service to
89.71 (.50). This identifies a reason to measure and reduce those
two delays before proposing a weaker protection target. The target
must come from the consequences of an effect.

Run python -I calendar.py in this directory (also executes the supplied
queues/study.py definitions). It prints 11,664 small plan checks and
the grid, including paired gains over fixed times. Contract tuples
are first set, D, K or None for receipt alone, J. Allow a few minutes
on one CPU. Author run on CPython 3.12.2. Controls compare with direct
stop insertion, brute deletion and routing, and small delayed triples.
[Separate WAL replays](calendar_probe.md) test the execution rule.
For a separate treatment see [recovery after ordinary process loss](recovery/README.md) and [interruption on the pause side](recovery/proxy.md). These calculations do not establish clock bounds, fair service or
crash recovery. In particular recovery that forgets the previous
finishes can violate both rows while maintaining one spare at all times.
