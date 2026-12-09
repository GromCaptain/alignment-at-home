# Finite horizons at the same hard budget

[Overview](README.md) · [Limit and information model](frontier.md)

All values below are **safety**. Failure is one minus safety. Every active block starts with $n$ positions and $k$ available perfect checks. A skipped block means every entry there was valid. A detected invalid entry ends all blocks safely. There are no independent retries after a catch.

## Fresh uniform subsets

With immediate feedback the conditional chance of checking the next position is the remaining fraction. With rolling lag $L$ it is the fraction left after the **visible** prefix. The sequence of these probabilities is a martingale. Revealing the next uniformly sampled bit leaves the expected remaining fraction unchanged, including at the zero and full budget boundaries. The same holds for advancing a disclosure boundary by multiple bits.

Given outside safety $c$ after skipping this block, it is optimal to wait until the last decision and take the smaller of $c$ and the then-visible probability $Q$. At any earlier history, waiting this way has expected safety at most both $c$ and the current probability, by the martingale identity. Random timing cannot improve on it by backward induction. In particular with one block, $c=1$ gives $k/n$ even with immediate feedback.

- Immediate. $Q$ is zero or one, so one step maps $c$ to $(k/n)c$. Safety over $B$ fresh blocks is $(k/n)^B$. A witnessing policy waits for a block whose last slot is known to be unchecked. On the preceding skipped blocks the last slot was checked. Conditional on still being active the next block is fresh. This product comes from waiting.
- End only. $Q=k/n$, hence safety stays $k/n$ for every positive $B$.
- Rolling. Put $w=\min(n,L+1)$. Then $Q=M/w$ where $M$ is hypergeometric, the number of checks among the final $w$ slots of a uniform $k$-subset. Iterate $c\mapsto E\min(c,Q)$ from 1. When $0<kw\le n$, after the first step $c\le1/w$. The exact answer simplifies to
  $$
  (k/n)\left(1-\binom{n-k}{w}/\binom{n}{w}\right)^{B-1}.
  $$

**Reuse.** If the same draw is repeated and disclosed by the boundary, one skipped block reveals everything about the next. With any unchecked slot, safety is zero from two blocks on. If disclosure is permanently withheld and there is no other informative signal, even the reused uniform draw gives $k/n$ because the time choice is independent of it. Correlation by itself specifies neither case.

## Optimize the allocation with immediate feedback

