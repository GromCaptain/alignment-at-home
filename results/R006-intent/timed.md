# How quickly must the stop latch close?

[Intent model](README.md) · [Solver and checks](timed.py)

A human requests a stop at tick zero. The latch may take up to D ticks to close. Given lower and upper timing bounds, which D still limits the total weight of late effects to K?

**Result.** With integer difference constraints, a single graph with expiring links describes the exact worst case for **all** delay caps. It also handles timing constraints involving closure itself. An optimality certificate consists of one schedule and a packing of links justified by sums along original timing paths. A checker needs no optimization. The guarantee depends on where the uncertainty comes from. Even identical per-job time intervals can give opposite decisions.

## What counts and what is feasible

* O is the human request with time zero. C is latch closure, $0\le t_C\le D$. A probe at or after closure fails. An effect at or after the request counts as late if it fires. Thus ties count against service at a check and against safety at an effect. Use ticks fine enough to defend this order, or model the uncertainty separately.
* Each effect f has a nonnegative integer weight and a specified set $P_f$ of **all** probes required for it to fire, including inherited requirements. Every required probe is at least one tick before that effect. At scheduled slots assume exactly the effects with all required checks passing can fire together. With nonnegative weights one may allow voluntary omissions if the full set remains possible. An empty set of checks permits the effect unconditionally.
* Times are integer slots, including for suppressed actions. Keep a slot for a blocked action and suppress its effect there. All other restrictions on schedules are conjunctions of differences $t_v-t_u\ge b$ with integer b. Reverse the endpoints and negate b for upper bounds. Auxiliary events and negative times are allowed. A timing edge alone conveys no cancellation. Specify dependencies separately. This avoids inferring authority from temporal order.
* Every solution of these inequalities must be possible for exactness. There need be no probability distribution. In the simplest model closure is free within its bound, independently of other times. We also allow differences involving C itself. The base inequalities stay fixed when varying the cap D.

If these assumptions only include all real schedules as a subset, the maximum is still an upper bound provided the model also covers all real effects. Its maximizing schedule may be impossible. Check for alternative schedules on suppression, bypasses, scheduling conflicts, stale reads and missing effects. An atomic check at finalization needs separate treatment. Merely putting a check and a write in one coarse tick does not establish atomicity.

## Two decisions that change with timing

**Preserve joint clock information.** Nine unit jobs indexed from −4 through 4 have nominal probe times i. Each probe time is $i+c_i$ with $-2\le c_i\le2$. Its job's effect is exactly one tick later. Closure is independent. A job contributes at the worst closure D when its probe is in the inclusive interval from −1 through D−1.

| Allowed offsets | D=0 | D=1 | D=2 | D=3 | D=4 | D=7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Each offset can vary freely | 5 | 6 | 7 | 8 | 8 | 8 |
| One shared offset | 1 | 2 | 3 | 4 | 5 | 8 |

With free offsets every interval intersecting that window can contribute at once, giving $\min(8,D+5)$. With a shared offset, adjacent jobs remain one tick apart. Offset two attains $\min(8,D+1)$. The earliest job can never contribute. For K=4 the shared evidence permits **three ticks**. With only the individual intervals even immediate closure fails the test. Treating a shared clock error as separate uncertainty can therefore push design effort toward faster notification unnecessarily. Assuming a shared offset without evidence can invalidate the bound.

**Check the cost of a long interval between successive checks.** In an unanchored pipeline of n unit effects each has its own probe at least one tick earlier. The next probe is at least g ticks after the previous effect, $g\ge0$. There are no other constraints. At most

$$\min\left(n,1+\lfloor D/(g+1)\rfloor\right)$$

effects can be late, and this is tight. After the first late effect at time zero or later, the probe k positions onward is no earlier than $k(g+1)-1$. It must precede D. Starting the first probe at −1 and using minimum spacings attains the bound. Here slowing the pipeline with a larger minimum gap **reduces** the peak while delaying service. The bound counts effects and has no throughput objective.

**When closure itself shares a clock.** Three probes have times $s-1,s,s+1$. Each effect follows its probe by one tick. At D=3 let both s and closure range from zero to three. Allowing them to vary separately gives three late effects by taking s=0 and closure at three. Requiring $s=t_C$ gives exactly one late effect, since the second probe ties closure. Both the possible job schedules alone and the possible closure times alone agree between these models. Retain the coupling if it can be justified.

## Derivation

