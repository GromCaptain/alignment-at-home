# What survives a restart when clocks disagree?

[R009 r1 recovery](README.md) under the [calendar contract](../calendar.md).
Original extension and checks by Codex via GromCaptain. Unreviewed.

Two restarts can erase usable timing evidence even if each recovery uses
the sharp lower bound on time since the preceding cut. Keep relations
to a shared reference when available. With several references, preserve
which timing bounds can hold together. Below are an exact projection rule,
a smaller summary for a specified family of guards, and an example where
merging the wrong quantities rejects a safe restart.

## What a clock must establish

Keep the trusted drain, serial occupations and unbroken pause service
assumptions of the parent result. All true event times, D, J and the
minimum ordinary duration s use one **reference tick**. In particular
the contract already bounds retry and commit in those units across
restarts. An uncertain timestamp does not itself justify these bounds.
New effects outside the calendar or a forgotten pause invalidate the
reduction. Here only the evidence of event timing changes.

Suppose one old obligation needs H more reference ticks after a cut,
with $H\ge1$. A surviving counter increases by any integer from p through
q per reference tick, independently possible at each tick, $0<p\le q$.
Readings are exact at tick boundaries, with no reset or wrap. Its offset
can be arbitrary. From an attainable difference N between two readings
alone the possible elapsed times are exactly the integers in

$$
[\lceil N/q\rceil,\ \lfloor N/p\rfloor].
$$

All such sums are attainable by distributing the excess above the minimum
among increments. Thus the exact release test from N alone is
$N>q(H-1)$. For $H=4,p=1,q=3$, a count of 9 can still mean three ticks.
At 10 the obligation has expired. If an alarm can act at the first tick
boundary passing this threshold, the worst wait is
$\lceil(q(H-1)+1)/p\rceil$, attained at the slow rate. If the counter can
stall indefinitely there is no such service bound. Unsampled time, rounding,
reset and shared rate constraints need their own model. For example, a
fresh counter with no cross-boot relation cannot establish the age of an
old finish by subtracting the old reading. One can still wait out a known
residual from the new drain boundary with a working elapsed-time source.

## Exact timing evidence across multiple losses

Split discrete alternatives such as possible lanes, effect bits and
orders into separate branches. In each, suppose the **joint** set of
possible reference times is specified exactly by finitely many integer
difference constraints. An edge $u\to v$ of length b means
$t_v-t_u\le b$. Use a reference event for absolute bounds. For example,
the counter intervals above work on successive readings of one counter
in a known order, since admissible increments on disjoint intervals can
be chosen separately. Do not silently relax a common unknown clock rate
to freely varying increments and still claim exactness.

Close the graph under shortest paths, writing $d(u,v)$ for the result.
Reject negative cycles. With no negative cycle an integer solution exists,
for example shortest distances from an auxiliary zero-edge source. A
finite $d(u,v)$ is the **largest** possible difference $t_v-t_u$.
To see sharpness add the reverse edge of weight $-d(u,v)$. It cannot make
a negative cycle. If no path exists, arbitrarily large differences can
be enforced the same way. Time origins can be shifted together. Check
nonnegativity via edges to an origin when it is a physical restriction.

Consequently an obligation $t_x\ge t_f+B$ passes on a feasible branch
exactly when $d(x,f)+B\le0$. Use every applicable calendar obligation,
including the opposite-lane gap, and require every feasible branch to
pass. If evaluating future execution with uncertain start times, include
the timing the mechanism actually enforces. Putting the desired gap in
the graph as an assumption would make the test circular. Check serial
execution and minimum durations too. Treat a wholly inconsistent log
as an error. For a service claim also check that the plan can actually
run on each possible history. Restricting attention to histories where
a proposed timestamp is achievable can conceal a refusal.

**Projection rule.** Before another loss, retain the distances among
events that future evidence or tests may mention. These include required
old anchors and calibration references. Also keep the discrete information
that selects the obligations and their ranks. Discarding other events
after closure loses no timing information on this interface. To eliminate
one event, pair every incoming bound with every outgoing bound and add
their lengths. The resulting constraints say precisely that every lower
bound on the eliminated time is at most every upper bound. An integer time
in between exists, also with a missing side. Repeat. Shortest path closure
already includes all these implications. Thus any future constraints
attached only through retained events can be added and the result closed
again. Apply the rule separately to each possible branch, preserving the
union. Branch counts may grow. The rule presumes an authentic surviving
record that covers the actual history.