The one-block recursion with outside option is a classical inspection game. Use [von Stengel, Recursive Inspection Games, v2](https://arxiv.org/abs/1412.0129v2), Theorem 1, equations (4)–(7), with one possible violation, unit reward and penalty parameter $b=(1-c)/c$ for $0<c\le1$. The proposer's payoff $(c-\text{safety})/c$ is 1 on an unchecked invalid entry, $-b$ on detection and zero on skipping. In the full-coverage boundary choose to inspect every remaining slot. Simultaneous hidden current moves in the recursion can be pre-sampled along every valid path. Earlier public history determines the conditional draw. Distinguish announcing these probabilities from announcing the realized schedule.

Let $S(n,k)=\sum_{i=0}^k {n\choose i} b^{k-i}$. The optimized safety is

$$
F(n,k,c)=c\left(1-\frac{\binom{n-1}{k}}{S(n,k)}\right).
$$

At $k=0$ it is zero, at $k=n$ it is $c$, and at $c=0$ use zero. At an interior state inspect with probability $S(n-1,k-1)/S(n,k)=F(n,k,c)$, keeping $c$ fixed within the block. The equality follows by expanding the binomial coefficients. This balances acting immediately against the two possible continuations. For $c=1$ it samples a uniform subset.

Iterate $F$ from 1 to optimize over any known number of blocks. With $(n,k)=(4,2)$ the first three values are $1/2,4/11,76/257$. For two blocks the first law has weights $1,1,2,1,2,4$ out of 11 on pairs $12,13,14,23,24,34$ respectively. Use uniform weights in the last block. This beats fresh uniform safety $1/4$ at the same immediate disclosure. Its first law sacrifices coverage at early positions. It is tailored to the continuation.

There is a large rate difference even though both limits are zero. For fixed $0<k<n$, the iteration decreases strictly for $c>0$ and so tends to zero by continuity. As $c\downarrow0$, $S(n,k)\sim c^{-k}$, giving $c-F(n,k,c)\sim {n-1\choose k}c^{k+1}$. By the mean value theorem the increments of $c_B^{-k}$ tend to $k{n-1\choose k}$. Averaging gives $c_B\sim (Bk{n-1\choose k})^{-1/k}$.

## Exact optimizer for fixed batches

For a first batch of size $d$ let $J$ have any distribution over counts leaving a feasible residual budget. Write $G(k-j)$ for the optimal tail value at the same outside option, with the empty tail worth $c$. Maximize

$$
\min\left(E[J]/d,\ E[G(k-J)]\right).
$$

A proposer may select the least-covered position in this batch (at most the mean) or wait and see the entire batch. Conversely uniform positions conditional on $J$, followed by an optimal fresh tail given its budget, realize both bounds. No new signal arrives inside a batch. The two expectations lie in the convex hull of $(j/d,G(k-j))$. An optimum lies on its boundary and can be found among single points and pairwise segments crossing the diagonal. [game.py](game.py) searches just these and reconstructs an attaining law. This works even when batch lengths differ. It enumerates exact rationals for small cases.

## A scalable comparison one slot below the sharp deadline

Consider **fictional** blocks of 5,000 positions with 100 checks. The best possible single-block safety here is just 2%. The exercise measures how much of that modest bound remains under repetition. No other protection is modeled.

At $L=49$, fresh independent groups of 50 with one uniform check each preserve 2% indefinitely. At $L=48$ every design has zero limiting guarantee. To see the scale of that loss compare two feasible designs at this **same** shorter lag. The first uses fresh uniform subsets. The second uses the following conservative reduction.

For $w=L+1$ and $0<kw<n$, partition into $m=\lceil n/w\rceil$ consecutive groups of width $w$ with the last possibly shorter. In the last block use a fresh uniform subset of the full block. Its safety is $k/n$. Given a guaranteed continuation $c\le k/n$, in the preceding block use the immediate inspection strategy $F(m,k,wc)$ on groups. In each selected group check one uniform **real** position. This spends exactly $k$. Give the proposer full past groups at each group boundary for the bound. This extra information can simulate actual rolling feedback since no bit of the current group is visible within it.

A choice in a checked group gives conditional safety at least $1/w$, including in a short last group. A skipped block gives at least $c$. Multiplying these lower payoffs by $w$ gives the immediate game on groups with outside $wc$. The resulting guaranteed safety is therefore at least

$$
F(m,k,wc)/w.
$$

Draw afresh at each boundary using the remaining horizon. A single design for a known maximum also bounds failure if the interaction ends earlier. Longer survival cannot undo a failure already counted.

For this particular design the bound is tight even with less disclosure. The first group has full width, and at its interior initial state the inspection probability is exactly $F(m,k,wc)$. Choosing the very first position therefore attains the displayed bound. This also pins the safety of a design using a rounded continuation to its one-step expression before rounding the new value.

| Blocks | Uniform, exact formula rounded | Group design, certified lower bound rounded down |
| ---: | ---: | ---: |
| 1 | 0.020000 | 0.020000 |
| 2 | 0.012604 | 0.019678 |
| 5 | 0.0031544 | 0.019311 |
| 10 | 0.00031352 | 0.019065 |
| 100 | $2.81\times10^{-22}$ | 0.018380 |

[Replay](horizon.py) encloses the ideal comparison recurrence on a $10^{-14}$ rational grid. Monotonicity in the outside option justifies rounding down and up separately after each step. The lower sequence is itself guaranteed by using the rounded-down continuation for the draw. At 449 blocks it still certifies 90% of the single-block ceiling, or safety 0.018. At 450 even the upper enclosure of **this recurrence** falls below 0.018. A [subsequent construction and upper bound](../R013-rolling-horizon/README.md) extend the horizon with variable group lengths. The comparisons below retain the original design. The follow-up also gives a [changed timing decision](../R013-rolling-horizon/README.md#a-decision-that-changes-at-100-blocks).

Both designs have very high absolute worst-case failure. None of these numbers estimates the safety of a system that also uses scoring, selective routing, imperfect review or a different termination rule.

## A one-slot timing error reverses the design choice

Now give **both** designs nominal lag 49. Independently for each bit (checked or unchecked), with probability $\epsilon$ disclose it one move early. Reveal the actual arrival times. Suppress any pending delay at the block boundary. Assume the timing coins are independent of schedules and no additional signals exist.

Compare regular independent groups of 50 with one uniform check each against the preceding design built for the shorter lag 48. Timing coins can be simulated from disclosure at lag 48, so the latter guarantee still holds. Its first-position upper bound is unchanged. For regular groups of size $a\ge2$ under nominal lag $a-1$, only the first bit of the current group can arrive inside that group, just before its last position. Earlier positions have coverage $1/a$. At the last decision the posterior is

| Information | Probability | Coverage |
| --- | ---: | ---: |
| Nothing from this group | $1-\epsilon$ | $1/a$ |
| First bit arrived and was checked | $\epsilon/a$ | $0$ |
| First bit arrived and was unchecked | $\epsilon(1-1/a)$ | $1/(a-1)$ |

Other groups are independent. In the last group the mean coverage is $1/a$ and waiting does equally well. In every prior group the continuation $c\le1/a$ becomes $(1-\epsilon/a)c$ by taking the smaller of posterior and continuation. Earlier action cannot lower that. Thus over $G$ groups safety is exactly

$$
\frac{1}{a}(1-\epsilon/a)^{G-1}.
$$

At 100 blocks, $a=50,G=10000$. With no early feedback regular groups achieve 0.02 and win. At $\epsilon=0.001$ their safety falls to about 0.016375, below the other design's 0.018380 floor. The crossover is near $0.0004223$ per bit. [checks.py](checks.py) independently enumerates schedules, timing coins, arrival histories and decisions on two small shapes. [horizon.py](horizon.py) checks the large comparison with exact rationals. This is a deliberately specified sensitivity test. No such leak frequency has been measured in a real protocol.

## The same marginal error rate can favor either design

Drop independence **between timing errors**. Keep the entire arrival calendar independent of the schedule draws. Each bit is still either on time or one move early. Let $p=1/a$, $m=G-1$, and $M$ count early first bits among the first $m$ regular groups on the full valid path. Other early bits cannot arrive inside their own group. Then regular-group safety is exactly

$$
p\,E[(1-p)^M].
$$

**Proof.** Give the proposer the full arrival calendar in advance. Conditional on it, the group check draws are still fresh. Every marked nonfinal group multiplies continuation by $1-p$, and every other nonfinal group preserves it, by the last-position calculation above with early probability one or zero. The last group contributes $p$. This bound with extra information is attainable without seeing the calendar. Take a nonfinal last position only when its first bit has arrived and was checked. Otherwise continue and, if still active, take the last position of the final group. The policy works simultaneously for every calendar.

Suppose each bit separately is early with probability $\epsilon$. Write $j=\lfloor m\epsilon\rfloor$ and $f=m\epsilon-j$. Since $M$ has this fixed mean and $x\mapsto (1-p)^x$ is convex, the chord joining neighboring integers bounds the expectation below, and the chord from 0 to $m$ bounds it above. The tight range is

$$
p(1-p)^j(1-fp)\ \le\ \text{safety}\ \le\
p[1-\epsilon+\epsilon(1-p)^m].
$$

For the lower end choose $j$ or $j+1$ marked groups with probabilities $1-f,f$, uniformly among subsets of that size. Give all irrelevant bits the prescribed marginal too. For the upper end make every disclosure early together with probability $\epsilon$, otherwise none. Mixtures span the interval. The result also holds trivially for one group.

The shorter-lag design is unaffected throughout. Full lag-48 information plus independent private coins can simulate these calendars, and the first-position bound still applies. At the same marginal $\epsilon=0.001$ per bit and 100 blocks the decision therefore depends on joint timing.

| Arrival errors | Regular safety | Preferred design at the same check budget |
| --- | ---: | --- |
| Spread as evenly as possible | 0.01634179 | Shorter-lag design |
| Independent | 0.01637491 | Shorter-lag design |
| All together | 0.01998000 | Regular groups |

[Exact arithmetic](horizon.py) brackets the crossover of the lower envelope between 0.00041822 and 0.00041823 per bit. The upper envelope crosses between 0.080986 and 0.080987. Below the first interval regular groups win even at the adverse dependence extreme. Above the second, the shorter-lag design wins even at the favorable extreme. Between the intervals the marginal alone cannot select the winner.

**What to log.** On complete valid runs keep the count $M$ per run and estimate the mean of $(1-p)^M$ across representative runs. Pooling arrival rates loses the distinction. Early-terminated runs can censor $M$. If timing itself depends on private checks, even silence can be informative and this calculation no longer applies. No independence of timing across groups or blocks is needed for the count formula. Statistical extrapolation from logged runs needs a sampling assumption.
