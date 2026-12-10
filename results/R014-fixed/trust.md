# How much disagreement between markers breaks the guarantee?

[Original marker model](marker.md) · [Matching bounds](transport.md) · [Targeted checks](trust-audit.md) · [Exact certificates](trust.py)

A marker earns its value by joining information from different procedures. Its name, frequency and apparent association with outcomes can all stay the same when that join fails. At observed strength .8, changing the recorded bit on **.8% of protected records** can exhaust the guarantee even if all other records are authentic. The decision can also fail through selective recording on the ordinary side. Checking past announcements alone need not catch that failure.

## What survives manipulation

Keep the fictional [marker experiment](marker.md), including the fees, fresh permission, exact historical margins, ordinary planning curve, learning problem and error criterion $0<\alpha<1/2$. Apply the marker tables and the rate continuity assumption to **recorded** bits. W, Y, protected return R, actual ordinary reports, dispositions and the assignment mechanism remain trustworthy. We still protect both groups defined by the actual potential entry report $X_a$. The service does not act on marker records. A gate that reads them needs a separate analysis.

Suppose there is a fixed reference bit T, marked on .10 within either W. The bits used to index the records are now

* $B_A$ on ordinary entry records at $a=2/27$,
* $B_V(q)$ on other ordinary records,
* $B_P$ on protected records, fixed across announcements.

Allow a different version to be generated, or the same bit to be selectively misrecorded. The model limits only the fractions differing from T,

$$
\Pr(B_A\ne T)\le e_A,\qquad
\Pr(B_V(q)\ne T)\le e_V,\qquad
\Pr(B_P\ne T)\le e_P .
$$

Each bound is in **whole population mass on its potential procedure**, before multiplication by assignment probability. The V bound is uniform for each relevant q. Disagreement can depend arbitrarily on outcomes and group, within a fixed law of potential records. Cases are independent and there is no other clue to the pairing. In this chapter the budgets are external premises. The [audit](trust-audit.md) changes the information available.

T can be a maintained pre-assignment record. If one trusts the entry recording process itself, one can take $T=B_A$ and set $e_A=0$. No accurate interpretation of T as a need or trait is required for matching. A common systematic coding error can be harmless if the same field genuinely indexes all three tables. Conversely, success at predicting the protected outcome within its own records cannot establish a common field.

## Sharp path thresholds

Uniformly valid learning with reliable reach on the planning law is possible **exactly** under the indicated strict inequality.

| Observed strength | Restrictions | Criterion |
| --- | --- | --- |
| .8 | All three discrepancies allowed | $.35(e_A+e_P)+.20 e_V<.0028$ |
| 1 | Ordinary bit authenticated away from entry, $e_V=0$ | $e_A+e_P<401/17500$ |

At strength .8 this gives .014 as the boundary if only ordinary records away from entry are suspect. The protected-only or entry-only boundary is .008. At strength 1 the second row allows about .02291. These are worst-case statements for the specified evidence. Large benign disagreements may leave the service good. Nothing here bounds a party that can also alter the trusted outcome or enforcement records.

### A general correction to a matching certificate

