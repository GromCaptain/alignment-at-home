# How many records on average?

[Exact minimum cap and experiment](adaptive.md) · [Verification](average.py)

Allow a larger cap in the same two-stream experiment. The following design reads **3,896.20 records on average** under the planning law, counting abandoned studies as well as successful ones. Its cap is 28,500. Its planning mean is within 0.2% of the infimum over **all finite caps** under the two stated error constraints. The design minimizing the cap instead has a demonstrated planning mean of 6,653.47. We do not optimize the mean among rules tied on cap.

## A fully specified procedure

Start each stage with likelihood ratio one. For each bit multiply by $u/v$ on a one and $(1-u)/(1-v)$ on a zero. Use these constants.

| Stage | u | v | Pass at or above | Abandon at or below | Maximum records in stage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before trial | .0013 | .0032 | 19 | .07075 | 25,000 |
| Trial | .0408 | .0762 | 19 | .0001 | 3,500 |

Pass on the first boundary reached if it is the upper one. Abandon at the lower one or on exhausting the stage cap without passing. Only a first-stage pass starts the trial. Only a second-stage pass certifies. The post value .0762 is a design parameter. We check the whole curved null separately.

Both pass events decrease when any zero in that stream is changed to one. Thus pass probabilities decrease with the true bit rates. Let $A(f)$ and $J(b)$ denote the two pass probabilities given the respective stage starts. The unconditional certificate probability is $A(f)J(b)$. Direct enumeration including both caps gives

* $A(.0032)<.049946$.
* For $0\le f\le .0032$ and $b\ge h(f)$, the product is below .049998, where h is the [post boundary](adaptive.md#what-can-adapt). On each interval $[l,r]$ use $A(l)J(h(r))$ since h decreases. Twelve intervals suffice.
* At the planning rates $(p,z)=(.0013,.0408)$ the product exceeds .9500636. The mean before the trial is 3,630.32. The trial adds 265.87 averaged over all studies. The numerical mean at higher precision is 3,896.195457.

To reproduce, propagate the active probabilities by count. After each bit add newly passing mass to the total and discard all stopped mass. The expected number read is the sum of active masses immediately **before** each draw, starting at one. Thus any unresolved paths at the caps have paid full cost and count as failures.

Run `python -I -B average.py` next to `adaptive.py`. The code rounds probabilities outward. It finds both cutoff counts at each length by advancing the first count whose likelihood ratio is below the respective threshold. Increasing the length by one at fixed count multiplies by $(1-u)/(1-v)>1$. Increasing the count then multiplies by a constant below one. This permits a forward scan with rational bounds and no approximate threshold comparisons. All comparisons at the cutoffs are strict for the specified caps.

## An information limit on any competing design

Write $D(x\Vert y)$ for binary relative entropy in natural units, $L=.0032$, $c=.95$, $e=.05$. Let t be the planning probability of trying. Then $t\ge c$. Let m and n be unconditional planning means of the first and second sample sizes. Two per-record divergences suffice.

$$
I=D(p\Vert L),\qquad J_*=D(z\Vert h(p)).
$$

Compare first with the adverse entry witness at L from the [fixed proof](minimum.md). Stop this comparison just as the decision to try or abandon is made. Its second rate never enters the likelihood. Compare separately with the law changing only the second rate to $h(p)$. The expected log likelihood ratios of the respective histories under planning are $mI,nJ_*$ respectively. To see this, condition on each prefix. Taking a further record of the changed kind adds the corresponding divergence in expectation. Decisions, coins and observations of the unchanged kind contribute zero. Sum to the finite cap.

Keeping only an event cannot increase divergence, by the log-sum inequality on the event and its complement. Apply this to trying in the first comparison and certifying in the second. The errors give

$$
mI\ge D(t\Vert e),\qquad nJ_*\ge D(c\Vert e).
$$

There is a stronger second inequality when t is small. Keep the three outcomes “no trial”, “trial without certificate”, “certificate”. Trying has probability t under **both** laws in the second comparison because nothing differs until the switch. Conditional certification probabilities are at least $c/t$ and at most $e/t$ respectively. Divergence increases as those probabilities separate, giving

$$
nJ_*\ge tD(c/t\Vert e/t).
$$

The right side decreases with t. Equivalently, enlarging t moves a common amount of no-trial mass into the middle outcome, and this pooling cannot increase divergence. Use continuity at $t=c$.

Split at $t_0=.9517$. Above it, add $D(t_0\Vert e)/I$ and $D(c\Vert e)/J_*$. This exceeds 3,890.09. At or below it, add $D(c\Vert e)/I$ and $t_0D(c/t_0\Vert e/t_0)/J_*$. This exceeds **3,889.24**. The script encloses each logarithm after scaling its argument into $[1,2]$, using the odd-power expansion in $(x-1)/(x+1)$ with a geometric remainder bound. Together with the attained mean below 3,897 this proves the claimed gap. These are author checks on CPython 3.12.2.

The mean weights the two kinds of record equally and refers to one planning law. Neither a low mean nor a low cap implies low burden under other laws, especially if a trial record costs more or if repeated contact changes the responses.
