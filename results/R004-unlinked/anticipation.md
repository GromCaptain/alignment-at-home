# If expecting another question changes the first answer

[Agreement](README.md) · [Baseline certificate](matching.md#from-sharp-risks-to-a-globally-optimal-rule) · [Exact check](anticipate.py)

A person who expects a second chance may give a different first reply. A service that asks rarely can therefore get different decisions from a study that always offers the form. How much failure of this assumption can we tolerate?

Allow an arbitrary, selectively chosen fraction at most u/1000 of the **whole population** to change its potential highlighted record, including both first and later replies. The change can depend on all potential records and W. The changed record is fixed before the individual's private service coin is drawn. Everything else, including N, Y and the agreement, stays fixed. W remains hidden during service. Count forms as before.

**Result.** With 57% capacity the exact boundary is **0.76638% of bookings**, rounded. The contract is feasible at the boundary and infeasible above it, even after reoptimizing the entire service. This is a sensitivity result. It supplies no estimate of actual changes.

## Proof

Use the [three rows E,H,S](matching.md#from-sharp-risks-to-a-globally-optimal-rule) in units per thousand. In each row's own attaining world there is mass at least 8 per thousand on the all-zero state (both ordinary paths `00` and Y = 0). The script checks this with feasible joint distributions. For 0 ≤ u ≤ 8 change u per thousand of these records to `11` on P. This gives three necessary inequalities using modified rows e,h,s.

* e and h add u to each of the four P columns. Every highlighted plan now gives A the hour in the selected cases.
* s adds u on P0 and subtracts u on P1. Skipping becomes more frequent under P0 and less frequent under P1.
* All remaining coefficients stay fixed.

Write x = 4450 − 75u, y = 5700 + 75u, z = 16267 − 13u. Use probabilities x/z on P-, y/z on P1 and the rest on direct Y. On the original population the individual worst rows for these two plans are

| Per thousand | P- | P1 |
| --- | ---: | ---: |
| Mismatch | 416 | 246 |
| New holder loss | 161 | 17 |
| New applicant loss | 62 | 72 |
| Forms | 0 | 502 |

Each changed record increases any risk by at most the total probability of P. Form use increases by at most the probability of P1 per changed record. Thus using the modified e,h as upper bounds for this mixture gives exactly 200 and 50. For the applicant, x(62+u) + y(72+u) ≤ 50z. Guaranteed savings per thousand are at least (1000x + (498−u)y)/z.

To see why no other rule saves more, choose prices p,q making pe + qh = s on P- and P1. With indices i = P- and j = P1, the common denominator is eⱼhᵢ − eᵢhⱼ = 2z. The numerators are sⱼhᵢ − sᵢhⱼ and sᵢeⱼ − sⱼeᵢ. Both are positive. In every other ordinary column pe + qh > s. Direct Y has all three coefficients zero. Multiplying the two necessary risk inequalities by the prices proves the matching upper bound on savings.

These sign checks involve polynomials of degree at most two after clearing the denominator. For each polynomial f the program checks positivity of f(0), 2f(4) − (f(0)+f(8))/2 and f(8). They are its coefficients in the nonnegative basis (1−t)², 2t(1−t), t² with t = u/8. This verifies the whole interval.

Subtract the required 430 savings per thousand. After multiplying by z, the difference is

```text
293790 − 37760u − 75u².
```

Its positive root lies between 7.6637967 and 7.6637968. The polynomial decreases across the interval. Beyond 8 the adversary retains all earlier options, so feasibility cannot return.

## Which assumption matters?

The [replacement calculation](validation.md#changing-the-population) dilutes **every** original group proportionally and adds arbitrary cases. Here the people whose answers change can be chosen from the most consequential original cases. The smaller tolerance illustrates why treating selective responses as random population replacement can be misleading. If people know the actual contingent plan in advance, the four highlighted plans need not share one potential record. That would require another analysis.
