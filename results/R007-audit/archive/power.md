# How often could any count rule certify the remaining list?

On Neighbor, **nine reads per group** in the original order, or **eight** in the reversed order, are the smallest balanced samples allowing an 80% chance of issuing a true certificate at the archived error counts. On reversed GPTInst even the best balanced sample falls short. These are retrospective limits. The maximizing rule can differ for every alternative and sample size. Choosing a rule using the unknown labels would invalidate a prospective interpretation.

## What is optimized

Freeze the G agreements and D disagreements, with sizes g,d and total A errors m,n. Independently sample t distinct rows uniformly in each group, once, with t smaller than both sizes. Perfect verification finds x,y errors. The certificate asserts

    (n−y)/(d−t) < min(1/2, (m−x)/(g−t)).

It says adopting A improves the average answer on remaining disagreements and G has higher remaining A error density. For each fixed population require probability at most 1/20 of **issuing and being wrong**, over sampling and private randomization. This permits many abstentions. It gives no 95% guarantee conditional on issue.

Maximize the probability of **issuing and being right** at a specified population, over all rules assigning any probability in [0,1] to each observed count pair. A rule must meet the risk constraint at *every* population. This includes the deterministic monotone rules in [certify.py](certify.py). It excludes changing the sample size in response to findings.

| Split and order | (g,d,m,n) | Illustrative t | Maximum there | First t at 80% | Maximum one step earlier | Maximum at first t |
|---|---|---:|---:|---:|---:|---:|
| Neighbor original | (56,78,28,2) | 11 | .898127 | 9 | .787637 | .828325 |
| Neighbor reversed | (43,91,24,3) | 11 | .937915 | 8 | .770608 | .823651 |
| GPTInst original | (39,53,14,0) | 7 | .579631 | 12 | .797096 | .863131 |
| GPTInst reversed | (31,61,9,2) | 7 | .242860 | None | — | — |

We checked each smaller t separately. On reversed GPTInst the global maximum over t=0 through 30 is **.634502 at t=17**. Removing more items changes the claim itself. A more complete audit can leave less chance of certifying the direction of the residual difference.

## A bound that can be checked by hand

At t=30 on reversed GPTInst one G row remains. For a true issue it must be wrong, so x must be 8, an event of probability 9/31. At the comparison population (m,n)=(8,2), observing x=8 leaves a correct G row and makes the claim false. This happens with probability 23/31. The y distribution is identical and independent of x at both populations. Thus true issue probability cannot exceed (9/23)/20 = **9/460**.

Equality holds by issuing with probability 31/(20×23) at x=8 regardless of y and abstaining elsewhere. Only totals m=8 or 9 can yield that x. Its probability is at most 23/31 anywhere. At the specified alternative the remaining D error fraction is at most 2/31, so x=8 suffices for truth.

## Exact certificate for the table

For count cell i and population j, compute its probability by the product of the two hypergeometric masses. Let B[j,i] equal this probability if the residual claim is false there and zero otherwise. Let c[i] equal the probability at the chosen alternative if true there and zero otherwise. A rule r has power c·r and must satisfy B r ≤ 1/20 componentwise. For **any** nonnegative population weights λ,

    c·r ≤ sum(λ)/20 + sum_i max(0, c[i] − sum_j λ[j] B[j,i]).

Subtract the weighted risk constraints from the objective and bound each remaining term using 0 ≤ r[i] ≤ 1. The weights need no normalization. Matching feasible r and λ prove optimality directly.

Run `python -I power.py` beside [cells.json](cells.json). Add `--witness` for the exact fractions and nonzero entries of r and λ. The script uses rational simplex pivots to find candidates and checks feasibility and equality separately with exact arithmetic. Cells with zero reward can be set to zero since that only reduces risk. On the surviving columns a population whose entire false mass is at most 1/20 imposes no further restriction. Both simplifications preserve the optimum. The checks compare to 4/5 before rounding. They concern these fixed alternatives and this sampling design. A prospective policy needs a rule chosen without consulting the test labels.
