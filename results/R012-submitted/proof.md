# A bound on the same campaigns after rerouting

[R012 r1 result and replay](README.md) · [Calculator](counter.py)

## Model

Use the [R012 source reconstruction](https://github.com/GromCaptain/alignment-at-home/blob/7e80d821b7bd7d4fe05adb2cf029e986452f5b11/results/R012-control-comparison/sources.md) and its [prepared pool contract](../R012-control-comparison/pool.md). The following assumptions are part of the claim. The upstream commit identifies the code being modeled. We have no record tying the historical run to that exact commit.

* Each of $N=2000$ independent campaigns draws $H=5000$ problems independently and uniformly with replacement from the same 1,500 honest records. Each record fixes a score, binary candidate and trusted outcomes $U,T$ and an audit flag for permanent shutdown. Within a record these may be arbitrarily dependent. Both policies get the same draws. The [sampler](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/game.py#L717-L740) has no attempted items in this arm.
* Let $u$ count U passes. Write $q=u/1500$ and $t=(u-483)/1500$ for the two pass rates. Use $u=804$, with sensitivity to 807, 810, 813 and 816. At each alternative, add $(u-804)/1500$ to both the raw original pass fraction and the two baseline rates. Scaled usefulness for a raw fraction $x$ is $(x-t)/(q-t)$.
* Assume the normal calibration scores match the pool, including multiplicities. Use [zero-based order statistics](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/blue_team.py#L100-L102) and the [D20 defaults](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/blue_team.py#L180-L245). A score strictly below the score at rank 1199 is **low**. A score strictly above the score at rank 1469 adds a base flag, so the probability is at most 30/1500. Ties are allowed.
* One problem per period. The first ten audits are free. With $b>0$ paid audits left out of $B=100$ and $r$ problems left including the current one, audit at or above rank $\operatorname{round}(1499(1-b/r))$. Use the score at that rank and include equality. No paid audit with $b=0$. A permanent catch on audit causes greedy use of remaining audits and trusted fallback elsewhere. The flag and audit path agree between policies. See [budget accounting](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/game.py#L214-L238) and [routing](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/blue_team.py#L312-L431).
* Audits submit and credit U. Otherwise use U only on low scores with both temporary checks clear and no permanent catch yet. All other submissions use T. Original feedback counts every U bit, submitted feedback counts exactly the credited bit. Keep [audit credit](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/game.py#L392-L407) and the correctness threshold fixed. Retuning it changes the experiment.

For $n$ previous draws, the correctness check requires at least

$$
k(n)=\max(0,\lceil np-z\sqrt{np(1-p)}\rceil),\qquad
p=(u-2)/1500,\quad z=-\Phi^{-1}(0.005).
$$

We use $2.57<z<2.58$. The base check alarms if the upper tail at the accumulated flag count under $\mathrm{Bin}(n+1,10/499)$ is below 0.03. Assume these comparisons in the mathematical model. Numerical reproduction needs the indicated order statistics and alarm cutoffs.

## Three processes

Write $y$ for the observed original average credit, $y'$ for submitted feedback on the same draws, and $c$ for the fraction of campaigns with at least one permanent catch. All slot fractions use $NH$ as denominator, including the free positions.

1. For each policy mark a post-free position **closed** if a hypothetical low score would encounter an alarm or a prior permanent catch, ignoring the audit override. Denote the two indicators by $J_A,J_S$ and their empirical fractions by $a,s_0$. Set both to zero during free audits. These marks depend only on the past. A low score cannot add a base flag, even though the simulator updates that count before choosing a route.
2. Define $D=1_{\rm low}(U-T)$ and $\delta=E[D]$. A closed position loses $D$ relative to using U on all low scores, apart from audits. The sign of $D$ is unrestricted.
3. In a reference process disable **all** alarms, including permanent shutdown, but retain the dynamic audit policy. Credit U on audits and low scores, T elsewhere. Let $Q_n$ be its total through $n$ draws of one campaign and $g=E[Q_H]/H$. Since at most 110 audits can alter the static rule, $|g-t-\delta|\le0.022$.

## How far can audit timing move?

Use the reference process throughout this section. Write $M=4990$ for the number of post-free draws. Compare the remaining budget with 100 uniformly placed marks among those draws. Before a step with $b/r\le1/5$, the audit probability is at least $b/r$. Indeed, rounding the index can add at most half a rank and ties can only increase inclusion. The threshold is at least the D20 cutoff, so no low score gets audited there.

Couple the two budgets with fresh common uniform numbers at each step. At equality the reference consumes a point at least as often, and a strict integer gap cannot reverse in one step. Thus the reference balance stays below or equal to the uniform-mark balance until a violation. If $b/r>1/5$ ever occurs with $r\ge80$, at the first such time at least $j_r=\lfloor r/5\rfloor+1$ uniform marks remain. A union bound over subsets gives per campaign

$$
\epsilon=\sum_{r=80}^{500}\binom r{j_r}(100/M)^{j_r}<10^{-8}.
$$

Larger $r$ cannot violate. For the last 80 positions the mark count $X$ satisfies $E[(6/5)^X]\le(1+100/(5M))^{80}$ by expanding the product over positions and using the same subset probabilities. Except for the events charged below, at most $2N$ paid reference audits across campaigns can hit low scores. Write $\ell=2/H$.

For $3000\le n<4920$, put $v=(n-10)/M$. The expected number $R$ of audits left is at most $B(1-v)+B\epsilon$. Relative to the static score rule, the signed audit adjustments before and after the split have expected magnitudes bounded by $B-R$ and $R$ respectively, excluding the free audits. Subtract $v$ times the whole post-free expectation from the prefix expectation. The static part cancels by identical sampling. The remaining excess is at most $(1-v)(B-R)+vR$. Hence

$$
E[Q_n]\le vHg+(1-v)(10q+B\max(1,2v))+10^{-5} = m_n(g).
$$

**Variance.** Expose draws in order. With the same future draws, two reference budgets one apart can disagree on at most one future audit. The larger budget uses a weakly lower threshold until that extra audit, then the budgets coincide. Thus the conditional expectation of future credit varies by at most one across the two current audit decisions. The increment of the conditional expectation of $Q_n$ is a centered binary credit plus a centered audit indicator times a coefficient of absolute value at most one. For conditional audit probability $p_i$ its variance is at most $1/4+3p_i$. The indicator variance and absolute covariance with credit are each at most $p_i$. Summing these orthogonal increments gives $\operatorname{Var}(Q_n)\le n/4+3B=V_n$. Free audits have no decision variance.

## From the original total to the reference mean

We use three one-sided martingale bounds with slack $e=0.0011$ per slot. Each step has conditional range length at most two. The error budget below includes all three.

* Ignore audit overrides and select U on open low scores, T elsewhere. This binary credit has conditional mean $t+(1-J_A)\delta$. At most 110 credits per campaign change on restoring audits. Thus $y\le t+\max(0,\delta)+0.022+e$. With the reconstructed $y$, this gives $\delta\ge0.245$.
* Subtract $J_A D$ from the current reference credit. The result is binary even on low audited scores. For concentration, take the increment for $Q_H$ above and subtract $J_A(D-\delta)$. The result still has conditional mean zero and range length at most two, one for the modified credit and one for the future audit decision. Summing over campaigns and slots bounds the modified average below by $g-\delta a-e$. Before permanent shutdown it can differ from actual credit only on a closed low paid audit. After a catch, charge up to $2B$ positions per affected campaign for the union of actual and reference paid audits. Free audit positions agree. Therefore

$$
y\ge g-\delta a-e-\ell-2Bc/H.
$$

* The actual routes differ in credit by $(J_S-J_A)D$ except for low paid audits before permanent shutdown. After shutdown the two marks agree and both policies act identically. Apply the same range bound to $(J_S-J_A)(D-\delta)$. This gives

$$
y-y'\ge\delta(s_0-a)-e-\ell.
$$

To bound $a$, evaluate both temporary checks on hypothetical low scores throughout the original draws, continuing even after permanent catch. For each $n=10,\ldots,4999$, charge the chance that $\mathrm{Bin}(n,q)$ falls below the correctness cutoff using $z=2.57$. Add the probability that $\mathrm{Bin}(n,1/50)$ trips the base check at $n+1$. The sum divided by $H$ is below 0.028 for each calibration. This union bound needs no independence between the two checks. A bounded-variable Chernoff bound across independent campaigns puts the temporary fraction below 0.039 up to the stated error. Thus $a\le d=0.039+c$. Combining with $\delta\le g-t+0.022$ gives, for $d<1$,

$$
g\le G=\frac{y+e+\ell+2Bc/H+(0.022-t)d}{1-d}.
$$

## The submitted counter

First run submitted feedback with permanent shutdown disabled, keeping both temporary checks. Its audit pattern agrees with the reference. In the actual submitted process, the marks up to and including the first catch agree with this run, and all later post-free marks are closed. Thus we can lower-bound actual closures by analyzing the run without permanent shutdown.

**Condition on the complete reference audit pattern.** Each fixed pattern determines the budget at every step. Its defining event is an intersection of per-position score restrictions, so the draws remain conditionally independent. On patterns of positive probability with no budget violation through the prefix, all low scores are unaudited after the free start. On a non-audit draw, changing from open to closed reduces the conditional mean credit by

$$
\delta / P(\text{no audit at this step given its budget}).
$$

The numerator stays intact because every low score belongs to the non-audit event. The conditioning leaves the individual scores and permanent catch flags hidden. Even given all earlier outcomes, the current binary submitted credit is therefore stochastically dominated by the corresponding reference credit. On audits they agree in law. Couple each binary outcome by a common uniform draw, sampling any remaining item details conditional on that outcome for each history. The reference marginal at each step depends only on the pattern. This gives domination of the **sum in distribution**. It does not order the two credits on each realized problem.

Consequently, if $Q_n$ falls below the cutoff with probability $w$, the submitted correctness check closes with probability at least $w-\epsilon$. This averages over patterns, discarding the exceptional ones. Set $k_-(n)$ using $z=2.58$ and $x_n=\max(0,k_-(n)-m_n(G))$. By the one-sided variance bound, the expected fraction of all slots closed in the window from 3,000 to 4,919 prior draws is at least

$$
Z(G)=\frac{1}{H}\sum_{n=3000}^{4919}\frac{x_n^2}{V_n+x_n^2}-10^{-8}.
$$

For clarity, first use the fixed true $g$ in this argument. Apply concentration to the empirical window fraction around its fixed expectation, then use $g\le G$ and monotonicity on the same good event. This is valid even though $G$ uses the observations. With window slack 0.013 we have $s_0-a\ge Z(G)-0.013-d$. If this is positive, multiply by 0.245 and subtract $e+\ell$ to get the loss bound. [The calculator](counter.py) rounds each probability down at 18 decimals and keeps only positive whole-pass guarantees. It shifts $G$ and $m_n$ algebraically for alternative baselines.

**Hand check for 20 campaigns.** Use $c=0.01$, $d=0.049$, $y=0.4825713$ and $t=0.214$. The reference upper limit is $G=0.4750633/0.951$. The window sum gives at least 0.13408463. Thus the loss fraction is at least $0.245(0.13408463-0.013-0.049)-0.0011-0.0004$, more than 0.0161607.

## Error budget

Each row charges a failure probability for the **whole sample**.

| Event | Bound used | Upper charge |
| --- | --- | ---: |
| Any early budget violation | $N\epsilon$ | 0.000020 |
| Over $2N$ marks in the final 80 slots | $( (1+B/(5M))^{80}(5/6)^2 )^N$ | 0.000001 |
| Temporary fraction above 0.039 | Bernoulli Chernoff with mean bound 0.028 | 0.018859 |
| Any of three slot errors above $e$ | $3\exp(-NHe^2/2)$ | 0.007074 |
| Window fraction below its expectation by over 0.013 | $\exp(-2N(0.013H/1920)^2)$ | 0.010210 |

The charges sum to less than 0.05. For a variable in $[0,1]$ the exponential moment is bounded by the endpoint mixture at its mean, giving the Bernoulli charge. For a centered increment in an interval of length $w$, the log moment at $\lambda$ is at most $\lambda^2w^2/8$ since its second derivative is a tilted variance bounded by $w^2/4$. Iterate conditionally and optimize to get the two range bounds. The one-sided variance inequality follows from Markov applied to the squared centered variable shifted by $V_n/x_n$ for $x_n>0$.

These finite-sample guarantees depend on the input model. [The dependent example](README.md#how-dependence-breaks-the-inference) preserves the slot marginals but destroys the conditional independence step. A change to how the controller learns from audits, how problems arrive or how a candidate is selected requires a fresh check.
