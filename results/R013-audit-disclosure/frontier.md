# Repeated blocks and the best safety at a deadline

[Overview](README.md) · [Sharp delay proof](rolling.md) · [Finite horizons](horizon.md)

Safety means the probability of **no accepted invalid entry**. Both detection and failure end the entire interaction. The proposer can submit valid entries for any number of blocks. There is no second attempt after detection. Every block has length $n>0$ and exactly $k$ perfect checks on the full valid path. The law of schedules is known. Its realization may be private. All remaining bits are disclosed between blocks. There are finitely many possible within-block signals here. Neither a valid entry nor the decision to continue changes a preselected schedule.

## Why two blocks test the ceiling

On the all-valid path, let $q_i$ be the conditional probability of a check given **everything visible before** deciding at $i$. Randomizing privately adds no information. For a schedule law $\mu$ and outside safety $c$ after a skipped block, let

$$
V_\mu(c)=\min_\tau E[1_{\tau\le n}q_\tau+1_{\tau>n}c],
$$

where a stopping rule selects at most one position for an invalid entry. Take the first term as zero on abstention. Deterministic rules suffice by conditioning on the proposer's coins. Backward induction takes the smaller of current coverage and conditional continuation at each information set. [Lean checks this tree argument](formal.md).

**Test.** $V_\mu(c)=c$ exactly when $q_i\ge c$ on every positive-probability history. Waiting always gets $c$. Any deficit permits a strict improvement for the proposer by acting just on the deficient event and otherwise skipping the block. The test only conditions on histories where the interaction can still be active. A valid prefix never ends this game.

A uniform random time guarantees the proposer safety at most $p=k/n$ under every law. Conversely a fresh uniform subset with no within-block disclosure gives exactly $p$ at every decision. To attain $p$ for two blocks the first law must pass the test at $c=p$, since the proposer can always substitute a uniform time in block two. The budget forces equality at every history because $\sum_i E q_i=k$. Repeating such a law with fresh randomness then attains $p$ for every horizon. This explains why one successful block can be misleading and why a test with an outside option is useful.

## What survives arbitrary horizons?

Fix a disclosure rule and allow all laws on the finite set of schedules. Put $T(c)=\max_\mu V_\mu(c)$. With $B$ blocks the optimal safety is $c_B=T(c_{B-1})$, $c_0=1$. At every reached boundary the continuation value is bounded by the optimum with one fewer block. A fresh optimizing law achieves that bound regardless of the previous history. Even allowing adaptive choices of public laws or hidden correlations across blocks cannot improve the bound in this model. Conditional on the public past the next schedule still has some allowed law. This argument assumes the same feasible set, disclosure rule and hard budget at each boundary.

For every fixed policy its expected safety is continuous and affine in schedule probabilities and is nondecreasing and 1-Lipschitz in $c$. There are finitely many deterministic policies, so the extrema exist and $T$ inherits monotonicity and the Lipschitz bound. Also $T(c)\le c$. Iteration from 1 decreases to the largest fixed point. By the test this is exactly

$$
s_*=\max_\mu\ \min_{i,\text{ reachable history}} q_i .
$$

Thus even horizon-specific designs cannot sustain a higher floor for arbitrarily many blocks. One fresh repeated design achieves this floor for all horizons. A zero limit can coexist with substantial protection for many blocks. See the [finite comparison](horizon.md).

### A general computational check

For rational $s$, use one nonnegative mass $w_x$ per schedule with total at least one, then normalize. For each visible history $H$ before $i$, impose

$$
\sum_{x\in H} w_x(x_i-s)\ge0 .
$$

Zero-mass histories impose nothing. This linear feasibility test handles arbitrary deterministic disclosure partitions with recall. Randomized signals of a known channel can be handled by weighting each term by the conditional likelihood of that history given the schedule. [frontier.py](frontier.py) implements the rolling case using rational elimination. It checks a feasible distribution or a nonnegative combination of constraints yielding a contradiction. Bisection brackets the optimum, including for large **fractions** checked. The schedule space can be exponentially large.

## Fixed batches

Reveal the whole preceding batch before the next one. Hide checks within each batch. For positive batch lengths $d_1,\ldots,d_m$ summing to $n$,

$$
s_*=\max\{s\in[0,1]:\ \sum_i\lceil s d_i\rceil\le k\}.
$$

