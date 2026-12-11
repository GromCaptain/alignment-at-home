# Auditing a fixed service as outcomes arrive

[R014 r1](README.md) · [Exact replay](anytime.py)

Suppose a separately authorized trial can record actual execution and fees in the ordinary arm. We can then audit the service **including refusals**, without estimating what a person would have accepted on a different path. In the fictional example both report groups can be certified from separate randomized arms. The test can stop at the first certificate. Its false certificate probability is at most 5% even with repeated inspection.

## What stays fixed

Freeze one service, reference procedure, population, reporting rule and execution gate. Each new case independently comes from the same joint law. Record a common stratum W before a fresh fair arm coin. Observe either the protected choice Y or the ordinary report X, the **implemented** result A, B or handback, and all service fees paid even on handbacks. Include voluntary deferral among handbacks. Assume both options really remain available on handback, a total terminal loss of .25, mismatch loss 1 and fees between 0 and .02 per case. Research costs are separate.

The protected choice must mean the authorized reference for the ordinary case. We need consistent potential outcomes and complete representative records. No case supplies both orders. Nothing requires refusals to be independent of Y. Each ordinary report group has positive mass. The goal is strictly positive overall expected gain over handing back immediately and nonnegative expected gain within each report. Our test suffices by requiring **strict** improvement in both groups. If one branch always hands back immediately for free, its zero contribution is known by design.

## Learn which mismatch bound to use

Fix one report group. Within a stratum of mass m write a and k for the ordinary masses implementing A and B in that group. Write b for protected B mass in the **whole stratum**. All masses include stratum probability. Mismatch is at most each of $a+k$, $b+k$ and $m-b+a$. For instance a wrong A needs a protected B, and all implemented B could be wrong. The minimum gives the sharp upper bound for this group.

For each assignment choose one column below per stratum from **earlier cases only**. The first row is zero outside the selected report group. The second row applies regardless of group because X is unavailable. Each entry gives the observed penalty.

| Arm | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Ordinary | Implemented either | Implemented B | Implemented A |
| Protected | 0 | Y is B | Y is A |

Use indicators. On ordinary cases set the score Z to twice the following quantity within the group and zero outside it.

$$
.25\,1\{\text{implemented}\}-\text{fees}-\text{penalty}.
$$

On protected cases take minus twice the penalty. The factor two cancels random assignment. Conditional on the past, averaging over fresh cases and their assignments gives a lower bound on that group's **unconditional contribution** to expected gain. Its sign agrees with conditional gain. We need no estimate of group size. The bound also holds against the worst compatible coupling for that group.

One selector adds up earlier scores for each column within each stratum, then takes the largest sum, breaking ties by column order. All three prospective scores can be reconstructed after observing a case. Never use them to change that case's choice. Learning here changes only the calculation, leaving the service fixed.

## Stop without paying for each look

For a stake $0<\lambda<1/2$ multiply a balance initially equal to one by $1+\lambda Z$ on each assignment. Since $-2\le Z\le .5$, it stays nonnegative. Under the null that this group's guaranteed contribution is nonpositive, its conditional expected multiplier is at most one. A fixed weighted average of such balances has the same supermartingale property. Stopping that average at its first crossing of 20 or at any finite horizon gives expectation at most one by iterating the conditional inequality. Thus the crossing probability is at most .05. Increasing the horizon gives the same bound over all times.

Keep one such average per report. Certify when **each has crossed at least once**, possibly at different times. If the desired claim fails, at least one group has a true null. A false certificate requires that group's crossing, which proves the .05 bound without independence. This does not authorize separate discoveries about whichever group crossed, restarting after a loss, or choosing among services after looking. Stopping without both crossings is inconclusive.

## A fictional run and a finite planning bound

Let W be a fair bit used only for evaluation. In the ordinary arm the service pays .02 for a signal and proposes its plan even on disagreement. Conditional on W the report and proposal have these percentages.

| | Propose W | Propose the other plan |
| --- | ---: | ---: |
| Report W | 93 | 2 |
| Report the other plan | 4 | 1 |

Four fifths of each cell execute after fresh permission. The rest hand back. In the protected arm Y differs from W with probability .04. Both reports overlap in both strata. These numbers specify observable laws. To see the guarantee for group A, in stratum A the implemented masses **conditional on the stratum** are .744 and .016. Column 1 bounds mismatch there by .056. In stratum B column 0 charges the entire .040 implemented share. Averaging gives .048. Subtract this and .010 in fees from .25 times .40. The resulting contribution is .042, and symmetry gives the same for B.

Use stakes $(1,4,16,32,56)/128$ with equal weights. For each stake put half the initial balance on the learned selector and half uniformly on the nine fixed maps from two strata to three columns. This shares evidence without choosing the best-looking stake afterward. With CPython 3.12.2, `python -I -B anytime.py` uses seed 1401, integer threshold comparisons and no external packages. The two averages first crossed at assignments **192 and 261**. The script continues to 4,096 for diagnostics. These times describe one simulated stream.

For a prospective guarantee take the best fixed map above for each group at stake 1/8. It already has weight 1/90. Direct enumeration gives

$$
R=E[(1+Z/8)^{-1}]=451706647/453152850.
$$

The expected reciprocal of this component's balance after n cases is $R^n$ by independence. If the group has yet to cross, that component is below 1,800. Markov's inequality and a union bound over the two groups give noncompletion probability at most $3600 R^n$. The script checks this falls below .05 at **3,499 assignments**. This conservative power bound uses the stipulated observable laws. Error control above needs no such numerical forecast.

Larger stakes can cross sooner and lose much more on a rare error. At stake 56/128 a score of −2 removes seven eighths of the balance. A fixed finite grid need not detect every tiny improvement. Enumerating all maps also scales poorly. One can give more weight to plausible maps at the outset, use only the learned selector, or choose stakes within range from earlier cases. Fix each stake **before seeing even the current W**. The mean inequality averages over strata and can fail within one. Recompute the power bound for any changed design.

## Try to fool the audit

* Pool the strata. The best observable lower contribution falls to −.310 per group. Neither crosses.
* Replace Y by an independent fair bit. True gain is now −.110 per group. Neither crosses. On this same stream let the learned selector illegally inspect the current arm and outcome. It can always avoid the penalty, giving that selector mean score +.090. The contaminated averages falsely certify by assignment 179.

These controls illustrate the assumptions. The probability proof gives the protection. A finite audit cannot itself authorize a trial, verify the gate, or justify transfer to a changed service, population or disclosure practice. Delayed or missing dispositions, stopping that changes future cases, and fees outside the stated range need a new argument. Count protected assignments, screening and execution burden before comparing designs.
