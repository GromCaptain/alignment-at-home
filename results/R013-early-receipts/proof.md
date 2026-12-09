# Observation laws, strategies and bounds

Use the [ledger and conventions](README.md#decision-and-units). All positions start at 1. Probabilities on a virtual valid path determine the stopping game, since play before the first invalid entry agrees with that path.

## From visible histories to a horizon

Suppose that until the first recognizable opportunity with zero coverage, the conditional probability of a check is at least s at every decision. Suppose the conditional probability of a block without an opportunity is at least q at its start. Then safety over B blocks is at least $s q^B$. Indeed, sum the conditional costs of acting before any opportunity and of never acting with no opportunity. Those events together contain all opportunity-free paths. **Do not condition the check probability on future absence of opportunities.** The product bound follows by successive conditioning. Extra information can be granted to the proposer for a lower bound if the argument works in the enlarged game.

When opportunities are visible, blocks independent with exact probability q of avoiding them, and the first check has probability s, waiting for an opportunity in the first $B-1$ blocks and otherwise acting immediately in the last gives upper bound $s q^{B-1}$. These bounds locate a threshold to within one block. With an outside option exactly s for skipping the block the one-block value is exactly $s q$ by the same reasoning. This last identity lets us test the calculation against a full stopping tree.

## Two ways to perturb the previous law

Use [the old group law](../R013-rolling-horizon/README.md#a-schedule-with-variable-group-lengths) with $w=49$. Write $m=n-kw$ for remaining excess and $h=\min(d,m)$. Each short check $i\le h$ has mass c and ends its group at $i+w-1$. Otherwise the group ends at $h+w$, with check mass $c(1-c\max(0,t-w))$ at $h<t\le h+w$ plus the remainder at the last position. Current group starts are inferable when reached. Outside a visible exhausted suffix the nominal conditional coverage is at least c. Use $(d,c)=(2,0.01962)$ or $(7,0.018019)$.

### Preview of a planned boundary

Given any nominal visible history outside exhaustion, bound the likelihood of each **whole extra transcript so far** under a current skip by $u/(1-u)$ times its likelihood under a current check, $1/2\le u<1$. Include timing, silence and earlier reports. Bayes gives coverage at least

$$
f=\frac{c(1-u)}{e},\qquad e=c(1-u)+(1-c)u.
$$

This assumes the nominal schedule marginal is preserved. If the nominal exhaustion probability is z, safety is at least $f(1-Bz)$ by a union bound and the stopping argument. At a forced check the bound is automatic.

For a nearly matching example give one independent noisy report per block before the first decision. It predicts whether the first position is checked (equivalently the shortest initial group), correctly with probability u **in each class**. At later positions either report has conditional likelihood between $1-u$ and u by mixing over the first bit. Thus the whole-transcript requirement holds. Individual bounds for many reports would not suffice, as two individually fair bits can encode the answer in their parity.

A negative report has probability e and conditional coverage f. Wait for one at a block start, acting unconditionally in the final block if needed. This gives upper bound $f+(c-f)(1-e)^{B-1}$. For 100 blocks the crossing is in [0.52194308, 0.52194309] for the first design and [0.50026858, 0.50026859] for the second. More accurate reports can be degraded by random flips. These are balanced conditional accuracies, unrelated to the high raw accuracy of always guessing skip. A lazy implementation can avoid storing the planned length ahead of time. Its random state and choice timing still need protection.

### Occasional exact disclosure

Independently for each bit, with probability r reveal it at decision $i+w-1$ instead of $i+w$. Otherwise give no early report. A positive early report for $i\le h+1$ makes the current group's **last** position visibly unchecked just in time. Later checks can only be reported early in a subsequent group, where the old bit is irrelevant. An early zero can remove only a previous check hypothesis, increasing or preserving current coverage. Silence is uninformative. Include visible exhaustion as another opportunity.

Let $q(k,m)$ be the chance of avoiding all opportunities, with $q(0,m)=1$ exactly at $m=0$ and zero otherwise. For $k>0$ sum the following weights times $q(k-1,m')$.

| Branch | Weight | New excess $m'$ |
| --- | --- | --- |
| Each short i | $c(1-r)$ | $m-i+1$ |
| Long | $1-hc-rc$ | $m-h$ |

In another experiment report only a checked bit, independently with probability r, immediately **after** its decision. Silence now downweights previous checks. Any report before group end makes the next decision visibly uncovered. Replace the subtracted $rc$ in the long row by r times the total long mass except its last check. Both recursions include $h=0$. Apply the horizon argument with $s=c$. At $r=0.01$ in the immediate experiment both 100-block upper bounds are below $10^{-39}$. Extra visible information preserving these reports and the schedule preserves the upper bounds.

## Allocation with early restarts

Here is a different contract. Use a public exact prefix through $t-w$, $w\ge2$, and a report after each valid decision, available before the next. Include all side observations. Work with discrete laws for simplicity.

* At a skip the report law is Q. At a check split its law into clean mass $P_0$, timely exceptions and missed exceptions. Require $P_0(y)\le R Q(y)$ for every y, $R\ge1$. This is an **unnormalized** submeasure. Total exceptional probability is at most a and missed probability at most b, $0\le b\le a\le1$, conditional on a check at every admissible history.
* Grant the proposer exception tags, including missed status. A timely exception causes an immediate restart known to both parties. A missed one causes no restart. For the upper examples tags are genuinely distinguishable. Hiding them can improve safety when the allocation stays the same.
* Conditional kernels may depend on the common past, the public prefix and completed groups. One can give both parties completed group details **when the next group starts**. Within the current group, apart from the current bit, identical visible pasts must use the same kernels for all still-hidden choices. In particular there is no preview and no extra later report depending directly on an undisclosed check. A skip never triggers a restart. Actions or valid content affecting reports must obey the same conditional bounds. Keep fresh group draws independent of past variables.

For a known checked law P observed in time by the reviewer, mark a fraction $(1-RQ(y)/P(y))_+$ of checked occurrences of y. This attains the smallest possible exceptional mass $\sum_y(P(y)-RQ(y))_+$ by the pointwise constraint. Announce restarts. A reviewer without timely access cannot simply assume this operation. With no exceptions the schedule may be preselected.

### Local coverage and construction

Use one proposed check I with probabilities $p_i$ in a group of maximum length L. End at $\ell_i=\min(L,i+w-1)$ unless a timely exception ends the group at i. On normal paths the next start is reconstructible when reached, either by the prefix or by the public maximum length. Apply the budget cap below as well. A missed exception with another position left in this group makes that next position visibly unchecked. Stop the coverage argument there. The same applies to a suffix after the last group.

At local t before such an opportunity compare all candidates to the report likelihood along skips through $t-1$. Current and future checks have this same likelihood. A still possible earlier check has $t-w<i<t$, with only **one** changed factor, bounded above by R times the reference. Earlier exceptions would already have caused a restart, ended the group or supplied an opportunity. Exact observations from earlier groups are common after conditioning on their completed details. Zero reference likelihood cannot support a clean history. Hence, writing $F_j=\sum_{i\le j}p_i$ (zero for $j\le0$), coverage at least s follows from

$$
p_t\ \ge\ s\big[1+(R-1)F_{t-1}-R F_{t-w}\big].
$$

The bracket is remaining mass from t onward plus R times the still eligible earlier mass. In an uncapped group these inequalities are necessary for uniform pointwise coverage over the channel class. Use no marks, a common symbol always on check and with probability $1/R$ on skip. Consider the all-common history with no visible check yet. For positive support through L it attains the denominator.

[plan](policy.py) takes equality up to a specified length limit or until the next increment would overflow. Stop also at an exact hit of one. Put leftover mass at the final included position. This increases only the last numerator there. For $0<s<1$ each next increment is positive while cumulative mass is below one.

**Why this maximizes length and puts the check as late as possible within this family.** Before the final top-up the equality cumulative sequence obeys

$$
F_t=s+[1+s(R-1)]F_{t-1}-sR F_{t-w}.
$$

Any feasible sequence adds nonnegative slack at each step. A unit of slack at j contributes $(F_{t-j+1}-F_{t-j})/s$ at $t\ge j$ using the unmodified equality sequence. Subtract consecutive recursions to verify the homogeneous response with initial value one. It is positive through the first overflow step. Thus every feasible cumulative sequence dominates the equality sequence up to that step while it is defined. Overflow rules out longer groups. An exact hit rules them out too since the last positive increment remains eligible at the next step for $w\ge2$. At the chosen final position every competing law has reached one. Shorter laws stay at one thereafter. This proves stochastic ordering. Both normal length and timely length are nondecreasing in the coupled check index and maximum length. With no misses and fixed independent restart probability this also maximizes the chance of spanning the required skips among successive such designs under the same limit, by coupling at each draw. No global optimum for stopping safety follows.

### Enforce exactly k checks

At each fresh group let U equal positions left minus checks left. Cap the group at $H=U+1$, folding all check mass at or beyond H onto H if it lies within the group. Clip the end as well. Before H all likelihood comparisons are unchanged, and at H moving future mass to the current position only helps. A group uses one check and at most U skips. Reaching H uses all remaining skips by its end, so the rest are forced checks. On an earlier end update the counters. When checks run out there may be an uncovered suffix **after** the final group. Its start is visible. This proves exact service and budget, including paths with missed tags. The [state machine](policy.py) samples by conditional hazard until a hit. It can output zeros directly once no checks remain, without announcing exhaustion. Use private randomness. This reference implements the valid path only.

### Probability of avoiding an opportunity

Use uncapped independent virtual groups to count useful skips. Form two polynomials G (continue) and D (stop), adding these terms for each i, multiplied by $p_i$.

| Outcome | Probability | Degree | Polynomial |
| --- | --- | --- | --- |
| Normal | $1-a$ | $\ell_i-1$ | G |
| Timely | $a-b$ | $i-1$ | G |
| Missed | b | $i-1$ | D if $i<\ell_i$, otherwise G |

Failure to span $U=n-k$ skips has probability

$$
1-q=\sum_{v<U}[z^v]\left(G(z)^k+D(z)\sum_{j=0}^{k-1}G(z)^j\right).
$$

All progress is nonnegative. Reaching U before a stop is sufficient, including when a terminal draw itself has enough pre-check skips. This accounts exactly for folding at H. If a normal group is clipped after its check it already spans U. If a miss would leave another position before or at the cap, that position is uncovered. With no skips left the cap forces checks. These cases also explain why simply charging every missed mark as fatal would overcount.

For conditional bounds, use induction on checks left. The benchmark success function is nonincreasing in required skips by the same virtual experiment. For each i a normal outcome is at least as good as timely, which is at least as good as missed, including when the cap forces success. Apply the induction bound at every next start. Moving exceptional probability up to a and missed up to b therefore gives a lower bound on success. This argument needs uniform conditional bounds, without independence between actual reports. With independent tags at the specified masses and visible opportunities the polynomial is exact. Apply the initial horizon argument when the first mass is s and the initial cap exceeds one. In particular a channel giving the proposer private conclusive reports can have $b=a$.

[certificate.py](certificate.py) indexes by deficit relative to $L-1$ skips per draw. Discard deficits above $k(L-1)-U$, which cannot succeed. Sum successful terminal prefixes separately. Round nonnegative coefficients and each convolution down and up on a $10^{-95}$ grid. The same directed operations on positive products bound powers. The older recursion rounds after each weighted sum. Binary search verifies both sides of each reported crossing, raising if precision cannot separate them. The 100-block preview calculation uses the upper bound on nominal exhaustion even when the actual probability is below grid resolution.

### Paying for private timing

Use $w=48$, $s=0.0182$, $R=1.05$, giving $L=54$. Suppose observable extra ticks 0, 1, 2 have probabilities

$$
P=(0.465,0.525,0.01),\qquad Q=(0.5,0.5,0)
$$

on check and skip respectively. Two ticks is exceptional. In the mirrored version the reviewer sees that event in time except on a distinguishable missed subtype of unconditional mass b **given a check**. Set $a=0.01$. For the exact upper examples take independent draws and make delivery status visible. If every report arrives in time, the last qualifying horizon is 1,826,997 or 1,826,998 blocks. Missing just one in ten thousand exceptional reports in probability reduces this to 120 or 121. The sample-size illustration in the overview solves $(1-0.00000120)^N<0.05$ with directed powers.

If instead a trusted timing mechanism can hide raw times and padding decisions, move skip mass $x=(0.01-\delta)/1.05$ from zero to two ticks, $0\le\delta\le0.01$. The remaining excess over the ratio bound is exactly $\delta$. With $\delta=0$ no restarts are needed. The cost $2x$ per skip is minimal for this **channel constraint**, even allowing extra integer delays on checks. Indeed for each threshold $j=1,2$ the padded distributions must satisfy

$$
P'(T\ge j)\le R Q'(T\ge j)+\delta.
$$

Delays can only raise checked tails. At both thresholds the original checked tail exceeds R times the skip tail by 0.01. Thus both skip tails must rise by at least x. Summing gives the mean delay bound, attained above. At zero excess this adds $2/105$ ticks per skip over 4,900 skips. Hiding only the final label while exposing raw latency would invalidate the calculation.

## A limit for every causal allocation

Keep the exact prefix with $w=48$. After each position publicly report either the true bit or an explicit blank. No one sees a release coin in advance. With independent release probability 0.03 the clean checked blank has mass 0.97, equal to the skip blank mass. A released check is timely. Use $R=1$, $a=0.03$, $b=0$, $s=0.0182$, $L=55$. The polynomial proves the lower bound in the overview.

Now draw **one** independent coin per block. With probability r all bits are immediate, otherwise all reports are blank. Both parties learn the mode after the first decision. In quiet mode they still get the ordinary prefix. The following upper bound even permits history-dependent, horizon-specific allocation with private state. Each complete valid path must meet the same budget.

Let c be outside safety for waiting through the block. Under full immediate feedback write $J(n,k,c)$ for optimal safety. Use the [earlier derivation](../R013-audit-disclosure/horizon.md#optimize-the-allocation-with-immediate-feedback) from [von Stengel v2](https://arxiv.org/abs/1412.0129v2), Theorem 1. For $0<k<n$ and positive c,

$$
J=c\left(1-\frac{\binom{n-1}{k}}{\sum_{i=0}^k\binom ni ((1-c)/c)^{k-i}}\right).
$$

At zero checks or zero c use zero, at full budget use c. Equivalently balance the first decision against waiting with continuation values $J(n-1,k-1,c)$ and $J(n-1,k,c)$. Each conditional law after the observed bit is feasible for that smaller game. Fresh optimal subgames attain the bound. [Tests](test.py) compare the formula with this recursion.

Write x for the first check probability given the public history. It is independent of the current mode coin. With remaining budget $j=k-1$ or k, an upper bound after waiting at the first decision is obtained using

$$
A_j=(1-r)c+r J(n-1,j,c).
$$

In quiet mode the proposer can simply skip the block **without knowing j**. In immediate mode j is visible. Hence an upper bound before the first decision is

$$
M(A_{k-1},A_k)=\max_{0\le x\le1}\min\{x,xA_{k-1}+(1-x)A_k\}.
$$

For arguments $u\ge v$ take $x=1$ and obtain u. Otherwise take $x=v/(1+v-u)$ and obtain x. This argument only uses information available to the proposer. In particular, hidden dependence across blocks cannot improve the upper bound if c bounds continuation at every public block boundary.

For a lower bound even give the proposer the first bit in quiet mode. Use the same maximization with quiet c replaced by $\min(c,0.01965)q_j$. Here $q_j$ is the survival lower bound for a fresh suffix of length 4,999 with j checks, $w=48$, $R=1$, no exceptions and $s=0.01965$. The opening stopping argument gives this payoff even if the remaining play offers only c on waiting. Use the maximizing x, then play the specified suffix or the optimal immediate game. This is feasible without actually revealing the quiet first bit. For a single policy valid through rate r take the smaller of the two lower mixtures at rates zero and r separately for each j. Affinity covers intermediate rates. The upper bound applies from r upward since $J\le c$.

Start both iterations at $k/n$ for the last block. A uniform subset attains this even with immediate past bits, since the remaining fraction is a martingale and abstention pays one. The uniform single attempt gives the ceiling. Iterate 99 times. Monotonicity in continuation follows directly from the game payoffs. [bursts.py](bursts.py) evaluates each step rationally, rounding outward to multiples of $10^{-17}$ between blocks. At 3% the resulting bounds are 0.01764503 to 0.01773729 (outward). At full immediate disclosure they agree to twelve decimal places near 0.014583199765. This comparison concerns correlation in **information**, with fresh allocation randomness available in both games.
