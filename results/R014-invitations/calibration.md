# Can we trust a reported 10% draw?

[Main protocol](monitor.md) · [Sensitivity test and paired examples](calibration.py)

A register can show exactly the expected invitation fraction in each loss category while hiding selection within each category. With a clear bit and zero refusals, one pair below gives **10% versus 15.253%** loss in the target group with identical recorded frequencies. The invitation probabilities all lie between 8.8% and 11.2%. This is a relative error of 12% around a nominal 10% draw.

## Changed assumption

Use a complete register and the three uniform questions with no flip. Fix the nominal invitation rate $r=.10$ for everyone. Allow the contact probability, even given group, loss and all past information, to lie in $[r(1-e),r(1+e)]$. It may depend on the private group. The question is still drawn independently after contact. Proposals can be vetoed. The test needs this conditional bound, with sequential coins or independent draws given the sealed truth. Fixed quotas need a separate argument. The rate error $e$ must come from outside the report table.

For the **exact frequency planning comparison** also require the total contact fraction to be $r$ in each loss category. This gives refusals a known denominator. The test below needs no exact aggregate balance for soundness.

## Conservative test

For target $y$ put $g=2/3$, $U_i=(D_i-1/3)/g$ and let $A_i$ indicate contact. Thus $U_i$ takes values $1,-1/2$ with expectation $\mathbf{1}\{W_i=y\}$ before refusal. Use

$$
Z_i=A_i(B_i-h)U_i/r_{B_i},\qquad
r_1=r(1-e),\quad r_0=r(1+e).
$$

Before refusal the conditional mean of $Z_i$ is at least $X_i$. Use the largest possible $Z_i$ on refusal. For each stake $\lambda=r(1-e)/(2^{j+1}M)$ the factor $1-\lambda Z_i$ is at least $1/2$. Its clean conditional mean is at most $1-\lambda X_i\le\exp(-\lambda X_i)$. A veto can only decrease the product. Applying the [crossing argument](monitor.md#a-product-with-a-known-direction) with one product per group and level gives simultaneous prefix control. The script uses levels 0 through 17 and thresholds $4(j+1)(j+2)/.05$. It accepts only the nominal coin design. The code cannot establish that the advertised error envelope actually holds.

## Exact frequency threshold

Let $K=(1+e)/(1-e)$. On the equal-group plan with overall loss rate $p=.10$, the filled mean is at most

$$
MpK/4-h(1-p)/(4K)+\frac{M\delta}{g(1-e)} .
$$

Indeed maximize target invitations on losses and minimize them on good outcomes. Each withdrawn report adds at most $M/[gr(1-e)]$, and refusals occupy at most $r\delta$ of the population. Thus a nonpositive filled mean for every group can be guaranteed exactly through

$$
\delta(e)=\frac{g(1-e)}{4M}\left[\frac{h(1-p)}{K}-MpK\right],
$$

when the expression is nonnegative. This is a population identification statement. A finite sample still needs a margin. The sign flips when

$$
e>e_*=\frac{\sqrt{27/17}-1}{\sqrt{27/17}+1}\approx0.11514294 .
$$

| Maximum relative error | Allowed individual rates | Largest planning refusal share |
| ---: | ---: | ---: |
| 0 | 10% | 0.980392% |
| 2.5% | 9.75% to 10.25% | 0.746652% |
| 5% | 9.5% to 10.5% | 0.525210% |
| 10% | 9% to 11% | 0.115865% |
| 11.5% | 8.85% to 11.15% | 0.001077% |
| 12% | 8.8% to 11.2% | impossible even at zero |

## Necessity with identical aggregate contact rates

Each table entry is a target fraction conditional on the row's loss flag, either among all cases or among contacts. Split the remainder equally across the other three groups. Let $x$ be a candidate refusal fraction among all contacts.

| Loss flag | True plan | Contacted plan | True alternative | Contacted alternative |
| --- | ---: | ---: | ---: | ---: |
| 0 | $1/4$ | $(1-e)/4$ | $1/(4K)$ | $(1-e)/4$ |
| 1 | $1/4$ | $(1+e)/4$ | $K/4+x/[g(1-e)p]$ | $(1+e)/4+x/(gp)$ |

Keep the overall outcome masses $1-p,p$ unchanged. For each group use $r$ times contacted share divided by true share as its contact probability. The target is at one endpoint of the allowed interval in each cell. The other groups are also feasible. If the true target share is $t\le1/2$, the relative departure required of the rest has magnitude $et/(1-t)\le e$. At $x=\delta(e)\ge0$ the alternative loss-row target share is $h(1-p)/(4KMp)\le27/68$, leaving room to increase $x$ slightly.

In the contacted loss row the target gains $x/(gp)$ from the three other groups equally. For every question exactly one of those groups agrees with the target and two differ. Hence the total variation of proposed messages conditional on loss is $x/p$. The componentwise overlap construction erases fraction $x$ among all invitations in either world. The good row already agrees. Uninvited counts by loss flag agree as well. If the nomination indicator is logged, make it constant. Thus all observed distributions agree. The alternative target excess is zero at the displayed threshold and positive for a small increase.

For $e_*<e\le.12$ set $x=0$. The target share is still below one half in both rows and the alternative violates the cap. At $.12$ the alternative rate is $196/1285$ while both aggregate contact rates are 10%. The same witness at $.12$ is legal for every larger envelope. This also explains why measuring aggregate invitation rates ever more precisely cannot replace an independent draw. An external source of group information, a different proposal mechanism, or trustworthy individual randomization would change the experiment.
