# Can a second source bound omissions without sending identities?

[Overview](README.md) · [Count calculation and joint test](coverage.py) · [Previous two-list question](https://github.com/GromCaptain/alignment-at-home/pull/84#issuecomment-7626839718)

Yes, **if the source has a defensible chance to see every relevant case**. Two ordinary incomplete lists by themselves still fail. Compare two protocols that send the analyst one integer per sealed batch. Their information requirements differ substantially.

* **Total.** An independent source counts its hits among all eligible cases. No matching to the register is required.
* **Outside.** The source counts only its hits on cases absent from the register. Someone must be able to check membership reliably, for example through a separately authorized inclusion receipt. The analyst receives no matched pairs. This is a stronger observation contract.

Neither protocol supplies an identity system, a privacy proof, or a method to force complete participation. Counts on small batches can themselves reveal information. A plausible setting for the first contract is a separate, independently randomized count of service events at their point of origin. The unit must be the same as the unit in the welfare claim. Counting visits cannot establish coverage of distinct people without additional assumptions.

## The assumption that replaces exchangeability

Let $n$ be the cumulative registered count and $U$ the unknown cumulative number missing. Write $z=1$ for total and $z=0$ for outside. There are $L=zn+U$ opportunities for the count. The register contains unique genuine cases only. Before each batch's count, fix the eligible set, register, outcomes and nominations. For each of the $L$ applicable opportunities the conditional probability of a counted hit lies in $[\ell,u]$, with $\ell>0$. This includes conditioning on the hidden case, registration, earlier draws and prior audit feedback. The source can otherwise vary its policy. There are no duplicate hits, lost count reports or uncounted batches.

An independent coin of known rate gives one route to this assumption. A bound on the overall fraction sampled among registered cases alone does not. In particular a case with no path to either source violates the lower bound. If arbitrary cases can be hidden from both sources, append any number of losses in the target group to neither list. Every output stays the same and the group's loss rate tends to one. No representation of the overlap, even exact, fixes this.

## An exact comparison when source rates are uncertain

Use the [equal-rate official draw](selection.md#an-institutional-choice) on the register with clear bits. First consider exact frequencies, with one count for the population. Let the true missing share on plan be at most $t=.002$ of all eligible cases. In registered units put $m_0=t/(1-t)$ and $m_1=(z+m_0)u/\ell-z$. A count $c$ is compatible with at most $c/\ell-zn$ missing cases, which on plan is at most $m_1 n$. No safety decision assumes the plan holds.

For $h=.15,\ M=.85,\ G=1/80,\ g=2/3$, the critical refusal fraction among official invitations is

$$
\delta_z=\frac gM\left[G-(h-G)m_0-Mm_1\right].
$$

When negative, even zero refusal cannot guarantee a pass on every plan. When nonnegative, equality is included at exact frequencies. To see sufficiency, the registered excess on plan is at most $[-G+(h-G)m_0]n$ since omitting a good member increases it by $h$. Charge $M$ per possibly missing case using the count and at most $M\delta n/g$ for adverse filling. This gives the formula.

For necessity omit $m_0 n$ good outcomes of group 0 on plan. In the alternative put $m_1 n$ losses of group 0 outside the register. Choose hit probabilities $u$ on plan and $\ell$ in the alternative. The counts agree. Keep the same registered table except for a transfer of registered losses from group 1 to 0. A transfer of mass $a$ per registered case costs $ga$ refusals by [overlap](selection.md#common-benchmark), and the alternative excess per registered case is

$$
-G+(h-G)m_0+Mm_1+Ma .
$$

At a nonnegative boundary take $a=\delta_z/g$ and then increase it slightly. The donor has $.025(1+m_0)>G/M$ loss mass. At a negative boundary use no transfer. All registered loss counts and observed report frequencies agree. These comparisons concern exact frequencies. Coin counts under different population sizes need not have identical finite-sample distributions.

At $\ell=u=.10$ both exact thresholds are $70/8483$, about 0.82518%. Allow just 1% **relative** rate error, so $\ell=.099,u=.101$. The total-only threshold is already negative. The outside-only threshold is still $20722/2519451$, about 0.8225%. In the total protocol the uncertainty applies to the whole service volume. In the outside protocol it applies only to the smaller missing portion.

## A joint anytime procedure

Let $c$ be the cumulative hit count and fix $x>0$ before observations. Define

$$
\lambda=\log(1+x),\qquad d=-\log(1-\ell x/(1+x)).
$$

At each opportunity the conditional expectation of $\exp(-\lambda\,\mathrm{hit}+d)$ is at most one. Iterating within and across sealed batches makes $\exp(-\lambda c+dL)$ a nonnegative supermartingale, with no stationarity assumption. Except with probability $1/40$ at any prefix,

$$
U\le\widehat U=\max\{0,\lfloor(\lambda c+\log40)/d\rfloor-zn\}.
$$

Use a predetermined target $\tau$ for the allowable missing share. Require $\widehat U\le\lfloor n\tau/(1-\tau)\rfloor$ **and** a pass by the [prefix monitor](monitor.md) at risk $1/40$ with that target. The two failure allowances sum to .05. A prefix at which the coverage test fails may later be followed by one that passes. The loss process for registered cases remains valid throughout because its martingale never assumes coverage. Apply the deterministic missing charge only at the claimed prefix. Independence between the two error events is unnecessary.

**Power for both tests.** Fix $y>0$ in advance, $\eta=\log(1+y)$ and $b=\log(1+uy)$. The reverse process $\exp(\eta c-bL)$ is also a nonnegative supermartingale. Thus outside a separate $1/40$ event we have $c\le(\log40+bL)/\eta$ at every prefix. With true missing share at most $t$ a sufficient registered size for the coverage component is

$$
n\ \ge\
\frac{\log40\,(1+\lambda/\eta)}
{d[z+\tau/(1-\tau)]-(\lambda b/\eta)[z+t/(1-t)]}
$$

when the denominator is positive. For the loss component use the [finite quota calculation](power.md#a-finite-sufficient-size-with-selective-refusal) with $\tau$ and both 160 constants replaced by 320. This budgets a further $1/40$ power failure. The probability of any sufficiently large prefix satisfying the premises but failing either component is at most .05. As with the underlying test, this is a joint-event statement.

Here the independent count rate is exactly 10%, the official uniform quotas are 10% in each registered stratum, the actual missing share is at most 0.2%, and at most 0.5% of invitations are refused. Require the original slack $G$ per eligible case in all groups. The targets below are separate design choices made before seeing data. A looser target makes the count test easier and the loss test harder.

| Count | Target missing share | $x,y$ | Sufficient for count | Sufficient for loss | Joint sufficient registered |
| --- | ---: | --- | ---: | ---: | ---: |
| Total | 0.50% | 1/512, 1/512 | 30,036,178 | 28,170,242 | 30,036,178 |
| Outside | 0.25% | 1/8, 1/8 | 2,373,468 | 2,583,484 | 2,583,484 |

Round up to a feasible batch endpoint. The table compares conservative sufficient sizes, not optimal sample complexities. With the **same** 0.5% target, the outside count alone needs only 99,723 by the same calculation at $x=1/2,y=1$, but the loss bound then dominates. The smaller target uses some of that spare precision.

## Replay

Run `python -I -B coverage.py` for the comparisons. The calculator chooses $x,y$ from the powers $2^{-j}$ for $j=0,\ldots,17$ using design parameters only. Log upper and lower bounds are rounded in the conservative direction. For a live prefix replay choose **one** of `python -I -B coverage.py total counts.jsonl` and `python -I -B coverage.py outside counts.jsonl`. Both commands assume the fixed 10% count design above. Each line contains the current batch's hits and the [main monitor's array](monitor.md#implementation-and-input-contract), for example

```json
{"hits":0,"batch":[{"mode":"quota","nominated":false,"n":20,"loss":0,"take":2,"reports":{"0101/1":2}}]}
```

Only the joint `pass` certifies the eligible population. The other fields locate a failed premise. Repeated reruns with different modes or selected targets need a shared error allocation. An empirical or probabilistic guarantee for the source-rate envelope would require a further allocation as well.
