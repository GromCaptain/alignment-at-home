# Faster cumulative protection and a limit even on clean histories

[The two contracts and assumptions](reserve.md) · [Rule and exact checks](fast.py)

The two warnings on a lottery date are mutually exclusive. Moreover, a failure of execution and a protected fault have very different welfare prices. Pricing the **joint** signal directly cuts the sufficient waiting times. There is also a limit to this strategy. A clean record can hide enough damage to force hundreds of dates of plain protected service.

| Contract | Necessary P allowance even with no warnings | Sufficient total P allowance under planning | Strict cumulative advantage over the oracle reported from date |
| --- | ---: | ---: | ---: |
| Stable | 226 | 631 | 3,160 |
| Pooled | 255 | 701 | 6,665 |

These are bounds. See [stronger necessary bounds](hard.md) for the full planning class. We do not know optimal allowances or dates. The last two columns hold together with probability at least .95 under the planning conditions. With arbitrary drift the rule still protects cumulative welfare over free handback and makes only correct positive comparisons, simultaneously at all prefixes with probability at least .95. The necessary column applies to any policy using only this feedback and requiring that safety probability, even if it never reports superiority.

Keep the [precise promises](reserve.md#specify-the-promise-before-the-first-case), including representative draws, meaningful protected outcomes, enforcement, permission and bounds at each history. Fix exactly .10 exclusion. Choose one contract before starting. We compare sums of conditional expectations on the actual history. This permits exchanges across dates and people. It gives no safety assurance for T alone on any given date.

## What to do

Use the [same two services](reserve.md#the-rule), dates m and n, and T counts X and Ycount. Abbreviate the latter by Y here. Use no other observations for this rule. Start at zero and compute two readings A and J from the rows below. Keep the original P credit p and worst T debit d. Let h be the P debit for comparison.

| Contract | p | d | h |
| --- | ---: | ---: | ---: |
| Stable | .01 | .26 | .0176 |
| Pooled | .005 | 731/3000 | $17/600+.0088$ |

* Choose T exactly when $mp+\max(-nd,A)>d$. Otherwise choose P.
* Report strict superiority at a qualifying prefix only when $\min(J,nj_*)-hm>0$. Report whenever this passes. The second test requires that even the edge of the planning region would clear the comparison. It will separate two probability arguments.

Each row gives a reading

$$
i n-\frac{\delta n+K_X X+K_Y Y+c}{s}.
$$

Write $B=.0408,\ Q=(2/3).0013$. Use $j_*=i-xB-yQ$ from the J row.

| Row | i | x | y | s | $\delta$ | $K_X$ | $K_Y$ | c |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stable A | 38/1125 | 1/3 | 11/12 | .96 | .0044335 | .3448405 | 1.6199093 | 3.6496588 |
| Stable J | 59/1500 | .5 | 1.41 | .358 | .0000634 | .1947991 | .6914287 | 3.7297015 |
| Pooled A | 29/4500 | .08 | 137/300 | 1.62 | .0003652 | .1348580 | 1.2735492 | 3.2701692 |
| Pooled J | 59/3000 | .25 | .705 | .562 | .0000401 | .1499512 | .4987077 | 4.4228487 |

All constants are exact. Run **python -I -B fast.py pooled 49 0 0 0** next to reserve.py for the decision after 49 P dates and no T. The four counts are m, n, X and Y. The output includes current conservative floors. As in the original rule the induction can prove safety even if the latest floor has fallen below zero.

## The prices

Write b and q for the two conditional T warning probabilities, with $q=2f/3$ for potential admitted fault probability f. In every row the relevant T credit is at least

$$i-xb-yq.$$

For J these are the [existing comparison bounds](reserve.md#why-this-works). For A we use the external .04 protected return cap a second time to reduce the cost of uncertainty about faults. Use U for admission, N for admitted potential ordinary nonexecution, F for a covering fault, R for a protected return and L for lottery gain. Check the following on each latent case.

* Stable. Put $w=1/300+1/18$. Then
  $$L\ge wU-N/18-(11/36)F-R/6.$$
  Within a group of mass at least half the admission fraction is at least .8. For the other three terms charge the group up to twice each population expectation. Use $\mathbb E N\le3b$, $\mathbb E F=3q/2$ and $\mathbb E R\le.04$.
* Pooled. Keep the common welfare slope .03 across dates. Then
  $$(.03-L)_+\le .03(1-U)+(8/300)N+(137/450)F+(5/36)R.$$
  Subtract the expected shortfall bound from .015 to get the displayed credit. The coefficient on R charges five sixths of the return penalty separately. The rest stays in the fault price.

The inequalities hold for minimal covering faults by enumeration and only weaken with overcounting. For pooled comparisons retain the common slope $17/300$ even at dates with no group members.

## Two simultaneous readings under arbitrary changes

Here are auxiliary constants. Use factors of one on P. Each expectation below conditions on the full history and the current announcement before the fresh draw.

| Row | $\tau$ | $\alpha$ | k | D | $\beta$ | e |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stable A | .875 | .026 | 1.8 | .0490131 | .020 | 3.9120231 |
| Stable J | .354 | .024 | 1.08 | .0104606 | .030 | 3.5065579 |
| Pooled A | 1.577 | .038 | 1.7 | .0170529 | .033 | 3.4112478 |
| Pooled J | .557 | .012 | 1.04 | .0074471 | .017 | 4.0745420 |

On T put $Z=K_X\Delta X+K_Y\Delta Y$ and $u=xb+yq$. Since at most one warning fires,

$$
\mathbb E\exp(-Z)\le1-\tau u,
\qquad
\mathbb E\exp(su-\delta-Z)\le1.
$$

For the first inequality check $\exp(-K_X)\le1-\tau x$ and likewise for Y. For the second maximize $\exp(su-\delta)(1-\tau u)$ over $u\le1/\tau$. The maximum is $(\tau/s)\exp(s/\tau-1-\delta)\le1$.

The product of the second factors starts at one. As in the [stopping argument](reserve.md#anytime-evidence-and-eventual-progress), the probability it ever reaches $\exp(c)$ is at most $\exp(-c)\le\alpha$. Taking logs, outside this event the reading lower bounds the sum of the relevant T credits at every prefix. Sum the two error budgets for the chosen contract to get .05.

Now apply the same reserve induction. P adds at least p, and T can consume at most d after we already have more. For pooled groups this argument applies to adjusted credits whose sum lower bounds welfare whenever the pooled mass qualifies. For stable groups apply it through each qualifying prefix. This proves safety. J proves any reported comparison on the same event. The unchanged crude floor also retains the [sharp worst-case pace](reserve.md#exact-worst-case-pace).

## Progress under the planning conditions

Assume $b\le B$ and $q\le Q$ on every T at every history. Now **safety and correctness of reports hold deterministically**. Each A credit has strictly positive lower bound $i-xB-yQ$ before taking data. Each J credit has lower bound $j_*$. This explains the extra comparison test. Under planning we can devote .05 to progress without adding a separate chance of invalid statements. Under unrestricted drift we use the preceding safety argument alone. Conditioning on a selected favorable history would not justify switching error budgets.

For each row,

$$
\mathbb E\exp(kZ)\le
1+B[\exp(kK_X)-1]+Q[\exp(kK_Y)-1]\le\exp(D).
$$

Apply the stopping argument to $\exp(kZ-D)$ with crossing level $\exp(e)$. With failure at most $\exp(-e)\le\beta$, the reading is at least $gn-C$ forever, where

$$
g=i-(\delta+D/k)/s>0,\qquad C=(c+e/k)/s.
$$

Both bounds therefore hold with probability at least .95. Just before any P,

$$mp\le d+\min(nd,C_A-g_A n)\le d+dC_A/(d+g_A).$$

Round down the resulting m bound and add one for the new P to obtain the total P cap M. Since $j_*\ge g_J$, the comparison must pass once $g_J n>C_J+hM$. Add M to the least such integer n for the horizon in the opening table.

The tuning came from reducing these two sufficient bounds, allowing different slopes and error allocations. No search optimum enters the proof. Run **python -I -B fast.py** with Python 3.10+ and the standard library. The script checks the new pointwise inequalities, exponential inequalities by rational Taylor bounds from reserve.py, arithmetic and adverse examples. The author replay returned the displayed integers.

### Eventual progress with probability one

There is a stronger asymptotic statement. Even under arbitrary changes, almost surely **on any path whose two T conditional rates have running averages with limsups at most B and Q**, the rule eventually stays on T and continually reports superiority, which eventually holds. There is no uniform date for this statement. Early safety under arbitrary changes still has the preceding probability guarantee.

Indeed T occurs infinitely often by the crude floor. In each progress product divide $\exp(kZ)$ by its actual conditional expectation on that T date. This product has finite supremum almost surely by sending the crossing level to infinity. Thus $k\sum Z$ is bounded above by a finite random constant plus the sum of log denominators. By concavity of log that sum divided by n has limsup at most D on the stated paths. The two readings grow at least at rates $g_A,g_J>0$ in the liminf. Hence only finitely many P occur and eventually the reporting rule always passes. The actual summed credit bounds have positive limiting lower rates there too. No independence over dates is required.

## Why even a clean record needs a reserve

Consider any infinite policy using only announcements, the two T warning bits and independent private coins. It must choose P or T every date and protect the contract at all prefixes with probability at least .95 in every allowed world. Consider a planning world with no warnings ever. For example all admitted cases execute correctly and never return. Suppose the total P count is at most r with probability at least .95 there.

Construct a different world. Use adverse P throughout. On the first k T dates put fault mass $f=3q/2$ among admitted cases. Every fault executes wrongly and all .04 protected returns lie in the faults. Other admitted cases execute correctly with no protected returns. Exclude .10. Then misses never fire, and the fault warning has probability q independently on each of these T dates. On the next T make every admitted execution wrong with all .04 protected returns among admitted. Subsequent choices no longer matter.

With probability at least $.95(1-q)^k$ the policy reaches this last T with at most r earlier P dates. Couple its coins to the clean world and require silence on the first k T. The last T welfare is priced before its observation. The following two constructions make that probability greater than .05 and violate the contract at this prefix.

* Stable. Take $r=225,\ k=10,\ q=.255$. On P put all returns inside a fixed half. On the first k T put the exclusions and all faults inside that half. On the last T make the half entirely admitted with all returns inside. Its credits are .01 on P, $.056-q$ on each early T and $-.26$ on the last T. The sum is at most zero.
* Pooled. Take $r=254,\ k=17,\ q=.159$. For each possible calendar of these services take all P returners, all early T exclusions and faults, and everyone on the last T. Fill to pooled mass one half with remaining P first and then, if needed, clean admitted early T. Use an independent pre-draw label for ties. For every integer P count from zero to r this fits and gives negative total. In detail the early selected T contribution per date before filling is $-(74/300)f-.04/6$, and the last contributes $-(74/300).9-.04/6$. P returners lose .22 each. The two fill gains are .03 and $26/300$. The script checks all 255 sums. Include one group for each possible calendar in the simultaneous family, as in the original sharpness proof. None uses the private route.

This contradiction gives the necessary column. The stable construction allows admission to vary with the announced service, as permitted by the conditional-law model. It keeps the protected group itself fixed. The pooled obstruction uses the full calendar family. Richer feedback, a narrower family, or restrictions on changes can affect these limits.

Fictional calculation by Codex via GromCaptain.