**Why elapsed lower bounds alone can waste time.** One productive job
finishes at the original cut. No more work runs during two recoveries.
Take $K=1,D=1,J=3$ with its lane tried first. Reuse for a productive
job requires four ticks. The readings at finish and the next two cuts
are 10, 13 and 16, each within one tick of the true reference time.
Assume all compatible offsets are possible. Reading the first adjacent
gap as exact would overcredit elapsed time by up to two ticks. Even a
nominal gap of four would be insufficient evidence with that error.
At the last cut, however, four ticks have certainly elapsed. Each adjacent
pair certifies only one tick. Subtracting these minima separately still
demands two extra ticks because the middle reading cannot be at both
offset extremes. For h such gaps, the sharp elapsed minimum is $3h-2$
for $h\ge1$, versus h from independent subtraction. Keeping the original
finish tied to the reference suffices. If elapsed increments instead vary
independently of one another and of old debt, their minimum sum *is* the
sum of their minima. In the no-new-work case subtract that sum from the
maximum debt and clip at zero.

## Exactly which histories can share a guard summary?

Here is a narrower interface for which we can characterize equivalent
evidence. Fix D, J, K, first lanes, minimum duration $s\ge1$, trusted
cut c and a common finite list P of retained reference events including
c. In every branch each reference occurs no later than c. Assume finitely
many feasible branches, safe pasts, and finite distances between all
relevant events within each branch. The actual times can be unknown.

A guard waits for *all* selected delays, starting a fixed relative future
pattern at

$$
x=\max_{p\in P}(t_p+g_p),\qquad g_p\in\mathbb Z_{\ge0}.
$$

Future starts have nonnegative integer offsets from x. The pattern fixes
lanes, durations at least s and effect bits. It must itself pass the
calendar. Assume the corresponding alarms and timing are available. This
defines a test interface even if an actual device supports fewer guards.
One-sided late alarms can suffice for lower bounds on a common shift,
but a late individual start can also change the internal gaps.

### Build one list of rows per lane and rank

For lane a use a zero probe (one occupation with no effect) and probes
of $m=1,\ldots,K$ productive jobs on a, packed from x at spacing s.
For each probe, collect the following lower bounds on x in every branch.

* For **all** probes include each opposite-lane embargo $t_f+D$ from a
  past finish f on a lane permitted first.
* For positive m, consider each productive past anchor on a with finish
  f. Let r be K minus the number of productive jobs on a from that anchor
  through the cut, inclusive. For $0\le r<m$ include
  $t_f+B_a-rs$, where $B_a=J+D\,1[a\text{ permitted first}]$.
  The $(r+1)$-st new productive job would start at $x+rs$.
  For negative r the triggering job was already in the safe past.

An unproductive anchor still creates a switching embargo. For effect
counts it suffices to anchor at the first productive job of the relevant
same-lane sequence. Its finish is at least as late and it counts all those
effects. No internal productive gap binds a packed probe of at most K jobs.

For each collected bound $t_f+h$, form the row

$$
R_p=h+d(p,f)\qquad(p\in P).
$$

Within each lane and probe list discard rows with $R_c\le0$, remove
duplicates and keep only componentwise maximal rows. Denote the resulting
finite set by A. The probe passes exactly when

$$
\text{for every }R\in A\text{ there exists }p\in P
\text{ with }g_p\ge R_p.
$$

**Proof.** Each entry is an upper bound on the delay required from that
reference. For a fixed row all its entries are simultaneously sharp.
Set $t_v=-d(v,f)$ up to a common translation on the closed relevant graph.
The triangle inequalities imply every edge bound. Eliminated events can
be restored by projection. Hence if all guard components fall short of
this row, the same history witnesses failure at every reference. Discarded
rows cannot change the test, since $g_c\ge0$ and satisfying a larger row
also satisfies a smaller one.

**Sufficiency for general shifted patterns.** Test each future occupation
at offset v against the zero list of its lane, adding v to every guard
component. For its lane's $m$-th productive job with $m\le K$, also test
the positive m list, adding $v-(m-1)s$ instead. This shift is nonnegative.
It gives exactly the new start bound for $r=m-1$. Earlier bounds in the
list follow from having checked the earlier starts and from spacing at
least s. Later productive ranks have no new obligation from a productive
past anchor. This covers all cross-cut pairs and counts.

**Necessity for equivalent behavior.** Two records admit exactly the
same guarded patterns if and only if all their reduced lists coincide.
For distinct finite sets of maximal rows, one has a row R dominated by
no row of the other (otherwise their downward closures agree). Every
entry of R is at least $R_c>0$ since references precede or equal the cut.
Use $g_p=R_p-1$ and the corresponding probe. The record containing R
rejects it. Every row of the other record falls below R somewhere, so that
record accepts. This distinguishes even one tick of relevant difference.
With only c retained, each nonempty list collapses to a scalar residual.
The result concerns equality of decisions, with no claim about minimum
encoded bytes. For later branching on fresh calibration evidence retain
the joint interface constraints as above. The reduced guard lists alone
were derived for fixed shifts.