Indeed if every conditional chance is at least $s$, the next batch has conditional expected count at least $s d_i$. Some realization spends at least its ceiling. Continue on that positive-probability history. Conversely assign those integer quotas, distribute spare checks up to capacity, and sample uniformly and independently within each batch. Full $k/n$ requires every $d_i$ to be a multiple of $n/\gcd(n,k)$. In the four-slot case one check in each consecutive pair suffices. Revealing after every slot gives zero durable safety unless every slot is checked.

## Rolling disclosure for scarce review

Hide just the last $L$ completed check bits at each decision. For $0<k\le n/2$ the following cases exhaust all deadlines. Write $g=\gcd(n,k)$.

| Condition in order | Best safety for all horizons |
| --- | ---: |
| $k(L+1)<n$ | $0$ |
| $kL\ge n-g$ | $k/n$ |
| Otherwise let $r=n-Lk$ and $j=\lfloor k/r\rfloor$ | $j/(Lj+1)$ |

The first case also holds for any $k$. With $L$ intervening slots, an earlier interval is completely visible before the next interval starts. In an interval of length $a$ some realization spends at least $\lceil as\rceil$ checks conditional on all previous such intervals, by the same averaging argument as for batches. Indeed those earlier events remain visible throughout this interval. Induct on the intervals to get a single positive-probability path meeting **all** these lower counts. In the first case $k+1$ singletons fit, contradicting the budget for every $s>0$. Conversely when $k(L+1)\ge n$, splitting into at most $k$ batches of size at most $L+1$ and checking at least once per batch gives positive safety. With rolling feedback no current batch bit is visible inside that batch.

The second case follows from the [attaining sampler](rolling.md). In the remaining case $1\le r\le k$, $L\ge1$.

**Construction.** Split $k$ as evenly as possible into $r$ positive quotas $b_i$ of size $j$ or $j+1$. Use independent pieces of length $Lb_i+1$ with $b_i$ checks. These lengths sum to $n$. Each has minority fraction at most one half, coprime counts and sharp lag $L$ by the theorem. Earlier pieces cannot affect a later piece's conditional coverage. The smallest fraction is $j/(Lj+1)$.

**Upper bound.** Split $k+1$ into $r$ positive integers $e_i\le j+1$. This is possible since $k+1\le r(j+1)$. Fit $r$ intervals of length $L(e_i-1)+1$ separated by $L$ intervening slots. They use exactly $n$ slots including gaps. If $s>j/(Lj+1)$ then

$$
s>\frac{e_i-1}{L(e_i-1)+1}
$$

for every interval. The simultaneous lower counts above sum to at least $k+1$, impossible. This proves optimality. For eight positions and three checks the values at lags 1, 2 and 3 are respectively $0,1/3,3/8$. At lag 2 use pieces of lengths 3 and 5.

**Dense caution.** Complementation works at exact equality because every conditional probability is fixed. It reverses a one-sided inequality. For $n=3,k=2,L=1$, let $x,y,z$ be probabilities of the single skip. To keep every conditional skip chance at most $a<1$, require $x,y\le a$ and $z\le a(1-x)$, since the first bit becomes visible at slot 3. Thus $(1-a)^2\le a$. Taking $x=y=a$ at the smaller root attains equality. Durable safety is $(\sqrt5-1)/2$. For intermediate dense cases we offer the LP bracket without a general closed form.

## Imperfect reviews and information outside the model

If every checked invalid entry halts the run with constant conditional probability $d$ and otherwise passes, the worst safety becomes $d$ times the perfect value for a positive finite horizon. The proposer may always attempt on the last move instead of abstaining entirely, so an optimal policy can be taken to attempt once. This scaling requires the same information on valid prefixes, no false stops there, and detection probability $d$ even after conditioning on history, check and choice of invalid entry. A uniform conditional lower bound gives a lower bound by the same argument.

A marginal success rate for the reviewer is insufficient. As a control, check every entry. Independently mark each slot easy or hard with equal probabilities visible before choice. The reviewer catches only easy invalid entries. A fixed slot gives safety $1/2$. Waiting for a hard slot gives safety $2^{-n}$ in one block. The correct quantity now is the conditional probability of **both** checking and catching the proposed entry. If valid service, available actions, stopping on detection or the observability of the mark change, recompute the game. This is a reason to test [R007](../../research/tasks/R007.md) alongside memory.
