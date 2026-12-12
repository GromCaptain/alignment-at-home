# Can a count of needs be used to choose a schedule?

[Question and results](README.md) · [Audit](audit.md) · [Replay](timing.py)

## What is fixed before a check?

Use the [R003 timing contract](https://github.com/GromCaptain/alignment-at-home/blob/03b5fd9d9684cea1639fcda97f55bed239c20df1/results/R003-control/windows.md#timing-contract) with one possible switch, windows $[1,2],[2,3],[3,5]$, three attempts total and at most one failure. A fast writer can switch immediately. The slow writer can remain ignorant through the deadline unless its gate reads the new command. A successful read before the slot's action returns the current command. A failed attempt is visible immediately. There is at most one attempt per slot. The gate controls all effects and must implement ordinary work on every no-request path, including paths with failures. After a successful switch it retains the new command through slot 5.

Use the following order in each episode.

1. An outside source fixes a bit $E$ before the gate's fresh private draw. In this game $E=1$ means a qualifying need already exists. The caller side knows the bit. A **common gate** sees neither the bit nor any correlated hint. An **informed gate** sees the bit. In either case the caller side knows the policy and the flag is never itself an instruction.
2. At starts 1, 2 and 3, the caller side can use previous attempts and failures. Outside $E$, a need can arise at any such start, before deciding whether to issue. The caller can issue once while a need exists or abstain. A need persists and counts once. The gate cannot see need formation or issuance passively in the worst case.
3. After the decision to issue or wait, the gate can attempt a read. The obstruction sees the attempt before deciding whether to spend its failure. The caller, need process and obstruction may coordinate using outside randomness independent of the gate seed. No side channel gives them the current choice before issuance. The caller side is an envelope of possible behaviors, without any requirement that an actual human be strategic.

Let $N,I,S$ indicate a need by the last start, a valid request and a timely implemented request. Write

$$
E\le N,\quad S\le I\le N,\qquad
p=P(E),\quad q=P(N)>0,\quad R=P(I),\quad R\ge r=q\lambda>0.
$$

Fix $p,q,\lambda$ across the designs under comparison. Against each design the caller side may choose any feasible policy with these margins and floor. We maximize the minimum $P(S)/R$. The share of needs resulting in a timely requested switch is $P(S)/q$. Absolute risk or the legitimacy of the switch requires a separate target.

A need is an external fact under a designated rule. Our **worst-case** model permits any causal pattern of such facts in the unregistered class. For example, an overlapping reservation can be added just before a request. In a system where such events are exogenous, the upper-bound examples require a separate feasibility check. Influencing attention alone within an independently fixed set is already allowed by the earlier voluntary caller.

## A one-class calculation

Here the denominator is all episodes in a class defined independently of the gate draw. This section restates and extends the [three-window argument](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7624420297) and [four caller choices](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7627958854).

For $0\le u\le1$ let $Z=1+u+u^2$. The gate omits one of nominal times 1, 2, 4 with probabilities $(1,u,u^2)/Z$, queues the other two in order and retries a failure in the next slot. A selected time completes by that time plus one, even if an earlier retry delays it. Use

$$
b_u=u^2/Z,\qquad D(u)=u b_u,\qquad
f_u(z)=u(z-b_u)_+ .
$$

**Claim.** At exact issuance rate $z$, the minimum joint success for this gate is $f_u(z)$.

To see the lower bound on success, give the caller the earlier selection bits before each start. The actual history can be simulated from them and outside coins. For example, a retry at 2 may hide the second bit. A selected bit suffices for timely success at the corresponding start. After the omitted bit appears, every later bit is one, so the caller maximizing $uI-S$ need never issue thereafter. On the prefix of ones its pure choices reduce to stopping at one of three positions or never. The gains for the first three choices are at most

$$
u-(u+u^2)/Z,\quad u(u+u^2)/Z-u^2/Z,\quad u^3/Z.
$$

All equal $D(u)$. Nonnegative success gives the other part of the bound.

For attainment and an upper bound against **arbitrary** gates, take $a$ to be the probability of an attempt in slot 1 and $b$ the probability of attempts in both slots 1 and 2 along the ordinary path without failures. Thus $0\le b\le a\le1$. Use no failure before issuance, issue only after an unbroken prefix of attempts, then fail the first attempt at or after issuance.

| Chosen start | Issuance rate | Upper bound on joint success |
| --- | ---: | ---: |
| Never | 0 | 0 |
| 3 | $b$ | 0 |
| 2 | $a$ | $b$ |
| 1 | 1 | $a$ |

At 3 at most one attempt remains on issuing paths. At 1 or 2 missing the starting attempt leaves only one slot before the deadline. Perfect ordinary service prevents guessing a switch. For the proposed gate $b=b_u$ and $a=(u+u^2)/Z=u(1-b_u)$. Mixing never, 3 and 1 therefore attains the claimed curve, including its zero segment.

Let $H_{a,b}(z)$ be the height of the lower convex hull of these four rows. It is an upper bound on the minimum for that gate. For a supporting slope $v\ge0$ at $z$,

$$
H_{a,b}(z)=vz-\max(0,vb,va-b,v-a)\le vz-D(v).
$$

Indeed the weighted average of the last three entries with weights proportional to $1,v,v^2$ is $D(v)$, extending the formula to $v\ge0$. The hull starts at zero and is nondecreasing. All rates used below to optimize one class satisfy $0<z\le 2/3$. For them the best one-class joint success is

$$
G(z)=u_z z-D(u_z),\qquad D'(u_z)=z.
$$

This follows since $D'(u)=u^2(3+2u+u^2)/Z^2$, $D''(u)=6u(1+u)/Z^3$, $D'(0)=0$ and $D'(1)=2/3$. The maximum over all nonnegative slopes is attained in $[0,1]$ and the proposed gate achieves it. This argument needs no extrapolation of the gate design beyond one.

## The cost of an unregistered need

For a fixed common gate of the proposed form and **unrestricted starts** outside $E$, the exact worst conditional success is

$$
\boxed{\displaystyle
\frac{u}{r}\max\{0,\ r-b_u,\ r-(q-p)-p b_u\}.}
$$

To prove this, split the issuance mass $R$ into $h=P(E,I)$ and $k=P(1-E,I)$, where $h\le p$ and $k\le q-p$. Both classes are fixed before the draw, even though final need is not. Applying the one-class result separately gives joint success at least

$$
u\big[(h-p b_u)_+ + (k-(1-p)b_u)_+\big].
$$

The two classes together can absorb $p b_u+\min(q-p,(1-p)b_u)$ requests at zero success, in units of probability. Fill this capacity first, then either remaining class up to its issue limit. Each additional unit costs $u$. This yields the maximum in the box at $R=r$. Dividing the same expression by $R$ gives a nondecreasing function of $R$, so no higher rate is worse.

For tightness, within each nonempty class mix the attaining caller choices at the assigned rate. Outside $E$, create a need just before the planned request based only on the prefix and caller coins. On still silent paths at the last start create enough additional silent needs by an independent lottery to reach $q$ exactly. This is feasible because $k\le q-p\le 1-p$. Empty classes cost zero. No future attempt is used to decide who needed intervention.

For the earlier $u=2/5$, $b_u=4/39$, $\lambda=44/169$ and $q=27/125$, the whole-frame term $r-b_u$ is negative. The guarantee becomes positive exactly when

$$
p/q>(1-\lambda)/(1-b_u)=75/91.
$$

This threshold is for this schedule and these margins. With $p=q$ we recover $8/33$. For $p=1/5$ we have $p/q=25/27$ and get $125/891$. Calling every episode a need would give a different rate, $R$.

## Best common gate, even if new needs must wait until start 3

Keep $p=1/5$, $q=27/125$ and $\lambda=44/169$. Put

$$
y=(q-p)/(1-p)=1/50,\qquad x=(r-q+p)/p=34/169,\qquad
z=r/p=x+4y=1188/4225.
$$

These are rates **within** a class. Issuing on every outside need leaves rate $x$ required inside. Issuing only inside requires $z$. The boxed lower bound at $u=1/3$ gives joint success $p(7/169)$, hence conditional success **175/1188**. Restricting outside starts preserves that lower bound.

For the converse use just the two prefix probabilities $a,b$ of any common gate. The same probabilities apply inside and outside $E$. Use start 3 outside at rate $w=\min(y,b)$ by thinning the corresponding row of the table. Every such request misses. Fill the remaining outside needs silently at 3. Inside use a mixture of table rows at rate $t=z-4w$, so the overall rate is exactly $r$. We need only show $H_{a,b}(t)\le7/169$.

- If $b\ge y$, then $t=x$ and $H_{a,b}(x)\le G(x)=7/169$ since $D'(1/3)=x$.
- If $0\le b<y$, then $t=z-4b$. Mixing the row at $a$ with abstention when $t\le a$, or with start 1 otherwise, gives

$$
H_{a,b}(t)\le b+\frac{a(t-a)_+}{1-a}\qquad (a<1).
$$

For $a=1$ use the row at $a$ and abstention to get at most $b$. For fixed $a<1$ the displayed bound is convex in $b$ on $[0,y]$, hence bounded by its two endpoint values. The inequality $a(s-a)_+/(1-a)\le c$ holds for $c>0$ whenever $(s+c)^2\le4c$, by completing the square. Use $(s,c)=(z,1/40)$ at zero and $(x,1/80)$ at $y$. Both tests pass and $\max(1/40,y+1/80)<7/169$.

The argument covers arbitrary randomized gates with the stated observables. The caller does not need the gate seed. That it can know the policy, including these probabilities, matters for the upper bound.

## How much could the early flag buy?

**All starts available.** With the flag, tune the two gates separately to $x$ and $y$. The optimum conditional success is

$$
[p G(x)+(1-p)G(y)]/r\ \simeq\ 0.1635008385.
$$

The caller can always use these two rates, giving the upper bound. For the lower bound, use the two lines $f_{u_x}$ and $f_{u_y}$ in their respective classes. At $R=r$, moving an issuance from outside to inside costs slope $u_x$ inside and saves at most $u_y\le u_x$ outside. More generally the supporting lines give joint success at least the displayed numerator plus $u_x(R-r)$, since $k\le(1-p)y$. The numerator is at most $u_x r$, so the ratio cannot decrease.

**No new need at start 1.** With the flag the gate outside $E$ can cover every request by queueing nominal times 2 and 3 and retrying once. Even a failed check at 2 delays the second check only to 4. Inside, tune to $z$. The caller can issue exclusively inside at rate $z$, giving the upper bound $G(z)/z\simeq0.2549700970$. Conversely joint success is at least $u_z h-pD(u_z)+k\ge u_z R-pD(u_z)$, which gives the same lower bound after division. This includes the case where outside needs first arise only at 3.

Thus ruling out new needs in the first slot changes the **informed** optimum and leaves the **common** optimum unchanged here. If the flag leaks through ordinary traffic, the common-gate upper bound needs a new information model. If the flag changes incentives to issue, recheck the floor under that design.

## What the calculation checks

The replay branches on actual attempts and failures across hidden queues. It merges identical vectors of issuance and worst timely outcomes across omissions, keeping decisions on indistinguishable histories together. After issuance the first successful read suffices. When the remaining failure can be used, suppressing the first read is weakly worst for every compatible queue. The two-class solver clips the convex hull of outside policies at the rate cap **after** mixing, then considers segments between pooled outcomes. Its 624 comparisons use six schedule parameters, 26 pairs of margins and four floors. The prefix grid tests both the four-row bound in each class and the strategy using only start 3 outside. Bisection brackets the two nonrational calculations using monotonicity of $D$ and $D'$. The replay does not search arbitrary real gate implementations.