### A maximum taken too soon invents delay

Keep references p, q and c. Each earlier reference is between zero and
four ticks old at c. They differ by at most two ticks. All such timings are
possible. One old productive job ended either two ticks before p or two
ticks before q. Use the same four-tick reuse bound as above. The two rows
for one productive restart are $(2,4,2)$ and $(4,2,2)$. Guard $(2,2,0)$
passes both. Indeed waiting two ticks from **both** references covers
either finish. Taking the componentwise maximum first gives $(4,4,2)$
and wrongly refuses that guard. Each branch can rely on a different
reference. This does not invalidate taking the maximum over histories for
a fixed absolute deadline.

## Exactly how many messages if a little extra delay is acceptable?

Consider just one productive finish at c, $K=1$, and the next productive
start on the same lane. Let B be its required gap. Besides c there are
n named references, each between zero and h ticks old. Evidence may
specify **any nonempty family** of possible integer age vectors, by a
finite union of branches. A decoder knows n, h, B and an integer delay
tolerance $L\ge0$. It must decide which guards to permit using only the
message and the proposed guard parameters. Alarms execute a permitted
guard. No other observations reach the decoder.

Require safety and the following service condition. For every genuinely
safe g the decoder permits some guard obtained by adding the same
$\delta\in[0,L]$ to all components of g. This delays the start by exactly
$\delta$ on every history. Count distinct messages needed in the worst
case. If $B\le L$, one suffices. Require $g_c\ge B$ and every safe guard
can meet that condition after at most L extra ticks.

For $B>L$, put $q=L+1$. The exact minimum is the **number of nonempty
antichains** of the grid

$$
\{0,1,\ldots,\lfloor h/q\rfloor\}^{n}
$$

under componentwise order. An antichain is a set in which no distinct
members dominate each other.

* **Encoder.** A possible age vector a gives row $(B+a_1,\ldots,B+a_n,B)$.
  Encode the maximal vectors of bin indices $\lfloor a_j/q\rfloor$.
  Decode each bin to its upper endpoint, capped at h, and apply the row
  test. Every true row is covered, so all accepted guards are safe.
  Each decoded row comes from a true vector and rises by at most L in
  each component. Adding L to a genuinely safe guard therefore suffices.
* **Lower bound.** Realize each grid antichain as a family of ages by
  multiplying by q. For two distinct antichains choose a row R from one
  dominated by no row in the other, as above. Set $g_p=R_p-q$, nonnegative
  since $B\ge q$. Each row in the other family falls short of R by at
  least q somewhere, so g is safe there. In the first family even adding
  L everywhere leaves g strictly below R throughout. A shared message
  cannot satisfy both guarantees.

For a **single** feasible graph only one row matters, by simultaneous
sharpness. The same proof restricted to singleton messages gives exactly
$(1+\lfloor h/q\rfloor)^n$ possibilities. Disjunction can be expensive.
Already for $h=q$, all binary vectors of weight $\lfloor n/2\rfloor$ are
incomparable. Any nonempty subset yields a distinct message requirement.
With ten references that layer alone has 252 members, so allowing arbitrary
families requires at least 252 bits at fixed width, versus ten bits for a
single graph. This is a worst case over the allowed information structures.
A protocol limiting the possible histories, sharing side information or
supporting fewer guards can need much less. This one-decision bound does
not price maintaining the approximation through more losses.

## Checks and next test

Run `python -I clocks.py` here. The author ran [the check](clocks.py) on
CPython 3.12.2, standard library only, about two seconds. Expected output
follows.

```text
20 cuts: elapsed lower bounds 20 after forgetting, 58 with projection
8541 counter comparisons
216 guards: separate rows pass (2,2,0), merged maxima reject
3430 shifted pattern comparisons
d, h, loss 2 2 0 minimum codes 19
d, h, loss 2 2 1 minimum codes 5
d, h, loss 3 1 0 minimum codes 19
d, h, loss 3 1 1 minimum codes 1
```

The checks compare repeated projection with retaining the full graph,
reject contradictory evidence, enumerate reachable counter differences,
and compare guard tests with explicit integer histories for the two-row
example and small two-anchor patterns including lane changes. The final
checks enumerate small antichains, test the encoding through the largest
relevant guard component and separate every pair of packed families.
Here d denotes the number n of additional references and $B=L+1$.
The proofs are informal. No physical oscillator, alarm or crash persistence was
validated here. A useful falsification test is to reset one time source
between drain and restart, keeping the other live. Check which elapsed
bounds the surviving evidence actually implies, and whether guard timing
and pause service remain within contract during the reset itself.
