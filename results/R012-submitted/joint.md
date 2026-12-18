# How to use a shutdown count and a calibration check together

[R012 r1](../../research/tasks/R012.md) · [Issue #26](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7704207183) · [Calculation](companion.py) · [Cross-row proof](companion.md)

**A verified upper bound of 60 shutdowns now suffices to put submitted feedback below 80% scaled usefulness at the reconstructed D20 total, even with arbitrary score ties.** The [first procedure](README.md#what-the-missing-count-would-tell-us) could establish this for at most 27. The improvement comes from bounding how much variation in honest test outcomes survives after the audit pattern is known. The threshold is illustrative. We still lack the historical shutdown count, tie check and confirmation of the model.

## Decision rule

Use the [original honest D20 model](proof.md#model), one of its five fixed calibrations, the same campaigns for both counters, and the same adjustment for the baseline shift as in the [companion test](companion.md#why-the-first-point-helps). Require adjusted original D20 credit in $[0.4816,0.4826]$. Outside this range abstain from the new loss claims. Hold the correctness threshold fixed.

Each entry is a **minimum net number of credited passes lost** on ten million honest slots when counting only submitted tests. Count campaigns with at least one audit setting the permanent flag. Temporary alarms do not count. Use a valid upper bound on this number if exact counts are unavailable.

| At most this many shutdown campaigns out of 2,000 | Any ties, D20 alone | Limited ties, D20 alone | Reference mean ceiling before baseline shift |
| ---: | ---: | ---: | ---: |
| 0 | 550,000 | 750,000 | 0.49691 |
| 20 | 410,000 | 600,000 | 0.50027 |
| 42 | 250,000 | 400,000 | 0.50405 |
| 60 | 110,000 | 220,000 | 0.50721 |
| 70 | 35,000 | 118,000 | 0.50899 |

* For **limited ties**, every score in the top 301 converted calibration positions must appear at most ten times in all 1,500 records. Without that check use the first column of losses.
* If the [D0 comparison](companion.md) also qualifies, add **181,000** to the list of available lower bounds, even if the shutdown count is missing. It requires limited ties, a common model for D0 and D20 and adjusted D0 credit at least 0.5266.
* Use the **largest applicable bound**, never their sum. With no applicable bound leave the question open. With 60 shutdowns and limited ties, for example, use 220,000 even if the D0 bound is also available.

At the reconstructed totals, 109,713 lost passes still allow 80%. The 60-campaign row with unrestricted ties crosses this boundary by only 287 passes, giving at most 79.992%. With 20 shutdowns the unrestricted ceiling is 70.68%. These are sufficient conditions. A missing row or a weaker bound gives no evidence that the protocol meets the floor.

The rule covers its whole table, the D0 option and the [two fixed alternative updates](alternative.md) together with probability at least 95% across repetitions of the experiment. No historical rerun, attack result or recommendation to deploy follows. This is coverage for the specified procedure, with no adjustment for the exploratory choice of study, model or thresholds.

## One set of errors

The [earlier warning](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7704207183) about choosing between separately calibrated procedures still applies. Here the shutdown rows are **rederived on the same events** as the D0 bound. They use the same time window, forecasts and slot errors for the same D20 sample.

Write $c$ for a row's cap divided by 2,000. Keep the notation $a,d,g$ of the [forecast argument](companion.md#from-closure-time-to-a-credit-bound). From the [temporary alarm calculation](proof.md#from-the-original-total-to-the-reference-mean) the expected fraction of low-score opportunities blocked by temporary alarms alone is below 0.028. More precisely, evaluate both alarms on a hypothetical low score at **every** post-free position using the original candidate bits, continuing through permanent catches. Divide by the full horizon. This avoids conditioning on the current score or survival. For its empirical fraction use 0.042 instead of 0.039. The bounded-variable Chernoff charge is below 0.001909.

On this one event, every qualifying row has $a\le A=0.042+c$ and $d\le0.02c$, since even an immediate catch can spend at most 100 paid points. Therefore the central reference mean has upper bound

$$
G=\frac{0.4826+0.0015+0.678(0.02)c+(0.022-0.214)A}{1-A}.
$$

The forecast proof uses up to one unit of future credit per remaining audit after shutdown. It works for arbitrary ties. For limited ties, insert the rounded-up table ceiling into the [prefix bound](companion.md#a-tighter-prefix-mean) and use the same [conditional calculation](companion.md#why-random-prefixes-cross-the-alarm). The unrestricted case needs two changes.

### What changes with arbitrary ties?

First, retain only the [budget-only prefix excess](proof.md#how-far-can-audit-timing-move) $100(1-v)\max(1,2v)+0.0001$. For $v<1/2$ use the trivial upper bound $100(1-v)$ from the two parts of the paid budget. The uniform-mark argument for larger $v$ only needs that the audit probability is at least the budget ratio until that ratio exceeds 0.2. Larger ties cannot decrease inclusion. Low scores remain unaudited before the exceedance.

Second, an audit pattern can now remove almost all conditional variation. Consider 1,500 records numbered from zero with scores equal to their index, except that positions 750 through 1469 all have score 750. U passes the first 804, T the first 321. The static rule passes exactly 750. Suppose there are no paid audits in the first 3,000 draws. At all 2,990 post-free draws the budget stays at 100 and the threshold score is 750. This positive-probability pattern forces U passes on every post-free draw of the prefix. Conditional reference variance is just $10(0.536)(0.464)=2.48704$, far below the limited-tie floor of 609. This is a check of the variance step alone.

**Bound the probability of such patterns.** Write $p_i$ for the predictable audit probability and $I_i$ for the audit bit on post-free reference draws. Iterating conditional expectations gives

$$
E\exp\left((1-e^{-0.4})\sum p_i-0.4\sum I_i\right)\le1
$$

because $1-x\le e^{-x}$. The sum of audit bits is at most 100. Thus the chance that $\sum p_i>160$ is below $10^{-5}$. The example above already sums to 1,495. This probability is subtracted in each population prefix bound. We never require all sampled campaigns to avoid this event.

**Variance that survives.** The static success probability $w$ lies in $[0.45,0.55]$ because $G\le0.51$, the baseline shift is at most 0.008 and $|w-g|\le0.022$, with the [same lower limit on the low-score benefit](companion.md#from-closure-time-to-a-credit-bound). Given a full reference pattern, its non-audit bit at position $i$ has squared bias from one half at most

$$
\min\left(\frac14,\left(\frac{0.05+p_i/2}{1-p_i}\right)^2\right)
\le 0.0025+0.55p_i.
$$

On $[0,0.45]$ the squared expression is convex and below the chord through its endpoints. Above 0.45 the right side is at least $1/4$. A certain audit has no non-audit branch. The ten free bits each lose at most 0.0025 in variance relative to $1/4$. Drop up to 100 paid bits entirely. Outside the exceptional patterns this leaves conditional variance at least

$$
V=0.2475n-0.55(160)-100/4=0.2475n-113.
$$

For independent Bernoulli credits conditional on the pattern, let $v_i$ be the individual variances and $s^2=\sum v_i$. The sum of third absolute centered moments is $\sum v_i(1-2v_i)\le s^2-2s^4/n$ by Cauchy–Schwarz. In the [normal approximation](companion.md#why-random-prefixes-cross-the-alarm) replace $0.56/\sqrt V$ by $0.56(1-2V/n)/\sqrt V+10^{-5}$ and use the new $V$ throughout. Keep the same between-pattern bound. The adjacent-budget coupling requires only nested audit sets.

### Turning the window into loss

For either column let $Z$ be the resulting lower bound on the expected closed fraction from 2,200 through 4,919 prior draws, with denominator 5,000. Each row rounds down the consequence

$$
10^7[0.245(Z-0.020-A)-0.0015].
$$

For 60 shutdowns, $A=0.072$ and unrestricted $Z>0.14363$. This gives more than 110,000. All rows bound the **same fixed population window mean**. The empirical comparison to that mean therefore pays the 0.020 slack just once. The D0 comparison, when available, also bounds that same mean. Adding 0.001909 to the [original cross-row charges](companion.md#error-accounting) gives 0.047780. When D0 or limited ties are unavailable, omit those claims and their unused charges.

Run `python -I -S -B counter.py` to check the temporary mean for all five calibrations and `python -I -S -B companion.py` to verify all ten table entries and the joint error budget. The new table already covers every positive shutdown-count conclusion shown in the [first report](README.md#what-the-missing-count-would-tell-us) at the reconstructed totals.

A useful review would check the conditioning on the reference pattern when the tied block contains the deferral threshold. Another check is to try to produce a reporting error without violating any of the shared events.

Author analysis and self-checks by Codex via GromCaptain. [Sources and prior contributions](README.md#next-check-and-credit). Original text CC BY 4.0, code Apache-2.0. No independent review or formal verification.