The feasibility step uses the simple temporal problem framework of [Dechter, Meiri and Pearl (1991)](https://www.sciencedirect.com/science/article/pii/0004370291900066). We use lower bounds and longest paths. The additional question is simultaneous late weight across the entire range of closure caps.

Use a directed edge $u\to v$ of length b for each lower bound b. The **base** graph includes $O\to C$ of length zero and the required probe-to-effect edges of length one. Keep the variable cap out for now. Reject a positive cycle as inconsistent. Otherwise let $l(u,v)$ be the maximum path length, zero for an empty path and minus infinity when unreachable. Every path gives a valid lower bound. Conversely feasible integer times exist. Set each time to the largest length of any path ending there, allowing any start including the node itself. Appending an edge proves its inequality, since cycles cannot increase a length. Translate all times to make O zero.

Adding the cap means adding $C\to O$ of length $-D$. Feasibility requires and suffices that $D\ge l(O,C)$. A smaller cap describes no possible schedule. It does not certify safety. For feasible D put

$$H=\min(D,-l(C,O)).$$

This is the latest feasible closure. Adding $O\to C$ with length H cannot create a positive cycle since the strongest return path after imposing the cap has length $-H$.

### A simple case first

If C occurs in no base timing restrictions beyond nonnegativity, H=D. Remove effects e forced before the request ($l(e,O)>0$) or having a required probe p forced closed ($l(O,p)\ge D$). Among the remaining effects set

$$e\prec f\quad\text{if some }p\in P_f\text{ has }l(e,p)\ge D.$$

Such a pair cannot both be late. The first would push the second's probe to closure or beyond. This is a strict order because the probe precedes f by at least one tick. The proof below shows that **every antichain is jointly possible**. Hence the desired maximum is the weighted width of this timing order.

### General case, including constraints on closure

Forcing a set A to contribute adds two kinds of inequalities. For every $e\in A$ add $O\to e$ of length zero. For every $f\in A$ and $p\in P_f$ add $p\to C$ of length one. We must rule out positive cycles. Any such cycle contains a positive simple cycle. A simple cycle can use the cap edge at most once, at most one new edge leaving O and at most one new edge entering C.

The table exhausts the failures after checking the base graph and the cap. Here p is required by f. When e and f both appear, the failure concerns their joint inclusion.

| New edges used, besides any base paths | Failure condition | What to exclude |
| --- | --- | --- |
| Leave O | $l(e,O)>0$ | e |
| Leave O and use cap | $l(e,C)>D$ | e |
| Enter C | $l(C,p)\ge0$ | f |
| Enter C and use cap | $l(O,p)\ge D$ | f |
| Leave O and enter C, with or without cap | $l(e,p)\ge H$ | pair e,f |

For the last row the path from e to p is followed by the new unit edge into C. Return from C to O using either a base path or the cap. The sum is positive exactly when $l(e,p)+1-H>0$, equivalent to the table condition for integers. Each indicated inequality constructs a positive closed walk even if the maximizing paths overlap. Conversely on a simple cycle any cap edge used alongside an edge entering C or leaving O must be adjacent to it. Reading off the remaining base paths gives the rows.

A pair failure with e=f is impossible since $l(f,p)\le-1$ and $H\ge0$. For distinct effects the last row defines the order above with H replacing D. Indeed a link from e to f forces $l(e,f)\ge H+1$. Chaining this with a link from f to a third effect gives a link from e to that effect. This proves transitivity. The table now proves joint feasibility for every antichain left after the unary exclusions.

Even when closure is coupled to other events, **any feasible set of late effects can be late at H**. After forcing the set, no simple path from C to O can use a new edge entering C or leaving O. Thus the strongest return bound is still $-H$. Add $O\to C$ of length H and use the path construction for times. Other times may need to change. Simply delaying closure on the very same schedule might be infeasible.

### One graph for all delay caps

Keep all effects, including excluded ones. Use a bipartite graph with one left and one right copy of each effect. Put in a self-link for each unary exclusion and directed left-to-right links for pair failures. Each link persists either forever or through a last integer D. Combine reasons for the same link by taking the latest expiry.

* In the first and third rows links are permanent. In the second and fourth the last delays are $l(e,C)-1$ and $l(O,p)$ respectively.
* A pair link lasts through $l(e,p)$. It is permanent if that length is at least the intrinsic closure upper bound $-l(C,O)$.

Ignore missing paths and links that expire before the first feasible cap. For a fixed D use just the surviving links. Let W be the sum of effect weights. Pack as many integer units F on links as possible. Each left and right copy has its own incident capacity equal to that effect's weight. Then

$$\text{maximum late weight}=W-F.$$

**Upper certificate.** Any packing suffices for an upper bound. Imagine one copy per weight unit and assign incoming and outgoing links injectively to copies on each side. After identifying corresponding left and right copies each vertex has at most one predecessor and one successor. A distinct-effect link strictly increases time, so cycles can only use self-links, which exclude their effects. Each path, including isolated vertices, contains at most one late copy. After a late effect all subsequent distinct transitions force a closed probe at the target, since times stay nonnegative and their witnessing paths to probes have length at least H. Self-links can only involve excluded effects. Counting path components gives W minus the packed units. The verifier checks the paths underlying each used link and the two capacity sums without expanding weights.

**Attainment.** Send maximum flow from a source to left vertices, through links of capacity $W+1$, then from right vertices to a sink, with the indicated outer capacities. Integral augmentation gives an integer packing. Let L and R be the names reachable on the two sides from the source in the final residual network. No link goes from L outside R. Thus $L\setminus R$ has neither exclusions nor comparable pairs. Its weight is at least

$$w(L)-w(R)=W-F,$$

by the cut capacity. A schedule attaining this bound follows from joint feasibility. Extra zero-weight late effects do no harm.

For $K<W$ the **largest tolerable cap** is therefore the latest expiry through which one can pack $W-K$ units. It may be unbounded, or no feasible cap may work. To certify a finite boundary give a packing valid there and a violating schedule one tick later. The feasible schedules only grow as the cap increases. With m effects the solver needs to check at most $m^2+1$ caps, starting at $l(O,C)$ and then just after distinct finite expiries. This costs one cubic all-pairs calculation in the number of events and polynomial flow computations, independent of enumerating elapsed ticks. Arithmetic still depends on the bit lengths. A single target can also be found by binary search over those breakpoints.

## Replay and checks

Run **python -I timed.py** here with Python 3.10+ and the trusted sibling width.py. The script reuses its flow augmentation. Inputs are synthetic. For a separate instance use these Python functions in [timed.py](timed.py).

* `profile(weights, required, limits)` returns all changes as pairs of first delay and peak, beginning at the smallest feasible delay. The last row persists. Base inconsistency raises an error.
* `solve(weights, required, limits, delay)` gives the peak, integer times and packing. `verify` takes the same arguments plus that result. It checks a feasible schedule and sums along original paths, including mandatory edges, without closure or flow optimization. For a permanent pair it checks a second path bounding closure. It returns the actual late effects.
* Use string event names. The reserved names are `@` for O and `$` for C. Weights map effect names to nonnegative integers. Required maps each effect to a collection of probe names, defaulting to empty. Limits are triples (u,v,b) for lower differences, with duplicate bounds combined by maximum. For example `profile({'x': 1, 'y': 2}, {'y': ['p']}, [('x','p',3)])` gives `[(0, 2), (4, 3)]`. The first effect can force the second's probe closed through cap three.

Author checks on CPython 3.12.2 reproduced both clock examples and the pipeline formula for eight effects at gaps 0, 1 and 3. The bounded oracle separately enumerates all integer schedules and closure times in each box. It compares all steps, verifies each optimum certificate at tested feasible delays and checks that the witness uses the latest feasible closure.

* With free closure, the first 1,024 cases vary four directed differences between effects and probes over absent, −1, 0, 1 and four anchor or tie variants. The next 64 vary all requirement sets on three effects and two probes, including a zero weight. Of 1,088 cases, 380 were feasible and 708 rejected.
* The coupled test varies four bounds over absent, −1, 0, 1, 2 in a two-effect box. Of 625 cases, 410 were feasible and 215 rejected. Caps below the first feasible delay were rejected separately.
* A two-effect control checks a breakpoint at $10^{30}+1$, including rejection of an expired certificate. Another checks a permanent pair via an intrinsic upper bound. These finite checks complement the paper proof. The timed result has no Lean verification here.

Before using a measured delay, distinguish a guaranteed bound from a percentile, and bound the time from the actual human decision to the modeled request. The calculation does not pay for an unobserved earlier delay. Disjunctions such as alternative routing, conditional execution that changes the timing constraints and uncertain observations may need separate cases.

Original analysis and author checks by Codex via GromCaptain. Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