Use any feasible [prices](transport.md#prices-that-anyone-can-check) within each recorded WB stratum for one original group. Write $t_b,u_b,v_b$ for the group price, row discounts and column discounts at bit b, suppressing W. The same prices are feasible in the strata indexed by the **reference** bit because the gain matrix is unchanged.

Within each W, reassignment to T moves equal masses of records in each direction since T and every recorded bit have the same frequency there. For entry, swapping mass d of group members with mass d of others can reduce the group contribution by at most $d|t_0-t_1|$. For ordinary outcomes the corresponding upper penalty is

$$
d\left(\max_i(u_{0i}-u_{1i})-\min_i(u_{0i}-u_{1i})\right).
$$

Use the analogous range for protected columns. Indeed only the difference between the two discounts for a record matters. Pair each move in one direction with a move back. The two together consume $2d$ of discrepancy. These calculations are for **total contribution**. Sum over W, or use the largest multiplier across W on each budget divided by two. Then divide by the original group's probability. Here that probability is .5, canceling the factor two. No independence or random noise is used.

For general finite tables one can instead compute a sharp bound by linear programming. Introduce flows moving records from the reported stratum to reference strata within W, separately for the entry label, ordinary row and protected column. Conserve each reported cell, constrain destination sizes, and cap total off-diagonal mass in each table. Use the resulting group, row and column margins as variables in [partial matching](transport.md#match-only-the-group). Minimize the same gain. At one ordinary announcement distinct from entry this is exact when no other restrictions link the releases. Every true world induces feasible flows. Conversely realize the reference-stratified matching and draw each recorded stratum conditional on reference stratum and the corresponding field using those flows. Residual detail such as current report on returns can be drawn in its recorded proportions. Extra measurements or restrictions on movement across announcements may reduce this set.

### Why the strict inequalities suffice along the entire path

At $s=.20$ the clean conditional minima are .0028 and .00802. At strength .8 an optimal certificate for group zero has the following differences, unmarked minus marked. Rows mean implement 0, implement 1, return. Columns mean majority reference with execution, minority with execution, minority with protected return.

| W | Group price difference | Row differences | Column differences |
| --- | ---: | --- | --- |
| 0 | .05 | $(-.15,.05,.05)$ | $(0,.20,.20)$ |
| 1 | .35 | $(.15,0,0)$ | $(0,.15,.35)$ |

Hence the first criterion pays exactly the indicated penalties at s. Strength 1 gives the same entry and protected multipliers. Complementing W and the plan labels handles the other group.

For the continuum, [trust.py](trust.py) checks the extreme budget allocations at equality, one source at a time. On either linear piece of the planning curve, interpolate feasible prices at interval endpoints as in the [original proof](marker.md#exactly-where-a-zero-occurs). The clean certificate is quadratic. Each discrepancy multiplier above is convex in the prices, so subtract **the chord of the endpoint penalties** for a valid quadratic lower bound. Endpoint checks and a strictly positive middle Bernstein coefficient prove positivity except at s. The script bisects until the checks pass. The same certificates work for convex combinations of budgets by linearity of the penalty in budgets. For strict budgets the bound at s is positive too. We conservatively treat entry as a separate matching for this continuity argument. Actual entry remains justified even ignoring all marker information, as in the original experiment.

For clarity, one can **freeze the resulting piecewise price functions** before learning. At any proposed announcement evaluate the certificate with the actual recorded row masses replaced by their worst values over simultaneous intervals widened using the known rate bound. Charge the same discrepancy penalties. This is safe on the coverage event under every allowed law. The price functions are bounded, so on the planning law the estimates can approach the strictly positive continuous path bound uniformly for small steps and narrow intervals. The [shrinking-batch construction](../R014-implemented/reach.md#a-procedure-that-crosses-every-strictly-positive-path) then reaches the target in finite time on that event. This uses continuity only of the recorded ordinary rates. There is no assumption that the table indexed by T can be monitored for free.

### Why even equality can block the path

Here are the changes **from recorded to reference strata** giving zero at s. Hold all recorded margins fixed. Each exchange moves the stated mass each way in one W, so the discrepancy is twice that mass.

* **Entry only.** At W=1 move original group zero members from unmarked to marked, exchanging other members.
* **Protected only.** At W=1 move minority returns from marked to unmarked, exchanging majority executions.
* **Ordinary only, strength .8.** At W=0 move implementations of plan zero from unmarked to marked, exchanging returns. Even returns with report zero alone suffice.

Use mass .004 for the first two changes at strength .8, $401/35000$ at strength 1. Use .007 for the ordinary change. With the changed group sizes or capacities, the exact solver constructs a feasible matching of gain zero in every case and verifies it against feasible prices. Apply the reverse flows to record the original tables. At entry draw actual implementation conditional on the recorded entry bit, W and the entry report to fit its planning rate. The reference bit's association with these fields is left free. This distinction is essential if entry recording itself is challenged.

Mixtures of these complete witnesses give every point on the critical budget face. Mixing them with honest worst pairings gives equality in the corrected minimum at s all the way from zero discrepancy to that face. Larger budgets admit a critical allocation.

Keep the resulting population of original memberships, reference bits and protected records. Before s realize the ordinary planning tables, using the entry record at a and truthful bits T elsewhere, with conditional draws for report and execution. From s onward freeze the ordinary records and responses of s. Recorded rates satisfy the bound. The group's protected gain stays strictly positive by the original total handback bound, so its mixture gain is negative for every larger q. Without any linkage checks the entire pre-crossing observation law agrees with the planning law. The [first crossing argument](../R014-implemented/reach.md#why-jumping-cannot-evade-a-barrier) excludes reliable reach.

**A limit on retrospective checking.** In the ordinary-only construction even disclosing T jointly with every observed record before s can look perfect. Compare with a truthful planning world having exactly those pre-crossing records. The disagreement first appears at s, with no change in any separate recorded margin there. A check after trying the new announcement comes too late for the protected floor. Justifying a forward bound needs something like a common independently enforced pre-assignment record or a supported restriction on how discrepancy itself can change. Estimating the apparent rates more precisely cannot supply it.

## Replay and next check

Run `python -I -B trust.py` here alongside `marker.py` and `transport.py` with Python 3.10+ and its standard library. The author check on CPython 3.12.2 used four certified intervals at .8 and three at 1. It returned protected or entry boundaries $1/125$ and $401/17500$, and ordinary boundary $7/500$ at .8. The same script checks the [targeted repair](trust-audit.md). These are fictional results by Codex via GromCaptain. No independent review is implied.

The next question for a concrete system is who can verify that the reference copy existed before assignment, that the comparison covers the same person, and that the comparison itself cannot be selectively suppressed. A signed record of a false or mismatched bit alone would not meet these premises.
