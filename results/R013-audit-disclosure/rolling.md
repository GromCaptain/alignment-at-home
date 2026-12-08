# How soon can each check be disclosed?

[Model and findings](README.md) · [Other safety targets](frontier.md) · [Formal coverage](formal.md)

Number positions from 1. Before position $i$ disclose the actual check bits through $\max(0,i-1-L)$. Thus $L=0$ gives immediate feedback after each decision. Keep performing checks on time. Only their disclosure to the proposer is delayed. Release the rest at the block boundary. Assume no other signal. Earlier, partial or noisy disclosures need their own information model.

## Sharp deadline

For $0<k<n$, the smallest lag at which **some** law on schedules with exactly $k$ checks can preserve safety $k/n$ over two blocks, or over any number, is

$$
L_*=\left\lceil\frac{n-\gcd(n,k)}{\min(k,n-k)}\right\rceil .
$$

At $k=0,n$ take zero lag. We use the exact-count model. Allowing fewer checks cannot improve the ceiling or shorten its required lag. A uniform random time forces expected coverage at most $k/n$ and equality exhausts the cap almost surely.

The key is the [conditional coverage criterion](frontier.md#why-two-blocks-test-the-ceiling). At equality, **every** current check bit has conditional mean $k/n$ given the whole visible history on the valid path. Conversely one such law can be drawn afresh indefinitely. Flipping all bits preserves the property with complementary mean. Write $p=K/N=\min(k,n-k)/n$ in lowest terms, so $0<p\le 1/2$. Work with the minority bits.

## Why shorter lags fail

Let $S_t$ count ones through $t$. Given those first $t$ bits, every bit strictly after $h=t+L$ must still have mean $p$, by averaging the conditional coverage requirement. Since the final count is fixed, for $h\le n$ this gives

$$
S_t \le E[S_h\mid X_1,\ldots,X_t]=hp .
$$

Yet $E[S_t]=tp$, so some path has $S_t\ge\lceil tp\rceil$. For $h>n$ the inequality $\lceil tp\rceil\le hp$ holds anyway. The largest rounding gap over $t=1,\ldots,N$ is $1-1/N$ because multiplication by $K$ permutes residues modulo $N$. Thus $Lp\ge 1-1/N$.

A tempting weaker test is whether the next $L+1$ slots could contain a one on average. For $(n,k)=(8,3)$ it allows $L=2$. But $t=3$ needs two ones on some prefix, while $5p=15/8<2$. The extra slot matters.

### A strict two-block gap

Here is a quantitative certificate independent of the schedule law. First take the minority bits to be checks. Choose an obstructing $t$, put $b=\lfloor tp\rfloor$, $h=t+L$, $D=b+1-hp>0$, $R=tp-b>0$ and $Z=tD+n-h$. Necessarily $h<n$. Randomly select the early branch with probability $tD/Z$.

- Early. Use a uniform slot among the first $t$.
- Otherwise. The prefix count $u=S_t$ is available before slot $h+1$. If $u>b$, use a uniform slot after $h$ in this block. Else use a uniform slot in block two, independent of its draw.

Given any first schedule, with $v=S_h$, safety times $Z$ is

$$
Du + \begin{cases}(n-h)p & u\le b,\\ k-v & u>b.\end{cases}
\quad\le Db+(n-h)p.
$$

In the second case $v-hp\ge D+(u-b-1)\ge D(u-b)$ because $D\le1$. Safety is at most $p-DR/Z$. [Lean checks the pointwise inequality](formal.md). This lower bound on the loss need not be tight.

If the minority bits are skips, the same rule selects a slot with skip probability **below** the skip mean by at least $\delta=DR/Z$. To reverse the sign, simulate the rule on the valid path. Independently pick a uniform first-block time $i$. Use it unless the simulated rule selects that very time, in which case take a fresh uniform time in block two. This decision needs only information already visible at $i$. The original rule's entire deviation from the mean comes from its first-block selections. Removing them with weight $1/n$ and substituting the mean therefore raises skip probability by at least $\delta/n$. This proves a strict loss for either orientation.

## An attaining sampler

It suffices to construct one period of $N$ slots with $K$ ones. Concatenate independent periods to reach $n$, then complement if needed. Let $r_j=\{jp\}$ be the fractional part and round cumulative counts by a bit $Y_j$,

$$
S_j=\lfloor jp\rfloor+Y_j,\qquad X_j=S_j-S_{j-1},\qquad Y_0=Y_N=0.
$$

Call $w_i=\lceil i/p\rceil$, $i=1,\ldots,K$, a wrap, where the integer part increases. Put $w_0=0$. Each segment $v,\ldots,w-1$ between consecutive wraps gets **one fresh independent uniform** $U$ on $[0,1)$. Set each $Y_j$ to the indicator that $U$ is below its threshold.

1. In the first segment use thresholds $r_j$. In each later segment use $r_j$ except at its start $v$, where the preceding segment supplies a threshold $a_v$.
2. To compute the threshold at the next wrap $w<N$, let $a$ be this segment's first comparison threshold, counting position 1 in the initial segment and position $v$ otherwise. Let $A$ be the corresponding bit. Write $r=r_w$. The last comparison in the segment has threshold $T=r_{w-1}=1-p+r$.
3. Given the history through that first comparison, compute the chance $q$ of a one at the last comparison. If $A=1$ take $q=1$. Otherwise take $q=(T-a)/(1-a)$. Set the next start threshold to $r/q$ if $Y_{w-1}=1$ and zero otherwise.

The implementation in [rolling.py](rolling.py) samples the intervals between thresholds using integer weights, or enumerates them with exact rational masses. A direct draw needs one such interval choice per segment. Rational bit lengths and the cost of copying prefixes can grow. Seeded test randomness only supports reproducibility.

### Why it works

**Validity.** Inductively $0\le a\le p$, starting at $p$. At an internal wrap $0<r<p$ and $T\ge p$, so $q$ above is positive and is the stated posterior. For $A=0$ the identity

$$
p(T-a)-r(1-a)=(p-r)(1-p-a)\ge0
$$

gives $r/q\le p$. For $A=1$ this follows directly. This proves the induction and is the local [formal check](formal.md). Within a segment the thresholds are nondecreasing since the first regular threshold after a wrap is $r_v+p$. Thus $Y$ can only rise there. At a wrap $Y$ can only fall, since a zero at the previous end forces a zero. Consequently $X_j$ is always binary and the final total is exactly $K$.

**Timing.** Let $\mathcal F_i$ record the first $i$ rounding bits, equivalently the first $i$ schedule bits, with trivial history for $i\le0$. Write $L=L_*=\lceil(N-1)/K\rceil$. The first segment has length at most $L+1$ and every later segment has length at most $L$. Indeed lengths are at most $\lceil N/K\rceil$. When that exceeds $L$, $N=aK+1$ for an integer $a$ and all wraps after zero have indices $ia+1$.

**Conditional means.** For every $j$,

$$
E[Y_j\mid\mathcal F_{j-L}]=r_j.
$$

For a regular comparison, $j-L$ precedes its segment or the conditioning history is trivial. The segment draw is fresh. At an internal wrap $w$, the history through the preceding segment's first comparison contains $\mathcal F_{w-L}$ by the length bound. Conditional on that first history, the probability of passing the last comparison is $q$. On passing, a fresh draw sets the wrap bit with probability $r_w/q$. Otherwise it is zero. Average down to $\mathcal F_{w-L}$. The endpoints are deterministic.

Finally, before $j$ the public knows $\mathcal F_{j-1-L}$. Both $S_{j-1}$ and $S_j$ have their nominal conditional means there by the preceding equation and iterated expectation. Their difference has conditional mean $p$. Previous independent periods and blocks add no information. This proves attainment.

## A five-slot check by hand

For $n=5,k=2,L=2$ the sampler gives these weights out of 25.

| Checked pair | 13 | 14 | 15 | 23 | 24 | 25 | 34 | 35 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Weight | 2 | 4 | 4 | 3 | 3 | 4 | 3 | 2 |

Slots 1–3 see no bits. Slot 4 sees the first bit and is checked with probability $4/10$ or $6/15$. Slot 5 sees two bits and is checked with probability $4/10$, $4/10$ or $2/5$. All equal $2/5$. Uniform sampling over **all** pairs at the same lag instead gives two-block safety $8/25$. Both use precisely two checks and serve all five valid entries.

With fixed batches, attaining $2/5$ needs a batch of five, so the first result waits four further decisions. Rolling disclosure reduces the worst delay to two. Posting timing, queue state or other side information that distinguishes still-hidden bits can invalidate the proof.
