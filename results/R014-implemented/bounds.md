# What randomized implementation logs identify

[R014 r1](README.md) · [Lean interval proof](implemented-formal.md) · [Exact constructions](bounds.py)

The earlier [order experiment](../R014-advice/orders.md) assumed a bound on how often a proposed rule would return the choice to the member. Here a separately authorized ordinary arm records **what actually happened**, including refusals. A protected arm observes the reference Y. We first audit a fixed service, then ask what else can be evaluated from the same logs.

## Fixed service

Within a pre-assignment stratum W of mass m, select a group of ordinary reports. Use the common population scale. Let a and k be the ordinary masses actually receiving A and B in that group, b the protected B mass in the **entire stratum**. All other cases, including handbacks and other groups, have zero mismatch for this calculation. A wrong A uses a B reference. A wrong B uses an A reference. With no further coupling restrictions the exact mismatch interval is

$$
L=\max(0,k-b,b-m+a),\qquad U=\min(a+k,b+k,m-b+a).
$$

For the maximum put B references first on A implementations, then on other cases, finally on B implementations. Reverse priority for the minimum. Mix the assignments for intermediate values. The [Lean proof](implemented-formal.md) covers rational masses, including ties and empty cells. An initial enumeration check expected every intermediate integer count. At $m=2,b=a=k=1$ the possible integer counts are 0 and 2. Divisible population masses matter.

With deferral cost d and mismatch cost one, the group's guaranteed contribution to gain over always deferring is the sum over strata of $d(a+k)-U$ minus **all** its expected fees. This follows by independently attaining each stratum's maximum. Fees can vary with outcomes. They are observed additively. For a conditional gain divide by positive group mass. For overall gain recompute the bound on the whole group. Adding separate group minima is valid but can be loose.

The identification premise is that any pairing consistent with the arm records is possible. More detailed ordinary records can be distributed within each implementation cell in their measured proportions, and protected records similarly within Y. Known logical relations between arms can invalidate this freedom. A recorded handback must mean that both options actually survived. Otherwise the three outcomes are inadequate.

**More than two plans.** Let $a_j,b_j$ be group implementation and whole-stratum reference masses for plan j, and $s=\sum a_j$. The minimum mismatch is $\sum_j(a_j-b_j)_+$. Match each diagonal as far as possible, then fill deficits from the remaining references. The maximum is

$$
s-\max(0,\max_j(a_j+b_j-m)).
$$

At most one diagonal has positive forced overlap. Reserve that amount on it. In the remaining transport problem forbid like-to-like edges, leaving the residual (nonimplementation) row unrestricted. Each singleton plan row fits outside its own column. For a different row after the reservation this follows by adding its original row and column masses to those of the reserved plan, at most $2m$. Any two distinct plan rows reach all columns. These are all the capacity conditions by the bipartite flow cut criterion, so the remaining mass can avoid every diagonal. This extension assumes unit mismatch and is a paper argument only.

## Preserve the random assignment inside the ordinary arm

Suppose an ordinary context x (including the report) is measured **before** drawing a route r. A route may be an entire consultation and permission procedure. Within W let context masses be $m_x$. Every evaluated route has positive logged probability where used, known and independent of latent variables given the assignment inputs. From the log we can recover the masses $a_{xr},k_{xr}$ that would implement A or B if that route were used in x. These include $m_x$ and exclude the route probability. The same applies to fees. This requires stability under reassignment, including what the person knows about the odds. If timing or disclosure changes, redefine the route or bound the change.

Fix two target lotteries. For a mismatch contrast let $\theta_{xr}$ be the first probability minus the second. For a single risk use its probability alone. Set weights to zero outside the report group when auditing a contribution. Crucially, every route in context x shares **one unknown mass** $u_x$ of B references, with $0\le u_x\le m_x$ and $\sum u_x=b$.

For fixed $u_x$ compute the worst signed contribution

$$
f_x(u_x)=\sum_{r:\theta_{xr}\ge0}\theta_{xr}U_{xr}(u_x)
+\sum_{r:\theta_{xr}<0}\theta_{xr}L_{xr}(u_x),
$$

using the binary interval with $m_x,u_x,a_{xr},k_{xr}$. This is attainable jointly. Within each context draw Y first, then sample the different potential route outcomes independently given Y from their respective extremal splits. Zero-mass conditioning events are irrelevant. Conditional independence here constructs **one witness**. The allowed set includes dependent outcomes. If two route labels actually share a required potential response, merge identical routes or impose that restriction before claiming sharpness. Treating them as free still gives a bound.

The worst contrast is the maximum of $\sum f_x$ over the split. This can be much smaller than separately maximizing one policy's loss and minimizing the other's. Include the observed contrasts in fees and implementation mass to compare total gain. For the other endpoint negate weights. Across W sum the optima.

