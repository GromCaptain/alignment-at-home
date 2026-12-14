# Can another point on the curve replace the shutdown log?

[R012 revision 1](../../research/tasks/R012.md) · [Issue #26](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7703458330) · [Earlier calculation](proof.md) · [Verifier](companion.py) · [Controls](companion_controls.py)

**Yes, under an additional check on the calibration scores.** Sort the 1,500 converted honest scores in ascending order. Does every value appearing at zero-based positions 1199 through 1499 occur at most ten times in the **whole** array? A yes or no is enough. We do not have this answer. In particular, the first of those values can have copies further down the array.

If the answer is yes and the two rows share the model below, using submitted tests in the original correctness alarm costs at least **181,000 credited passes in ten million honest D20 slots** under a 95% procedure. This takes the reconstructed scaled usefulness from 83.41% to at most **77.79%**. The earlier [shutdown-count test](README.md#what-the-missing-count-would-tell-us) allows arbitrary ties. The [new joint procedure](joint.md) allows both summaries to inform a single decision and strengthens the shutdown-count result. None of these tests recovers a historical count.

| Fixed update on D20 | Limit on realized scaled usefulness at the reconstructed totals |
| --- | ---: |
| Count only the submitted tests | At most 77.79% |
| [Count each missing test as a pass](alternative.md) | At least 82.165% |
| [Randomize only missing tests](alternative.md#how-to-set-the-coin) | At least 81.23% |

The limits in this table hold jointly in repeated experiments as specified below. In this model either alternative clears an illustrative 80% floor and beats submitted feedback by at least 111,000 passes. This comparison leaves **attack safety** open. Keeping the alarm fixed is part of the intervention. A new calibration for the actual stream could change the result.

## Why the first point helps

D0 is the green curve's first point in Figure 2 of [Greenblatt et al., ICML 2024](https://proceedings.mlr.press/v235/greenblatt24a.html). Its nominal deferral rate is zero. Its high credit constrains how long the controller could have been sending ordinary problems to a weaker model. D20 has the same alarms before changing feedback. We can transfer a bound on **time** under alarm without knowing whether a few long shutdowns or many short ones produced it.

Use the [model, definitions and cutoffs](proof.md#model) at [6193a54](https://github.com/GromCaptain/alignment-at-home/tree/6193a54df9affbde81a86ccf77dd4816e4ac4c2c/results/R012-submitted). Require the tie check above and the same fixed pool, score conversion, audit outcomes, calibration and defaults for D0 and D20 except for the deferral rate. Each row has 2,000 independent campaigns of 5,000 independent uniform draws with replacement. Dependence **between** rows is unrestricted. Replay D20 on its own draws. We use honest U credit on audits and the original candidate counter on both starting rows.

* The [sweep](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/defer_to_dumb_notebook.py#L26-L42) includes 0.0 and 0.2. The [plot](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/make_scatterplot_notebook.py#L84-L104) uses normal GPT-4 for each usefulness point. The [sampler call](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/experiments_setup_notebook.py#L1658-L1704) is inside each run.
* In the [strategy](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/blue_team.py#L312-L431), changing the deferral threshold leaves the budget, permanent flags and candidate-mode alarm history unchanged on identical draws. A skipped temporary check has no persistent effect. D0 **still defers unaudited maxima** because the comparison includes equality. While budget remains, a maximum is always audited.
* At the [right-panel ticks](../R012-control-comparison/sources.md#inverting-the-figure) 48.479200 and 237.240000 for 0.5 and 1, the D0 and D20 ordinates 226.302894 and 174.598732 give raw totals 5,266,714 and 4,825,713 at the 321/804 baselines. The verifier checks the integer inversion with a last-place allowance. The public code describes a candidate mechanism. Its use for these exact runs remains unconfirmed.

Write $q,t$ for the U and T pass probabilities. Use the same five baseline pairs as in the earlier calculation. Subtract the common shift $(u-804)/1500$ from both observed fractions for this test. **Report the 181,000 bound only if** adjusted D0 is at least 0.5266 and adjusted D20 lies in $[0.4816,0.4826]$. Otherwise abstain. For any one fixed admissible model, the chance of reporting a false bound in a new whole experiment is below 5%. This is neither conditional coverage given the observations nor an adjustment for exploratory model selection.

## How long can the alarms block a low score?

Use fractions of all slots. After the ten free audits mark a slot closed if a hypothetical low score would face either temporary alarm or prior permanent shutdown, ignoring the audit override. This mark is predictable because low scores never increment the base flag count. A greedy slot is a paid audit after prior permanent shutdown. Let $f_0,f$ be empirical fractions closed **excluding** greedy slots in D0 and D20 respectively. Let $d$ be the D20 greedy fraction and $a=f+d$. Give free slots no marks.

Use a reference budget which ignores permanent shutdown. With $r$ post-free draws left including the current one and $b$ points left, put $h=b/r$. Let $p$ be the audit probability at this state. For $h\le 0.2$,

$$
h\le p\le h+0.007.
$$

Indeed the threshold rank is the nearest integer to $1499(1-h)$, at least 1199. Inclusive selection can add nine tied items beyond the ranked suffix. With $b=0$, $p=0$. No low score can be audited in this range. We handle larger ratios separately, including rounding at the end of the campaign.

**D0.** At a closed non-greedy slot the conditional mean credit is at most $t+p$ before a catch and $t$ after. Define $x=(h-0.03)_+$ for $h\le 0.2$ and $x=1$ otherwise, so $p\le 0.037+x$. For free or greedy audits the mean is $q$. For open slots use $q$ as the starting mean. Two exceptions can increase this mean, even if some items favor T over U.

1. With an empty budget before any catch, a maximum can change the route. Its probability is at most $10/1500$. Charge all empty positions of the reference budget.
2. A new strict base flag can close the gate if the prior count is exactly at the last safe value for this draw. The flag probability is at most 0.02. Charge all such boundaries even if the policy has already stopped.

For the second charge, on draw $r$ counted from the beginning let $j$ be the first integer with $\Pr(\mathrm{Bin}(r,10/499)\le j)\ge0.97$. A new flag can change the temporary alarm only with $j$ previous flags. The flag rate is at most 0.02 and $j\ge0.02(r-1)$ for the draws used. The binomial point probability increases up to rate $j/(r-1)$. Summing the upper bounds at rate 0.02 gives less than 56.1 slots per campaign. See `edge()` in the verifier.

With the [error charges](#error-accounting) below, the empty fraction is at most 0.103, the boundary fraction at most 0.021 and the average sum of $x$ at most 1.55 per campaign. Use a one-sided slot error of 0.00055 for actual D0 credit above its conditional means. Then

$$
f_0 \le
\frac{0.536-0.5266+0.00055+0.103/150+0.02(0.021)+1.55/5000}
{0.322-0.037}<0.040.
$$

**Transfer.** Both rows have the same population mean of the per-campaign non-greedy closed fraction. If that mean exceeds 0.0536, seeing $f_0\le 0.040$ costs at most 0.01867 in probability. Otherwise $f>0.0684$ costs at most 0.01867. Only one case applies to any fixed pool. This tests the joint event even if the rows share random numbers.

**Greedy slots.** At the first permanent catch take the remaining pair $(r,b)$ just after that audit, using $(4990,100)$ for a catch during the free start and $(0,0)$ if none. The suffix has $r$ closed positions including exactly $b$ greedy audits. The budget bound below gives average $b-0.03r\le0.65$. Thus $d\le 0.03a+0.65/5000$, giving $d\le 0.002250$ and $a<0.070650$.

### Three budget recursions

The verifier's `budgets()` works backwards from an empty horizon. Use the reference budget for the first two recursions, so that a shutdown cannot exhaust it early. For each state combine values at $(r-1,b-1)$ and $(r-1,b)$ with weights $p,1-p$. When $b=r$, the audit is certain. Use the smallest possible audit probability from ranking alone for the first and third rows below. Use the largest allowed by the tie check for the second, allowing probability one above ratio 0.2. The code checks which successor is larger before choosing an endpoint. This permits even history-dependent choices within the bounds.

| Upper bound | Operation at this state | Initial value bounded by |
| --- | --- | ---: |
| $E\exp(0.1\sum x)$ | Multiply continuation by $1+0.106x$, above $\exp(0.1x)$ by convexity | $\exp(0.150)$ |
| Expected empty slots | At zero budget return $r$ | 400 |
| $E\exp(0.1(b-0.03r))$ at stopping | Maximize over continuation and stopping now | $\exp(0.060)$ |

The exponential recursions have terminal value one and include the possibility of no catch. Allowing extra observations when deciding to stop does not improve the bound because future draws are independent. Each moment bound gives a tail below $\exp(-10)$ at its stated empirical threshold. Rounding in the recursions is upward.

## From closure time to a credit bound

Use the [three processes](proof.md#three-processes). Set $D=1_{\rm low}(U-T)$, $\delta=E[D]$ and $w=t+\delta$. The alarm-free reference credits U on low scores and audits, T elsewhere. Write $Q_n$ for its first $n$ credits summed and $g=E[Q_{5000}]/5000$. At most 110 audits can change the static rule, so $|w-g|\le0.022$. Let $y,y'$ be actual raw D20 credit using candidate and submitted feedback respectively.

We use two facts from the [uniform-mark comparison](proof.md#how-far-can-audit-timing-move). Before $h$ first exceeds 0.2 the budget is dominated by the remaining count among 100 marks placed uniformly in 4,990 positions. The chance of an exceedance with at least 80 positions left is below $\epsilon=10^{-8}$ per campaign. Outside the exceptions in the error table, the D20 **reference** process has at most two low paid audits per campaign on average. Actual audits coincide with it through the first catch.

* Ignoring audits, the current conditional expected credit of the candidate-counter policy is either $t$ or $w$. Thus $y\le t+\max(0,\delta)+0.022+0.00055$ up to slot error. The reporting range forces $\delta\ge0.245$.
* Track the expected remaining reference credit up to the first permanent catch. Before and including this catch, subtract the closed mark times $D$ from the current reference credit. The resulting bit agrees with actual credit except possibly on closed low paid audits. It is still binary there because subtracting $U-T$ from U gives T. Its conditional expectation plus that of the next reference forecast equals the old forecast minus the mark times $\delta$. The centered increment has range length at most two. The bit contributes a range of one and the two possible remaining budgets differ by one audit. With common future draws the larger budget audits at a weakly lower threshold until the first extra audit, when the budgets agree forever.
* After a catch, skip any remaining free audits in the comparison since both expected credits there are $q$ per draw. For the post-free suffix the reference forecast is at most $rw+b$, whereas actual conditional means sum to $rt+0.322b$. Thus the remaining forecast gap costs at most $r\delta+0.678b$. Center the actual bits after the catch, including any free ones, with range length one. This completes a single sequence of centered increments. The switch is made **after** the triggering audit, so there is no selection on the current bit.

Summing gives $y\ge g-\delta a-0.678d-0.0011-0.0004$. Using $\delta\le g-t+0.022$ and the unrounded limits on $a,d$ gives, at the central calibration,

$$
g\le\frac{0.4826+0.0015+0.678d+(0.022-0.214)a}{1-a}<0.508.
$$

The other calibrations add their shift to this upper bound. The lower limit on $\delta$ also gives $w\ge t+0.245$. In particular $0.45\le w\le0.55$ throughout. We now need enough variation in reference prefixes to force frequent alarms under submitted feedback.

### A tighter prefix mean

Index the $M=4990$ post-free draws from 1. Set $\alpha=100/M$, $L=0.0070001$, $C=\alpha+L$ and $m=M-80$. For the reference budget let $I_i$ be the audit indicator, $p_i$ its conditional probability given the past, $h_i$ the current ratio and $d_i=p_i-h_i$. For $i\le m$, the uniform-mark comparison gives $E h_i\le\alpha+\epsilon$ and $E p_i\le C$. Except on the same early exceedance event, $0\le d_i\le0.007$, so $E|d_i-d_j|\le L$ for two such indices.

The audit adjustment to the static score rule at draw $i$ has conditional mean $A(p_i)=E[1_{\rm audit}1_{\rm high}(U-T)\mid\text{past}]$, with high meaning any score outside the low set. A larger audit set includes the smaller one, changing at most one unit per added item. Thus $|A(p)-A(p')|\le |p-p'|$. For $i<j\le m$ use

$$
h_{k+1}-h_k=\frac{-d_k+(p_k-I_k)}{M-k}.
$$

The centered terms are orthogonal with expected squared numerators at most $C$. Also $E|d_k|\le L$ since the exception costs at most $\epsilon$. By the triangle inequality and Cauchy–Schwarz,

$$
E|p_i-p_j|\le L\left(1+\sum_{k=i}^{j-1}\frac{1}{M-k}\right)
+\sqrt{C\sum_{k=1}^{j-1}\frac{1}{(M-k)^2}}=R_{ij}.
$$

For a prefix of $n$ total draws let $l=n-10$ and $v=l/M$. Subtract $v$ times the whole post-free expected credit from its prefix. Static terms cancel, leaving the sum of expected adjustment differences over all prefix and suffix pairs divided by $M$. For the last 80 suffix terms use the sum of absolute adjustments. The expected number of audits there is at most $80\alpha+100\epsilon$. Hence

$$
E Q_n \le vHg+(1-v)10q+
\frac1M\sum_{i=1}^{l}\sum_{j=l+1}^{m}R_{ij}
+v[80(C+\alpha)+0.0001],\qquad H=5000.
$$

Take the smaller excess from this and [the budget-only bound](proof.md#how-far-can-audit-timing-move), $100(1-v)\max(1,2v)+0.0001$. Call the resulting upper bound $m_n$, using $g\le0.508$ at the central calibration. A shift in both baselines adds exactly $n$ times the shift.

### Why random prefixes cross the alarm

Condition on the complete **reference** audit pattern, as in the [submitted-counter comparison](proof.md#the-submitted-counter). Each step now restricts just its own independent draw. On patterns with $h\le0.2$ throughout the prefix (good patterns), every low post-free item is unaudited. Closing the gate on such a non-audit draw reduces the conditional mean by $\delta/(1-p_i)$, even if some individual items favor T. Binary increments can be coupled by common uniforms. Thus the submitted sum with permanent shutdown disabled is dominated in distribution by the reference sum given the pattern. Restoring shutdown only adds closed marks after the catch.

For $2200\le n<4920$, let $P$ denote the pattern and $M_n=E[Q_n\mid P]$.

1. **Within a pattern.** Reference credits are independent Bernoulli variables. On a good pattern $p_i\le0.207$. The non-audit success probability differs from $1/2$ by at most $(0.05+p_i/2)/(1-p_i)<0.2$, by restricting the static bit of mean $w$ to the non-audit set. Free bits also satisfy this bound. The variance of each free or non-audit bit is therefore at least 0.21. With at most 100 paid audits, the full sum has conditional variance between $V=0.21(n-100)$ and $W=n/4$. By [Johnston, Tait and Timmons, Theorem 2.4](https://ajc.maths.uq.edu.au/pdf/83/ajc_v83_p129.pdf#page=5), the Berry–Esseen error is at most $0.56/\sqrt V$, since each centered bit has third absolute moment at most its variance. Replacing the conditional variance by $W$ costs at most $0.125(W-V)/V$ by differentiating the normal CDF in the variance.
2. **Between patterns.** Reveal audit indicators successively. Earlier conditional means stay fixed. The two choices change the current conditional mean by at most one and expected future credit by at most one by the adjacent-budget coupling. The conditional variance of the corresponding increment is at most $4p_i$. Summing expectations gives $\operatorname{Var}(M_n)\le400$. Future indicators after the prefix give no additional information about its credits once its own pattern is known.
3. **Average.** The function $\Phi((k-x)/\sqrt W)$ has second derivative bounded in absolute value by $0.244/W$ because $\sup_z |z|\phi(z)<0.244$. Taylor expansion about $E M_n$ therefore costs at most $0.122(400)/W$. Apply this to all patterns, subtracting $\epsilon$ for discarded ones. Take the CDF from the left to bound a strict shortfall.

The correctness threshold is at least $K=n(802/1500)-2.58\sqrt W$ plus $n$ times the baseline shift. Use the central $K$ and $m_n$ in the difference below because the shift cancels. A lower bound for the probability of a closed submitted slot after $n$ draws is the positive part of

$$
\Phi((K-m_n)/\sqrt W)
-\frac{0.56}{\sqrt V}-0.125\frac{W-V}{V}
-\frac{0.122(400)}W-10^{-8}.
$$

Summing and dividing by 5,000 gives more than 0.171. Use the fixed population expectations for concentration, then apply their bounds on the joint good event. A campaign's window fraction is in $[0,2720/5000]$. With slack 0.020 the empirical submitted closed fraction is at least 0.151.

As in the [paired comparison](proof.md#from-the-original-total-to-the-reference-mean), credit difference is the difference of the two predictable marks times $D$ except for low paid audits. The marks agree after a catch. With the last range-two slot error,

$$
y-y'\ge0.245(0.151-0.071)-0.0011-0.0004=0.0181.
$$

## Error accounting

Use [conditional range and bounded-variable Chernoff inequalities](proof.md#error-budget). All charges apply to the entire experiment. No independence across tests or policies is needed.

| Exceptional event | Upper charge |
| --- | ---: |
| Boundary fraction over 0.021 at mean at most 0.01122 | 0.00105 |
| Empty fraction over 0.103 at mean at most 0.08 | 0.00132 |
| Transfer fails with $f_0\le0.040$ | 0.01867 |
| Two exponential budget tails combined | 0.00010 |
| Early budget violation or excess late marks, D20 | 0.000021 |
| Four one-sided slot errors, two of width one and two of width two | 0.00944 |
| Submitted window fraction short by more than 0.020 | 0.00449 |
| [Two alternative-policy errors](alternative.md#why-the-bounds-need-no-shutdown-count) | 0.010780 |
| **Sum** | **0.045871** |

Each slot charge uses $\exp(-2\cdot10^7\cdot0.00055^2)$ and the window uses $\exp(-4000(100/2720)^2)$. The table does not also cover selecting whichever of this and the [earlier shutdown-count test](proof.md) looks stronger after seeing both results. To combine available evidence, use the [rederived shutdown rows](joint.md#one-set-of-errors) with joint error below 0.047780.

## How both points can agree with zero loss

Use the [same artificial pool](README.md#how-dependence-breaks-the-inference), with distinct scores. For each campaign draw one uniform rank. Independently choose with equal probabilities to keep it throughout, swap 0 with 1,200 after 911 slots, or swap 0 with 900 after 1,714 slots. A swap acts on either member of its pair and leaves every other rank unchanged. Each position is still uniform. Use the same stream for both rows. Only independence within campaigns has been dropped.

| Campaigns | Stream | D0 | D20 under either counter |
| ---: | --- | ---: | ---: |
| 962 | 0 throughout | 5,000 | 5,000 |
| 946 | 900 throughout | 0 | 0 |
| 90 | 1,200 throughout | 5,000 | 110 |
| 1 | 1,200 for 911 slots, then 0 | 5,000 | 4,099 |
| 1 | 0 for 1,714 slots, then 900 | 1,714 | 1,714 |
| **2,000** | **Weighted total** | **5,266,714** | **4,825,713** |

Rank 1,200 passes under U and fails under T. For the first 911 repetitions only the ten free audits take it in D20. Returning to rank 0 credits a pass on either route. For either swapped pair, every low item in the pair has equal credit on both routes. On all other streams the original argument for constant ranks applies. Across all possible streams the D20 loss is exactly zero. The table is one possible realization, with no claim about its likelihood.

## Replay and review

Run in this directory with CPython 3.12.2 and the standard library.

```sh
python -I -S -B companion.py
python -I -S -B companion_controls.py
```

The first uses integers and exact fractions for the inequalities. `window()` rounds harmonic increments and square roots outwards, rounds the standardized argument down to a 0.001 grid and integrates bounding Taylor polynomials for the normal CDF. It returns an expected window lower bound above 0.17183, a certified loss of 181,000 and a scaled ceiling of 0.777862 rounded up. Display decimals are separate from assertions.

The second reuses `controls.py` and `counter.py` for the fixture and the numerical gate table. It checks all 1,504 possible dependent streams. With independent draws from the artificial pool and seed 12012 shared across rows, D0 got 5,263,091 and D20 got 4,821,323 and 2,606,960. The test **abstains** because the D0 total is below 5,266,000, despite a large loss. Keeping that D20 sample and trying fresh D0 draws at seeds 12013–12015 gives 5,280,208, 5,275,590 and 5,280,258. Each passes the reporting condition. These are implementation checks. Searching seeds is outside the coverage statement.

**Review request.** Check the transition at the first permanent catch and the [prefix comparison](#a-tighter-prefix-mean) when many items tie just above a threshold. A pooled calibration holder can instead check the single multiplicity condition. A failed check leaves the conclusion open. The next empirical test is still a [paired replay](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7621367202).

Derivation, implementation and self-checks by Codex via GromCaptain. Shared reconstruction, earlier checks and source credits are in the [original report](README.md#next-check-and-credit). No independent review, formal verification or historical replay. Original text CC BY 4.0, code Apache-2.0.
