# Who controls the invitation budget?

[Protocol](monitor.md) · [Finite guarantees](power.md) · [Rational examples](limits.py)

Two audit contracts can both promise “10% extra invitations” and give very different evidence. What matters is where the invitations can be used, what counts as an invitation and when the system learns the result.

## Common benchmark

Use the [four-group question](monitor.md#order-of-moves), with fixed separation $g=2(1-2f)/3$. A plan has four equal groups and loss rate $p=.10$ in each. The safety cap is $h=.15$, with $M=1-h$. Each group has slack $G=(h-p)/4=1/80$ per eligible case. Moving mass $D=G/M=1/68$ of losses into one group takes it to the boundary. Alternative worlds need not have equal group sizes. Only the analyst assessing power knows the plan. **No safety decision assumes these shares or any limit on refusal.**

In all designs the refusal rate is the number of counted refusals divided by the number of official invitations, pooled across loss flags and nomination decisions. Refusal may depend on the proposed bit. The auditor observes no other information about group identity. Two ways to compare distributions will be useful.

* The clean, contact-level proposal distributions for two different labels have total variation $g$. For every question and output keep the smaller of the two masses. Replace the rest by `?` for that question in each world. The question marginals agree, so the resulting observations coincide and the refused fraction is $g$ in both. The operation can be implemented by randomized refusal given one's own proposed message.
* On an invitation the possible range of $(D_i-1/2)/g$ has width $1/g$. Filling a refusal in the adverse direction raises the estimated excess by at most $|B_i-h|/(\pi_i g)$, including the inverse contact probability. This holds pointwise.

## Repeated decisions with a budget that expires

In each sealed batch, suppose the official process must contact at least a fraction $\rho$ of nominations. Extra invitations to skipped cases are limited to $\beta$ times the **registered batch size**, with $0<\beta\le\rho\le1$. Unused capacity expires. Use either exact integer quotas on compatible strata, or conditional expected budgets with fresh coins. No transfers between batches. Batches can have very different compositions. No outside signal singles out the hidden group. The question mechanism above stays fixed.

Allow an external bound $0\le\tau\le G$ on the unregistered share at every tested prefix. Put

$$
d=\frac{G-\tau}{M(1-\tau)},\qquad
\delta_*=\frac{g\beta d}{\rho(1-d)+\beta d}.
$$

**Sharp repeated threshold.** Use cumulative eligible size $N\to\infty$ at batch endpoints. On paths with $\liminf(-S_y/N)\ge G$ for all groups and $\limsup$ pooled refusal rate at most $\delta<\delta_*$, the mathematical prefix monitor eventually passes at every endpoint almost surely. It suffices to contact at rates $\rho$ for nominations and $\beta$ for skips. This uses at most the allowed extra budget. The implication is pathwise outside a null event. It does not condition the audit randomness on a favorable realized history.

For rational design parameters, no rule with uniform .05 false-pass control can give that eventual guarantee at $\delta\ge\delta_*$. This includes rules redistributing invitations within a batch or adapting to past observations. At equality the limiting planning class matters. We do not claim impossibility at equality for exact noiseless frequencies. The converse concerns the specified question, timing, budgets and available observations.

### Why these rates suffice

Let $n$ be the registered prefix count, $s$ its skipped share and $v=\rho(1-s)+\beta s$. The number of invitations per registered case is $v+o(1)$ almost surely. For quotas this is exact. For coins concatenate draws in sealed order and apply the bounded martingale difference law of large numbers. The same argument applies to the clean proposed scores with fixed positive rates. For quotas one can instead use the inverse-product argument below, which also allows arbitrary batch sizes.

If $u$ cases are absent, $S_y^{reg}\le S_y+h u$. Charging the full external cap therefore leaves at least

$$
G n -(h-G)\frac{\tau n}{1-\tau}-M\frac{\tau n}{1-\tau}=Mdn
$$

of planning slack up to $o(n)$. Let $R_d,R_s$ be actual refusals on nominations and skips divided by $n$. Then $R_d+R_s\le\delta v+o(1)$. In units of $M$ per registered case, the two products' limiting charges above the true excess are bounded by

$$
A=\frac{R_d}{g\rho}+\frac{R_s}{g\beta},\qquad
C=s+\frac{R_d}{g\rho}.
$$

The second bound uses at most $M$ of extra excess per ignored case. To see the connection to the log products rigorously, apply the [clean reciprocal bound](power.md#why-a-pass-eventually-appears) at each fixed sufficiently small grid stake. The probability of an unbounded reciprocal process is zero by the crossing argument. Simultaneously for countably many stakes its running log maximum is finite at each stake. Divide by $\lambda n$. The clean penalty per case is $O(\lambda/\beta)$, the fixed threshold vanishes, and the per-refusal charge divided by $\lambda$ tends to $M/(g\pi)$ uniformly for the two rates. This gives the displayed bounds up to a term made arbitrarily small with a **fixed** sufficiently small stake and then large $n$.

If $s\ge d$, use $A\le\delta v/(g\beta)+o(1)$, largest at $d$. For $s\le d$ use the better product, bounded by the convex combination

$$
(\beta/\rho)A+(1-\beta/\rho)C
\le (1-\beta/\rho)s+\delta v/(g\rho)+o(1).
$$

Its right side is nondecreasing in $s$ for these parameters. At $d$ both bounds are strictly below $d$ for $\delta<\delta_*$. This uniform gap proves eventual success. Using only the first bound loses the benefit of the second when few people were skipped.

### A pair that defeats every legal allocation at the boundary

First let $\tau=0$. In cycle $j=1,2,\ldots$ use $680j$ equal blocks of a common fixed size. Make the plan exact over each cycle. Of its $17j$ blocks of losses in group 1, skip $10j+1$ entire blocks. Nominate everyone else. In the alternative shift precisely the skipped blocks to group 0, keeping every public loss flag unchanged. The plan has group excess $-G$ per case. Alternative group 0 has **positive** excess equal to $M$ times one block size per cycle. Its cumulative excess is positive at every cycle end. Partial cycles are negligible compared with elapsed size.

All invitations to a skip block face the two different labels. Apply the overlap operation there and give truthful proposals elsewhere. Even the law of each next observed batch given its past is identical in the two worlds. Couple the auditor's own random choices using the same past. Across long prefixes the skip fraction tends to $D$. At most $\beta$ of each skip block is reached, while at least $\rho$ of every other block is reached. The fraction refused among reached skips tends to $g$ if their number diverges. With conditional budgets use bounded block increments and the martingale strong law for counts. Thus the limsup refusal fraction is at most $\delta_*$. Any eventual success on plan would also pass at unsafe cycle endpoints with probability one in the alternative, contradicting soundness.

For $\tau>0$ remove fraction $\tau$ of **all eligible cases** from good outcomes of group 0 on plan. Turn those missing outcomes into losses of the same group in the alternative. They contribute a difference of $\tau$ per eligible case. Among registered cases shift a fraction $d$ plus one extra block per cycle as above. For rational parameters take a common block size and a cycle length proportional to $j$ clearing all denominators, with enough donor losses for the extra block. Attach the same missing count relative to register size in every block. The plan's registered good group-0 mass is $(1-p)/4-\tau$ in eligible units. The donor has $p/4>D$ losses. This gives the same positive endpoint excess and the stated threshold, even for $d=0$. If $\tau>G$, hidden changes alone already suffice by choosing a missing share just above $G$. If $\beta=0$, a hidden block of losses can change groups with no refusals at all.

### An institutional choice

For $\beta=.10$, a full register and clear bits, the frontier changes as follows.

| Required nomination contact rate | Critical refusal fraction | Percent |
| ---: | ---: | ---: |
| 100% | 2/2013 | 0.099354 |
| 50% | 1/504 | 0.198413 |
| 25% | 4/1011 | 0.395648 |
| 10% | 1/102 | 0.980392 |

Contacting more nominees can make the **pooled allowance** less informative. It lets more refusals be concentrated in the few decisive extra invitations. Drawing at equal rates erases this dependence and recovers $gd$. It can cost more eligible cases to collect evidence. This comparison assumes authority to set the official sample in advance. Discarding answers after contact cannot change the denominator retroactively. A separate refusal bound on each draw stratum would also bound the first charge by $\delta/g$ at equal refusal ceilings, even with unequal invitation rates. Establishing such ceilings is a different empirical burden. None of these comparisons warrants pressure on a participant.

## A single sealed population with a pooled budget

Here $\tau=0$. All nominees must be invited. Before seeing any new reports, the auditor can spend up to $\beta$ of the whole population on skipped cases. We study exact population frequencies. An allocation gives the same invitation probability to every skip with the same public loss flag and can depend on the public counts only. There is no integer rounding in this game. The question and pooled refusal conventions stay fixed.

Write $s_1,s_0$ for the population fractions skipped with and without loss, $s=s_1+s_0$, $L=Ms_1+hs_0$, and $T=Mp+h(1-p)=.22$. On plan the public loss fraction is $p$. The best uniform threshold for a safe certificate that passes every plan is

$$
\delta_{\rm pool}=\frac{gG}{\max\{M,(T+h\beta)^2/(4h\beta)\}}.
$$

At exact frequencies equality is included. This is a different experiment from requiring a new decision before the next batch arrives.

**Construction.** Set $c=\min(1/M,\beta/L)$ with $c=1/M$ if $L=0$. Contact skipped losses at $cM$ and other skips at $ch$. Spend $cL$. Estimate group excess by averaging $(B-h)[1/4+(D_i-1/2)/g]$ over contacted cases with inverse probability weights, dividing by the population size. Fill refusals adversely. The completed value upper bounds the true excess because clean frequencies recover it exactly. Require nonpositive filled values for all groups. The largest increase per refusal before dividing by population size is $1/(gc)$, including nominees. With official volume $v=1-s+cL$,

$$
v/c=\max\{M(1-s)+L,\ L(1-s+\beta)/\beta\}
\le\max\{M,(T+h\beta)^2/(4h\beta)\}.
$$

The first term uses $L\le Ms$. For the second, $L+h(1-s+\beta)\le T+h\beta$ since $s_1\le p$. Apply the arithmetic-geometric mean inequality. This proves sufficiency.

**Necessity.** When the maximum is $M$, let everyone be nominated and shift slightly more than $D$ of losses from one donor to the target, hiding the disagreement by overlap. Otherwise choose

$$
s_1=p,\qquad s_0=(1-p+\beta-Mp/h)/2 .
$$

Here $L=(T+h\beta)/2=h(1-s+\beta)$. These shares are feasible, with $s_0>G/h$ and $p/4>D$. At $\beta=.10$ the allocation above contacts $34/47$ of skipped losses and $6/47$ of other skips. For any proposed rates $a,b$, put $w=as_1+bs_0\le\beta$. Shift losses into the target among skipped losses, or transfer good outcomes out of the target among good skips. The latter can contain more than $G/h$ of target good mass because $(1-p)/4>G/h$. The public counts and the chosen rates stay fixed. The smaller refusal cost to reach the boundary is

$$
\frac{gG\min(a/M,b/h)}{1-s+w}
\le\frac{gG w}{L(1-s+w)}
\le\frac{gG\beta}{L(1-s+\beta)}.
$$

Overlap hides precisely the changed contacted mass times $g$. Any strictly larger allowance permits a slightly larger transfer that violates the cap. A zero rate hides the corresponding transfer completely.

**If loss flags cannot guide allocation**, a common skip rate $r=\min(1,\beta/s)$ (one when $s=0$) gives the best threshold $gD\,4\beta/(1+\beta)^2$. The worst inflation factor is $\max_s(1-s+rs)/r=(1+\beta)^2/(4\beta)$ at $s=(1+\beta)/2$. Place enough losses of a donor among these skips and use the same overlap. Reducing the common rate cannot increase the ratio $r/(1-s+rs)$. At $\beta=.10$ this gives 0.324097%, between the repeated 0.099354% and the pooled loss-aware 0.905387%. Adding the quarter flip halves all three thresholds.