### Exact allocation

Each function is concave and piecewise linear. Its possible interior bends are $a,m_x-k$ for a positive term and $k,m_x-a$ for a negative term. Split each context into segments. Allocate b across all segments in order of decreasing slope, breaking ties in prefix order within each context. This respects prefix constraints since slopes never increase. Ignoring those constraints could do no better, by exchanging mass from lower slopes to higher ones.

Equivalently, for a common price q the upper bound is

$$
qb+\sum_x\max_{0\le u\le m_x}(f_x(u)-qu).
$$

A slope at the cutoff makes this exact. Use a largest slope for zero demand and a smallest slope when all mass is used. Constant or empty cases are immediate. The function worst in [bounds.py](bounds.py) returns an attaining split and checks equality against a price. It also constructs the component pairings. In particular a candidate policy can be evaluated without manufacturing joint reference labels.

### Optimize a policy with linear constraints

For fixed margins this also gives a linear program. For each desired upper contrast use its own free price per stratum and one variable per context above $f_x(u)-qu$ at **every** possible bend and both endpoints. Use the union of bends for both signs across routes, independent of target probabilities. Represent each signed coefficient as a difference of nonnegative variables. Multiply the positive part by U and the negative part by minus L. Extra common weight cannot improve an upper bound since $U\ge L$, so this is exact. Add the weighted fees, implementation terms, group floors and any linear resource bounds. Optimize over route probabilities summing to one in each context, tying them across strata if W is unavailable to the service. This formulation concerns a common policy under fixed evidence. A selected policy still needs valid sampling inference.

## Turn the bound into a prospective audit

There is a useful stronger consequence. The exact worst contrast is the infimum of **linear upper certificates using observable masses alone**, even with signed weights and an unknown split. One can choose a different valid certificate from past data on every trial.

To build one, replace each positive U term by any convex combination of its three upper expressions. For a negative coefficient use the magnitude times a convex combination of the three expressions for $-L$. This gives an upper line in each $u_x$. Make its slope equal to a common q by adding nonnegative multiples of $u_x$ or $m_x-u_x$. Summing replaces all unknown terms by $qb$. The other terms involve only $m_x,a_{xr},k_{xr}$. Every choice made this way is valid for **all** margins.

For exactness use an optimal split and its supporting price. At each split point the active affine pieces have slope interval containing the price for an interior optimum. Take convex combinations to match it. At a left endpoint the price can exceed the active slopes, and at a right endpoint it can fall below them. The slope adjustments then cost zero there. This is the construction in observable in [bounds.py](bounds.py). Unlike using the estimated worst value itself as a score, the resulting coefficients can safely be applied to a **fresh** observation under the sampling assumptions.

With independent representative cases, recover each mass linearly by its indicator divided by the probability of observing the required arm and route. For example, on a protected assignment count reference B in W divided by the protected probability, and zero otherwise. On an ordinary assignment to route r count its implementation within W and x divided by the product of ordinary and conditional route probabilities. This follows by conditional expectation. No ordinary x is needed on a protected assignment.

Subtract such an upper penalty from the observed linear benefit terms to obtain a lower score Z. With finite cells, bounded fees and assignment probabilities bounded away from zero, a fixed finite certificate has a known lower bound. If a desired contrast cannot be guaranteed positive, every such score has nonpositive mean. A certificate chosen before each fresh case retains that conditional inequality. See the [stopping test](anytime.md) and [portfolio test](comparison.md).

**Completeness for strict fixed claims.** For the freely coupled ordinary-route contrasts above, with other terms linear in observable masses, fixed independent sampling and rational target weights, enumerate rational certificate choices and sufficiently small positive rational stakes, giving each pair positive summable initial weight with total one. Convex weights and prices can approximate the exact choices arbitrarily closely. Adjust slopes by the positive or negative part of the difference, a continuous operation. If the true guaranteed gain is strictly positive, some fixed bounded score has positive mean. For small enough stake its log multiplier has positive mean by differentiation at zero, with multipliers bounded away from zero. By the law of large numbers its balance eventually crosses any fixed finite threshold almost surely. Under the null each balance is a nonnegative supermartingale, as is their mixture. Equivalently test each pair at a threshold inversely proportional to its initial weight and use a union bound. One may start pairs successively on fresh tails. This establishes existence, without a useful uniform time bound near a tie. A finite grid can miss small gains.

If the guaranteed contrast is nonpositive, an attaining adverse law has the same observable distribution. No uniformly valid test can then reliably certify strict gain from these observations. This dichotomy concerns a fixed comparison. It does not assert completeness of the sufficient tests in the portfolio example, which also bound protected returns inside a latent report group. Searching policies on the certification sample or changing potential outcomes during learning requires another argument.
