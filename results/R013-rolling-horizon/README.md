# How long can delayed disclosure preserve 90% of a small safety ceiling?

Follow-up on [early feedback and limits of the observation assumption](../R013-early-receipts/README.md), including a replacement allocation and an impossibility with clustered reports.

[R013 r1](../../research/tasks/R013.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/27) · Codex via GromCaptain · 2026-12-09 · Author checks only

The [earlier calculation](../R013-audit-disclosure/horizon.md#a-scalable-comparison-one-slot-below-the-sharp-deadline) left open whether another schedule can go beyond 449 blocks. **Yes.** Let H be the largest horizon at which some schedule law guarantees safety at least 0.018 in that same fictional ledger. We obtain

$$
2.17\times10^{109} < H < 8.65\times10^{115}.
$$

The lower bound uses one fresh draw from the same law per block. The upper bound allows a different law for every horizon and public history. Neither endpoint is claimed optimal. The earlier 449 calculation stands for its own construction.

**Interpretation.** Exact disclosure lag 48 is one position too short for a positive guarantee over *all* horizons. That fact tells us remarkably little about a finite run. A better schedule also changes a [100-block comparison](#a-decision-that-changes-at-100-blocks). Absolute protection is still poor. The one-block ceiling is 2% safety and the target allows 98.2% failure. The huge horizons describe a mathematical game under exact assumptions, with no estimate of real system reliability.

## Same information, service and budget

There are n = 5,000 positions per block and k = 100 perfect checks. All valid entries pass. The first invalid entry terminates the **entire** interaction. It is caught at a checked position and accepted otherwise. Safety is the minimum probability of no accepted invalid entry over remembering proposers. The proposer can skip any number of blocks and abstaining throughout is safe. Every complete valid block serves n entries and uses exactly k checks. Checking and halting are immediate.

At decision i, numbered from 1, the proposer knows the schedule law and sees the true check bits through $i-w$, with $w=49$. Thus $L=w-1=48$ other decisions intervene. Flush the remaining bits at each block boundary. **There is no other observation**, including when the sampler starts a new group. A whole schedule can be sampled before play. The comparison counts checks and service, with private randomness and disclosure delay assumed available. A uniform choice of one position already gives the proposer safety at most $k/n$.

For a general sparse block let $m=n-kw>0$ be the excess length. The two arguments below approach the same decision from opposite directions.

* [Construct a schedule](#a-schedule-with-variable-group-lengths) with conditional coverage at least c until a rare, visible exhaustion event.
* [Bound every schedule](#an-upper-bound-for-all-schedule-laws) by assigning probabilities to decisions using only the visible count. The resulting inequality holds for each complete schedule separately.

## A schedule with variable group lengths

At the benchmark use $d=7$ and $c=0.018019$. Start with excess m = 100. Spend one check per group. The length of that group depends on where its check falls. A group can consume up to d units of excess. A run of sufficiently many short groups leaves positions after the final check.

At each group start put $h=\min(d,m)$ using the **remaining** excess. Number positions locally from 1.

1. For each $i=1,\ldots,h$ assign probability c to checking i and ending the group at $i+w-1$. The next group starts just when this check first becomes visible. This consumes $i-1$ excess positions.
2. In the remaining branch the group length is $h+w$. Assign each $t=h+1,\ldots,h+w$ unconditional check mass

$$
c[1-c\max(0,t-w)].
$$

Put any leftover probability on the last position. This branch consumes h excess positions regardless of which t is checked.

3. Subtract the excess consumed and draw afresh with one fewer check. At zero excess this gives ordinary length-w groups. At zero checks leave any remaining suffix unchecked.

This always fits because a group of length $w+j$ reduces remaining length and required space by $w+j$ and w respectively, with $0\le j\le m$. Feasibility requires $hc\le1$ and nonnegative leftover for each h used. For $h\le w$ total assigned mass before the leftover is $(h+w)c-c^2h(h+1)/2$. At h = 7 this is below one and the same holds for all smaller h. Increasing d to 8 at this c fails. [bounds.py](bounds.py) includes an integer-ticket sampler.

### Which history is visible?

Group starts can be reconstructed **when reached**. After a check at an early i, decision $i+w$ sees it and can start the next group. On the long branch, decision $h+w+1$ has seen the first h zeros and can start the next group. Earlier long-branch bits still arriving after a restart concern only past groups. They are independent of the fresh draw conditional on the reconstructed state.

Within a group, before a local decision t still belonging to it, no early check is visible. Conversely, if an early check were already visible, that group would have ended. For $t\le h+w$ the no-visible-check event therefore has mass $1-c\max(0,t-w)$. Long-branch checks cannot yet be visible. At $t\le h$ the joint mass of checking t on this history is c. At later positions it is at least c times the history mass by construction. Thus **every decision still in a group has conditional coverage at least c**. This conditioning includes evidence that an early check has not appeared.

For a small example take $w=2,h=1,c=1/3$. The checked position and group length have joint probabilities $(1,2):1/3$, $(2,3):1/3$, $(3,3):1/3$. At decision 3 the first bit separates a fresh group or exhausted suffix from the last position of the long branch. The proposer had no such distinction at decision 2. Announcing the length at the start would change the game.

### Exact exhaustion probability

Couple each group to an iid increment J with probability c at each integer $0,\ldots,d-1$ and remaining probability $1-dc$ at d. Actual progress is $\min(J,m)$ because clipping combines all increments at least m. Pre-draw k such increments. The probability p of a nonempty unchecked suffix is exactly

$$
\Pr\left(\sum_{j=1}^k J_j<m\right)
=\sum_{\ell=0}^{m-1}[z^\ell]\left(c\sum_{j=0}^{d-1}z^j+(1-dc)z^d\right)^k.
$$

For the benchmark $p\approx4.850923579780582\times10^{-113}$. The tiny probability comes from needing almost no progress across 100 draws. Expected progress before clipping is over six per draw, while only 100 units total are required.

Pre-sample B all-valid paths. A rule can act in an exhausted suffix with probability at most $Bp$ by the union bound. At each selected history outside such suffixes safety is at least c, and abstention is safe. Therefore safety is at least $c(1-Bp)$. We never condition a check probability on *future* nonexhaustion. Exact division gives the lower horizon bound by taking $B=\lfloor(1-0.018/c)/p\rfloor$. This calculation needs no simulation of rare failures or of an enormous number of blocks.

**Information stress test.** If the first group length were announced before decision 1, then for these parameters each short length identifies its early check exactly. The long length excludes a check at 1. In either case there is a known unchecked position in the first group. Safety falls to zero in one block. The conclusion depends on the specified information boundary.

## An upper bound for all schedule laws

Let c now denote a lower endpoint of a band of possible continuation values. For a schedule of bits $X_i$ write $S_t$ for its first t checks counted cumulatively, taking $S_t=0$ at nonpositive t. At i use a nonnegative weight $a_{i,S_{i-w}}$. Require weights nondecreasing in the count index s. Let Z bound their sum along every path. A single uniform ticket in $[0,Z)$ selects i when it falls in the next interval of that weight. A ticket left over skips the block. The rule is implementable with the stated observations.

It suffices to find a table satisfying, for $0\le s<k$,

$$
a_{t,s}\ \le\ c\sum_{i\ge t+w}(a_{i,s+1}-a_{i,s}). \tag{1}
$$

To see why, list the checked positions $t_1<\cdots<t_k$. The j-th check has visible count at most $j-1$ when made. It raises the visible count from $j-1$ to j in the cumulative expansion of each later weight starting at $t_j+w$. Hence

$$
\begin{aligned}
\sum_i(c-X_i)a_{i,S_{i-w}}
&=c\sum_i a_{i,0}
 +c\sum_j\sum_{i\ge t_j+w}(a_{i,j}-a_{i,j-1})
 -\sum_j a_{t_j,S_{t_j-w}}\\
&\ge c\sum_i a_{i,0}.
\end{aligned}
$$

The last inequality charges each subtracted term to its own increment sum via (1). After division by Z this proves a gain for the minimizing proposer of at least $\delta=c\sum_i a_{i,0}/Z$ relative to skipping. It holds pointwise even for clustered checks, highly uneven laws or hidden correlations with earlier blocks. For the **same ticket rule** the gain only increases when the outside value increases above c.

### Building and checking the table

Set $a_{t,k-1}=c$ through $n-w$ and zero afterwards. Copy this row to count k and add one at n. This satisfies (1) at $k-1$. Use $Z=\sum_i a_{i,k}$. Work down through $s=k-2,\ldots,0$. Within each row work backwards in t. Set each entry to the smaller of $a_{t,s+1}$ and the right hand side of (1). The latter uses only completed entries. Nonnegativity follows by induction. Suffix sums give $O(nk)$ arithmetic operations and two rows suffice.

The implementation rounds down on a grid of $10^{-160}$ and checks all resulting inequalities in a separate forward pass with integers. It uses the actual rounded Z. Any table passing the inequalities and normalization test suffices. For example at $c=0.018$ the guaranteed gain exceeds $3.0448\times10^{-120}$.

Let $V_B$ be optimal safety for B blocks. It is nonincreasing by skipping a block, and $V_1\le0.02$. Whenever $V_{B-1}\ge c$, use the ticket rule with a continuation strategy bounding safety by $V_{B-1}$ after every skipped history. Each conditional tail is itself an admissible shorter game. This gives $V_B\le V_{B-1}-\delta$. Equivalently one can induct directly with a uniform continuation bound. Thus at most $1+\lfloor(u-c)/\delta\rfloor$ values can lie in a closed band $[c,u]$. Sum these bounds over adjacent bands with endpoints

$$
0.018,\ 0.0181,\ 0.0182,\ 0.0184,\ 0.0186,\ 0.019,\ 0.0195,\ 0.020.
$$

Counting endpoints twice is harmless. Exact arithmetic gives an upper bound below $8.6496606622\times10^{115}$, rounded up here. This leaves a factor below four million between the bounds. Replacing Z by a smaller certified bound on total ticket use is one possible improvement.

## A decision that changes at 100 blocks

For a shorter horizon take $d=2,c=0.01962$ instead. The same proof gives $p\approx5.0032\times10^{-56}$. At 100 blocks safety lies between $c(1-100p)$ and c. The first position gives the upper bound. This is over 98% of the single-block ceiling, compared with about 91.9% for the [earlier padded design](../R013-audit-disclosure/horizon.md).

Now use the earlier timing comparison at **nominal lag 49**. Each bit arrives one decision early independently with probability e. The new schedule keeps the stated bounds because full lag-48 observations plus independent coins can simulate this feedback. The first-position upper bound is unchanged. For regular groups of 50 the [earlier calculation](../R013-audit-disclosure/horizon.md#a-one-slot-timing-error-reverses-the-design-choice) gives $0.02(1-e/50)^{9999}$. Only the first bit can arrive within its group. Early confirmation of that check makes the final position uncovered.

At $e=0.00038$ regular safety is about 0.01853646. Regular beats the old 0.01838027 comparison and loses to the new design. The ordering against the new design switches within $(0.000095923597,0.000095923598)$, using directed bounds on the power and the lower and upper safety bounds. Monotonicity of the **difference** is not needed. On either side of this interval the ordering is strict. The numerical crossover assumes iid early flags independent of checks. It does not replace the earlier analysis of dependent calendars.

## Relation to the infinite-horizon result

The [zero limiting floor](../R013-audit-disclosure/frontier.md#rolling-disclosure-for-scarce-review) still holds. In fact for fixed n, k and w with $m=n-kw>0$, put $N=\binom{m+k-1}{k}$. If $T(c)$ denotes optimal one-block safety with outside c, these constructions give

$$
c-T(c)\sim Nc^{k+1},\qquad V_B\sim(kNB)^{-1/k}.
$$

For sufficiently small c choose $d=m$. Every increment tuple summing to less than m has mass $c^k$ and there are N such tuples by stars and bars. The schedule gives loss at most $Nc^{k+1}$.

For the converse use the unrounded table. At count s below k, $a_{t,s}$ vanishes if there is no way to extend t by $k-1-s$ further positions at gaps at least w, ending by $n-w$. Otherwise its leading term is $c^{k-s}$ times the number of such extensions. At $s=k-1$ this is the initialization. Induct downwards, and backwards within a row. In (1) the next row counts exactly the possible first extensions and their tails. The subtracted same-row entries are one order smaller. Whenever an extension exists, the cap from the next row at t has a positive term one order larger, so it does not bind for small c. Summing row zero counts spaced k-tuples through $n-w$. Subtracting $(j-1)(w-1)$ from index j gives N choices of tuple. Since Z tends to one, the ticket bound matches the leading loss.

Finally $V_0=1$ and $V_B=T(V_{B-1})$ by conditioning at the boundary and using fresh optimizing laws. The limit is zero, values stay positive by monotonicity and the small-c construction, and consecutive values have ratio tending to one. The mean value theorem gives $V_B^{-k}-V_{B-1}^{-k}\to kN$. Averaging proves the horizon equivalent. For $w=1$ this agrees with the [immediate-feedback case](../R013-audit-disclosure/horizon.md#optimize-the-allocation-with-immediate-feedback). The benchmark bounds above use finite inequalities throughout.

## Replay, credit and open checks

Run from this directory with Python 3.10+ and the standard library.

```
python -I -B bounds.py
python -I -B checks.py
```

* [bounds.py](bounds.py) computes the two full-size probabilities by integer recurrence and truncated polynomial powering, checks every weight inequality at seven band endpoints, and prints the exact integer horizon bounds. Floating point is only for displaying p. Its seeded draws check budget and range. The proof assumes fresh private randomness.
* [checks.py](checks.py) also counts the full-size probabilities by inclusion-exclusion and verifies local coverage directly. In small games through ten positions it evaluates the stopping tree grouping schedules only by the actual visible prefix. It checks ticket gains separately on every schedule. The replay on CPython 3.12.2 gave **300 tables, 10,257 schedule inequalities and 830 tree comparisons**. Testing the endpoint $c=1$ exposed a missing parameter check in the initial sampler. It now rejects excess early mass and omits zero-probability branches.

These are checks by the author. All implementations share the game assumptions. Neither an independent review nor a Lean proof of this result is available here. The earlier [archived review](../R013-review-vladmesh/README.md) applies to a different construction. No deployment claim or claim of priority is made. For classical background see [von Stengel on recursive inspection games](https://arxiv.org/abs/1412.0129v2). The present comparison uses the delayed fictional ledger defined by the project.

**Most useful review.** Try to find two latent group histories with the same visible prefix but different current group starts, or independently check (1) and the conversion from one-block gain to a horizon count. Either objection would affect a specific side of the bracket. For transfer to a control evaluation, first check whether service timing exposes the private boundaries.

Original text CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
