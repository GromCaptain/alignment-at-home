# When one person can decline inside a cooperating block

[Control design](design.md) · [Exact optimization](individual.py) · [Finite monitor](monitor.py)

A custodian might be able to verify most of a block independently while still needing individual evidence for some places. A person can decline even when the custodian cooperates. If that absence can cause the custodian to **understate** occupancy, the ordinary vacancy certificate is invalid. The same issue arises if records of some occupied places can be moved out of a selected block after the audit draw. A capacity-sized refusal and a one-person omission do different damage.

This extension requires an external bound $K$ on the total number of occupied places understated in the *sampled, cooperating* blocks. It does not impose a quota on people who decline. For example, an independently fixed allocation of at most $K$ places lacking a service-side reconciliation in the selected blocks would suffice, even if everyone in those places declines. A count of reported refusals cannot detect people whose refusal erases that count. If no such bound exists, use hard capacities or the [impossibility result](identification.md#an-observation-that-can-disappear-completely). If every place needs a personal receipt, this extension will usually be vacuous.

## Exact ambiguity with two kinds of withdrawal

Keep the empty-reserve plan, exact draw frequencies, and $B$ control invitations. Allow at most $R$ whole-block refusals, and independently at most $K$ understated places in cooperating sampled blocks. Remaining cooperating places would certify zero on plan. In type $j$ let $x_j$ be the selected population capacity hidden by whole-block withdrawal and $y_j$ the number of individually understated selected places. The maximum compatible number of hidden cases is

$$
P(p)=\max\sum_j(x_j+y_j)/p_j
$$

over nonnegative variables satisfying

$$
\sum_j x_j/c_j\le R,\quad \sum_j y_j\le K,\quad
x_j+y_j\le N_jp_jc_j .
$$

Inverse selection factors recover the population scale. The last inequality prevents double-counting the same capacity. An upper calculation on observed data starts with returned capacity bounds, fills withheld blocks and allows the missing $K$ sampled units in the returned blocks at their respective inverse weights. On the favorable plan the total is bounded by the displayed optimization. For the converse fix the affected masses before the exact-frequency draw. In one world they are vacant. In the other, occupy full blocks of total selected mass $x_j$ and fill $y_j$ additional selected places in the remaining fraction. The same blocks decline in both worlds. The second group of places goes unreported in the occupied world. Public capacity ceilings, received bounds and refusal counts agree. Fractional block masses are allowed. The sharp welfare condition is $P(p)/n+\delta/g\le1/68$ with the [same donor construction](design.md#a-population-bound-and-a-matching-alternative).

For arbitrary finite classes the dual optimum is the minimum over $u,v\ge0$ of

$$
Ru+Kv+\sum_jN_jp_jc_j\max(0,\ 1/p_j-u/c_j,\ 1/p_j-v).
$$

These dual variables price a block refusal and an individual understatement. The remaining term buys unavoidable capacity at each type. Linear programming duality applies to a feasible bounded primal. The piecewise-linear dual can be minimized by checking corners from the axes and $u=c_j/p_j$, $v=1/p_j$, $u=c_jv$. The code also solves tiny primal instances by enumerating their vertices independently.

## Designing the draw

When type capacities do not constrain the maximizing concealments, the cost is $R\max(c_j/p_j)+K/\min p_j$. The two maxima can occur at different types. In the absence of saturation the optimal probabilities for this expression are proportional to $\max(c_j,z)$ for a common positive floor $z$.

To see this put $v=\max(c_j/p_j)$ and $z=v\min p_j$. Then $c_{\min}\le z\le c_{\max}$, each $p_j\ge\max(c_j,z)/v$, and $v\ge S(z)/B$ where $S(z)=\sum N_j\max(c_j,z)$. Taking $p_j=B\max(c_j,z)/S(z)$ attains this bound when all are at most one. Minimize $S(z)(R+K/z)/B$ over $z$. Between consecutive capacities $S(z)=N_{\le}z+C_>$ with $N_{\le}$ the number of blocks below or at the floor and $C_>$ the total capacity above it. For positive terms the interior minimizer is $\sqrt{KC_>/(RN_{\le})}$. Check the endpoints as well. If a resulting probability exceeds one or the two concealment budgets exhaust a type, the original finite-capacity optimization is relevant. The formula for the unconstrained cost alone does not establish a global optimum against saturation.

**A case where both simpler policies fail.** Per $n=100{,}000$ registered cases keep 9,000 blocks of capacity one and 1,000 of capacity 11. Make 1,000 control draws. Allow $R=4$ whole-block refusals (0.4% of invitations) and $K=44$ individually invisible sampled places (0.044% per registered case). Group-question refusal is 0.5%, leaving room for 720.59 hidden cases at exact frequencies.

| Policy | Low and high selection probabilities | Maximum hidden | Compatible alternative group loss | Uniform certificate on plan |
| --- | --- | ---: | ---: | --- |
| Equal probability | 10%, 10% | 880 | 15.509% | No |
| Proportional to capacity | 5%, 55% | 960 | 15.762% | No |
| Both forms of withdrawal | 1/12, 1/4 | 704 | 14.947% | Yes |

For a global optimum here, write $p_{\rm low}=q$, $p_{\rm high}=1-9q$. On $[.05,.10]$ use all block refusals on high units and all individual omissions on lows, with ample capacity. The objective is $44/(1-9q)+44/q$, minimized at $q=1/12$, giving $704$. Below .05 the individual budget alone hides at least 880 low places. Above .10 use both budgets on highs to hide at least 880 (or the full type if the rate is tiny). A zero rate hides the whole corresponding type. Thus the middle solution is globally optimal in this model. Adding 750 registered loss transfers gives the rates in the table. The construction permits truthful full return whenever disclosure is independent of the missing individual.

## A finite bound when the individual allowance is justified

Use `--unit-rate 44/100000` with the [joint monitor](monitor.md). At each prefix this allows at most $\lfloor 44n/100000\rfloor$ sampled places of understatement among the cooperating blocks. This is measured in occupied places per **registered case**. It is separate from the optional whole-report error share and from both refusal counts.

For an observed upper value $b<c$ and stake $\eta$, let $\ell(b)$ be its contribution to the cost, either $-\log(1-\eta b/\pi)$ on a used stratum or $\eta b$ for a deterministic charge. By convexity the increase for $d\in[0,c-b]$ omitted units is at most $d[\ell(c)-\ell(b)]/(c-b)$. Fill the largest such slopes first up to the unit allowance, respecting their multiplicities. The count-only bound can increase by at most the number of understated units. If separately allowing entire invalid reports as well, the program adds both conservative repairs and clips at total physical capacity plus the off-frame cap. The repairs may overlap, costing precision. No proof of a false vacancy is used as evidence against the person.

On the empty-reserve plan, all nonwithdrawn bounds are zero, so a sufficient power calculation can charge every allowed extra unit at $\max_j \ell_j(c_j)/c_j$ before converting from log cost to a count. In the 704 example the margin is narrow. [power.py](power.py) gives **2,616,015,437** registered cases as a sufficient size for the implemented prefix certificate, before rounding to a feasible endpoint. This is a conservative planning bound, not a practical sample recommendation. The two competing designs already lose at exact frequencies, independently of this finite bound.
