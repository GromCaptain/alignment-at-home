# How many protected handback records would suffice?

[What to release](release.md) · [Exact calculation](audit.py)

**828 eligible records are necessary and sufficient** for one fixed-sample decision under the assumptions below. This counts observations of protected handbacks. It excludes the cost of obtaining the historical margins or verifying execution rates along the path.

## What is being tested

Keep the fair pre-assignment bit W, the known WX and WY margins, the protected handback probability .04 and the planning execution curve in the [release calculation](release.md). Write R = 1 for a protected handback. In an authorized set of records suppose we can sample n independent cases from that same conditional population and observe W and Y. Define

$$
p_w=P(W=w,Y\ne W\mid R=1),\qquad w=0,1.
$$

Their corresponding minority handback masses **within W strata** are $.08p_w$. By the release argument both sharp report floors stay strictly positive throughout the path on the stipulated curve exactly when both masses exceed .035. The composite null is therefore $\min(p_0,p_1)\le7/16$. Two feasible boundary tables have $(p_0,p_1)=(7/16,9/16)$ or its reverse, with all handbacks in those two cells.

Require at most .05 probability of a false certificate uniformly, and at least .95 probability of a certificate at the planning table $(1/2,1/2)$. Allow a private random coin. There are no additional observations, new trials, or choices of n in response to these records. The test certifies the path criterion **conditional on the planning curve**. It does not establish that the curve holds or authorize a move. Combining it with uncertain margins or subsequent tests requires a joint error budget.

## The rule

At n = 828 withhold the certificate if any sampled return has $Y=W$. Otherwise count $K$, the number with $W=0$.

* Certify for 387 through 441 inclusive.
* At 386 or 442 certify with probability approximately .727628730.
* Withhold elsewhere.

Use the exact fraction from `python -I -B audit.py --exact` for the boundary coin. Rounding can violate the size limit. Withholding is inconclusive. In particular a table containing some returns with $Y=W$ can still have an open path. This design optimizes power at one table.

## Why the rule works against the whole null

Consider any n and a central rule of this form. If $p_0\le7/16$, reassign all probability outside the two minority cells to the second minority cell. This leaves every previously passing sample unchanged and can only increase passage. Now K is binomial with parameter $p_0$.

The probability of $j\le K\le n-j$ is nondecreasing up to parameter one half. For $1\le j\le n/2$, differentiating the sum at parameter p gives

$$
n\binom{n-1}{j-1}\big[p^{j-1}(1-p)^{n-j}
-p^{n-j}(1-p)^{j-1}\big]\ge0
$$

on that interval. Empty and full intervals are constant. A randomized boundary mixes two such intervals. Hence the first boundary table is least favorable on this side. Symmetry gives the second. In particular the bound holds even if the reassignment used in the inequality falls outside the physical model.

## Why fewer records cannot suffice

Mix the two adverse boundary laws equally, drawing the law once for the **whole sample**. Any uniformly valid procedure passes with probability at most .05 under this mixture. This remains necessary even for procedures certifying an open path by some other argument from these same records, since each boundary permits an obstruction.

On the joint support of the planning and mixture laws the likelihood ratio of planning to mixture is

$$
\frac{2\cdot8^n}{7^K9^{n-K}+9^K7^{n-K}}.
$$

It decreases strictly with distance from the center. Spend the .05 budget in descending ratio order. Moving any budget from a lower ratio to an available higher one increases planning power. Randomize at the last tied pair of counts to exhaust the budget. The resulting symmetric test has size exactly .05 at each boundary, so by the preceding argument it attains the upper bound against the full null. Samples outside the joint support never arise at the planning table.

| Eligible records | Randomize at | Pass probability there | Optimal planning power |
| ---: | --- | ---: | ---: |
| 827 | 385 or 442 | .181887356 | .949984478 |
| 828 | 386 or 442 | .727628730 | .950186803 |

Optimal power cannot fall with n because a procedure may ignore the last case. The two adjacent values therefore settle the minimum. The script also verifies an upper bound directly. With planning and mixture count masses $f_k,g_k$ and boundary ratio t, every valid power is at most $.05t+\sum_k(f_k-tg_k)_+$. The rule attains this with rational equality. Both neighboring powers and both sizes were checked exactly with CPython 3.12.2.

At a .04 return rate the eligible count corresponds to 20,700 independent protected records in expectation for accrual, assuming complete availability. A fixed archive may contain too few. Sampling without replacement from a fixed finite population, selective retention, additional linked data or adaptive inspection can change the experiment. No real records were used.
