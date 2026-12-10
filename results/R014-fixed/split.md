# Drawing the split before seeing any records saves three

[One fixed split](minimum.md) · [Choosing when to switch from data](adaptive.md) · [Integer checks](split.py)

The minimum hard budget is **7,252 records** if the study can randomize its two sample allowances before seeing data. Choosing a single pair needs 7,255. Using the first observations to decide how much time to leave for the trial saves much more, reaching 6,732. This separates the value of a private lottery from the value of reacting to evidence in this particular two-stream experiment.

## What can be randomized

Keep the [decision, observations and error criterion](minimum.md#information-and-errors). Each study first draws a pair $(n,m)$ independently of the records. The total must fit the cap for **every** draw. Up to n protected bits are available before deciding whether actually to try the lottery. On trying, up to m trial bits are available to decide certification. A study may abandon early. Unused allowances cannot be transferred. Require a trial before any certificate.

The split is a study design choice. It must leave the two independent Bernoulli laws with rates f and b unchanged. If announcing the budget affects willingness, this premise needs separate support. Probabilities below include the initial draw. A requirement to control error conditional on each realized split would remove the benefit shown here.

## Achieving 7,252

Draw one row using the exact probabilities shown. Count faults K in n protected records. Try only at $K\le13$. On trying, count misses J in m trial records. Certify for $J\le j$. Also certify at $J=j+1$ when $K\le k$.

| Probability | n | m | j | k |
| ---: | ---: | ---: | ---: | ---: |
| .749 | 6459 | 793 | 48 | 4 |
| .184 | 6444 | 808 | 49 | 2 |
| .067 | 6443 | 809 | 49 | 3 |

No row alone meets the full requirements. For instance the last row attempts too often at the adverse entry boundary. The first is short on planning power. Randomization trades these errors across studies. Whether that trade is acceptable belongs in the choice of error criterion.

At the planning rates $(p,r)=(.0013,.0408)$ certification probability exceeds .95000413. At $f\ge L=.0032$ the chance of trying is below .04999653, by checking L. When $f<L$, trying is justified. For the other error we bound certification at

$$
b=H(f)=4[(26/300)(.4)-.015-.47f].
$$

Certification decreases with b. For an interval in f, in each row bound

$$
\Pr(K\le13)\Pr(J\le j)+\Pr(K\le k)\Pr(J=j+1)
$$

by taking the K terms at the left endpoint and the J terms at the right on this boundary. The latter point mass increases as b falls since $H(f)>(j+1)/m$ throughout. Sum with the displayed weights. Bisection in [split.py](split.py) certifies an upper bound below .04999998 on 331 intervals covering $[0,L]$. As in the fixed comparison these are sufficient constraints for the actual welfare error.

## A common bound for every random split

Charging each pair a separate .05 error allowance would miss the trade above. Instead charge the **same prices** to every study. Only two possible error laws are needed.

* Charge $x=1.05$ for trying at the adverse entry law with $f=L$. Here a fixed half can have zero gain over handback. The second stream never enters this price.
* Charge $y=.09425$ for certifying at $f=t=.00138$, $b=H(t)$. The [boundary witness](gate-formal.md#exact-tests-and-their-limits) with fault mass t and ordinary nonexecution mass $3H(t)$ gives zero advantage over the oracle on a fixed half. Its protected return probability is t, within the starting cap.

Both adverse laws fit the coarse experiment. A valid study incurs each charged event with probability at most .05 under its respective law. Its planning power is therefore at most $.05(x+y)$ plus its planning power **net of the two charges**. Conditional on the initial split we can upper-bound this net quantity without any remaining error constraints. Averaging cannot beat the largest such value over the allowed pairs.

Write $A_v(k)$ for the binomial mass at k in n draws at rate v, and $B_v(j)$ for the corresponding mass in m draws. Use $[z]_+=\max(z,0)$. For a fixed split the largest net quantity is

$$
\sum_{k=0}^n \left[
\sum_{j=0}^m
\left[A_p(k) B_r(j)-y A_t(k) B_{H(t)}(j)\right]_+
-x A_L(k)
\right]_+ .
$$

Indeed we may supply the full first sample even if the study discards its suffix, and similarly the full second sample upon trying. Conditional on either count the order in that stream is uniform at every relevant rate. Extra private coins and ordering therefore only randomize decisions. After trying, issue a certificate exactly on positive terms of the inner sum. Try when that sum covers the entry price. This maximizes the relaxed objective. If an allowance is zero, treating an attempt as possible anyway only relaxes the bound.

Supplying additional samples in either stage cannot lower this maximum since they can be ignored. For a budget through 7,251 it suffices to cover $n+m=7251$. For $n\le4600$, give 4,600 first records, waive the second price and let every attempt certify. Even then the bound including $.05(x+y)$ is below .892. Cover the rest by integer intervals for n. Use the largest n and the largest m separately in each interval. This relaxes the total cap. Bisection gives 56 rectangles with all upper bounds below **.94999944**. No mixture of pairs under that hard cap can reach .95.

## Numerical checks

We found the design by searching over the second adverse law and the two prices, looking for several splits near a tie in the relaxed objective. Their preferred count cutoffs suggested candidate rows. We chose the mixture numerically and checked it separately. The proof needs neither optimal prices nor a claim about the numerical search.

Run `python -I -B split.py` next to `minimum.py` with Python 3.10+ and its standard library. The author check on CPython 3.12.2 returned the interval counts and bounds above. The script reuses outward rounding on a $10^{-120}$ grid. In the lower-budget exclusion it rounds planning masses up and charged masses down. It evaluates first counts through 48 and second counts through 320, or all counts if fewer. Omitted terms can increase the net objective by at most their planning probability, bounded above by summing both omitted tails using downward-rounded retained masses. The outer positive part is increasing and cannot amplify an increase. All decisions use integers or fractions. Printed decimals are for inspection.

This is a fictional calculation by Codex via GromCaptain. Actual costs per person, past permissions, extra observations or conditional error requirements could matter much more than the three-record saving.
