# What if the adviser changes as soon as the audit passes?

[Service and prices](universal.md) · [Calculations](reserve.py) · [Formal scope](reserve-formal.md) · [Faster rule](fast.md)

An adviser can behave well on every historical test and then change. With unrestricted change even the protected fault rate can jump. No amount of past success justifies a fresh standalone guarantee for the lottery in that model. There is still a useful choice if people authorize a **cumulative** promise. Here is a rule that protects all large hidden groups at every finite prefix with probability at least .95. Under the planning bounds, with probability at least .95 it eventually uses the lottery forever and beats an informed fallback cumulatively. It needs no forecast to retain the first guarantee.

This trades across dates. An earlier benefit to one member can pay for a later loss to another. If that trade is unacceptable, stop here. Neither this calculation nor an estimated group benefit can give permission. Repeated influence on the same person's future state needs a [trajectory model](long.md).

## Specify the promise before the first case

Each date announce either protected reflection alone (P) or the [gated lottery](universal.md) (T). Then draw one representative case and, under T, independently draw its private route. Let the conditional population law change arbitrarily with history and the announcement. Condition even on predictive information available to the adviser before the case draw. It cannot anticipate the private route. Keep the same accounting, pre-draw potential responses, trustworthy enforcement and meaningful reference within each date. Assume exclusion at most .10, protected returns at most .04 and no unpriced harms at **each** history. These bounds require external justification throughout. Use exact .10 for the pooled table throughout and for an exact .30 ordinary share under T.

Write $L$ for current expected gain over free handback on a latent case ($P=.03-.25R$ on P dates). Compare also to $C=\max(P,0)$ on that same current law. This benchmark knows the protected outcome and can choose case by case. We do not simulate what history another policy would have induced. All sums below add **conditional expectations along the history actually reached**, before each case and route draw. Past expectations stay fixed even if later evidence changes our estimates. They are neither realized scores nor expectations conditional on a later stopping time.

Choose one of two contracts. Let $h_t$ be current conditional mass of a group G defined before the private draw, possibly by latent potential responses.

* **Stable.** For every group with $h_t\ge1/2$ each date, sum its within-date means. This gives each date equal weight. For constant mass the sign also answers the pooled question.
* **Pooled.** For every group with $\sum h_t\ge t/2$ through the current prefix of length t, sum its joint contributions $\mathbb E_t[1_G L]$. Dividing by total group mass preserves the sign. Membership can concentrate on difficult dates. A promise only for the halves of each date would miss this.

Use a population including the original people. Either contract can lose coverage if those people disappear. The guarantees hold simultaneously even for a family containing every calendar rule on pre-draw types. They give no individual floor. They cannot cover a group selected by actual assignment. For example, among realized cases, whenever at least half did not receive ordinary service there is a half that cannot strictly beat C in realized scores.

**Why change the contract at all?** Keep the past identical and on the first new T make every admitted ordinary execution wrong. A half can lose .26 per member in expectation as shown below. Thus even a random time to launch has no uniform standalone protection on launch. A procedure promising at most .05 probability of any such error against arbitrary changes must then launch with probability at most .05 even on the favorable history law (switch only at launch). If protected faults remain bounded as in the original study, entry can still be safe despite arbitrary ordinary behavior. Superiority can fail by universal ordinary nonexecution.

## The rule

Maintain counts m of P dates and n of T dates. On T count two disjoint bits with whole-date denominators.

* X increments on admitted ordinary assignment without verified execution.
* Ycount increments on protected assignment in the lottery with a fault as defined in the study, including missing favorable evidence. Record zero on exclusions. This counter is distinct from the reference plan Y.

Require complete slot accounting, verifiable routing and fault coverage. In particular we need a potential protected fault under the current T disclosure, observable on that route. Let $b_t$ be the conditional miss probability and $f_t$ the whole-population admitted fault probability. Expected increments are $b_t$ and $2f_t/3$. P-only records need not predict either. This observation interface differs from the one-bit study.

After each prefix set

$$B=15+1.2X,\qquad F_*=1.5(6+2.02\,\mathrm{Ycount}).$$

Use the following constants. Put $a=26/300,\ z=a-.03$.

| Contract | p | d | Lower reading A for all T dates | Lower comparison with C over all dates |
| --- | ---: | ---: | --- | --- |
| Stable | .01 | .26 | $.8an-B/2-F_*$ | $-.0176m+(z-.2a)n-B/2-.94F_*$ |
| Pooled | .005 | $731/3000$ | $.012n-.08B-(133/300)F_*$ | $-(z/2+.0088)m+(z/2-.1a)n-B/4-.47F_*$ |

**Choose T exactly when** $mp+\max(-nd,A)>d$. Otherwise choose P. Start at zero. Report superiority only at a qualifying prefix with positive comparison. Use exact arithmetic. For example run `python -I -B reserve.py pooled 49 0 0 0` to get the next service after 49 P dates, with no T observations. Inputs are m, n, X and Ycount. The output assumes the rule was followed throughout. A new conservative floor can be negative even though the induction proves positivity.

## Why this works

For stable groups P contributes at least p and loses at most .0176 to C by the .04 return cap. On T, even allowing exclusions, admitted ordinary gain is at least −.80. Admitted protected joint gain in the group is at least $.03(h-.1)-.01$. For the crude combined bound use actual admitted group mass u. Total gain is at least $(-.80+.06)u/3-.02/3$, minimized at $u=h$. Divide by h to get at least −.26. For the informative bounds write $N=U(1-E)$ and D for the potential fault. Check case by case that

$$L\ge aU-N/12-D/2,\qquad L-C\ge aU-.03-N/12-.47D.$$

Use $\mathbb E_t N\le3b_t$, charge all faults to the group, divide by h and take the minimum at one half.

For pooled groups use the **same slope across dates**. For score S and slope $v\ge0$, credit the date with

$$\mathbb E_t[1_G(S-v)]+v/2\ \ge\ v/2-\mathbb E_t[(v-S)_+].$$

Summed credit lower bounds joint score at any qualifying prefix, including the first time a group qualifies. For welfare use $v=.03$. P credit is at least .015 minus .01. On T the shortfall is bounded separately by each expression

$$.03(1-U)+(83/300)U+R/6,\qquad
.03(1-U)+(8/300)N+(133/300)D.$$

The first expectation is at most $.003+.9(83/300)+.04/6$ **at exactly .10 exclusion**. With fewer exclusions this crude bound worsens. Accordingly **require exactly .10 exclusion for the displayed pooled d and its sharp frequency**, or use $d=83/300+.04/6-.015$ for variable exclusion up to .10 and recalculate progress. The second gives the informative reading throughout. For comparison use $v=z$. P loses at most .0088 jointly, before the slope adjustment. On T use the second pointwise comparison above, subtract z and charge all exclusions, misses and faults. These calculations bound adjusted credits even on dates with zero group mass.

With the confidence event below, A bounds the sum of T credits from below at every prefix. Each new T can cost at most d in credit. We already have strictly more whenever it is chosen. P adds at least p to the true sum even if a reading worsens. Induction therefore gives strict positivity after every step. This applies to every group on the same event. For stable groups apply the induction only to histories with the required masses through the prefix being claimed.

## Exact worst-case pace

At horizon H the rule always uses T at least $\lceil Hp/(p+d)\rceil-1$ times. Even ignoring the data it must take T whenever $mp-nd>d$. See the [induction and integer bounds](reserve-formal.md). No uniformly valid rule in this P/T menu can demand more on its simultaneous validity event in the worst environment.

* Stable. Fix a half entirely admitted with every ordinary execution wrong and all .04 protected returns inside. Its means are exactly .01 on P and −.26 on T. Hence the T fraction must be strictly below $1/27$.
* Pooled with .10 excluded. Make all admitted ordinary executions wrong, with .04 protected returns among admitted. Keep this law throughout. At T fraction $15/746$, select all T cases, all P returners and enough remaining P cases to fill one half (allow a pre-draw uniform label to split ties). This attains the P floor and the crude T floor together. Joint gain is exactly zero. At higher fractions the bottom half can only worsen. Under a common latent draw the T score is everywhere at most P in this construction. For simultaneous coverage include one fixed calendar subset for each possible finite schedule, with deterministic tie cuts. Along any schedule one of those groups witnesses failure. No group selects on the private route. A smaller specified family may allow faster progress.

The first T forced even with no favorable evidence is on date 28 or 50 respectively. These sharp limits concern protection at all prefixes. They say nothing about the best pace against a benign law.

## Anytime evidence and eventual progress

For a binary increment I of conditional mean $\mu$, each factor below has conditional expectation at most one by $1+x\le e^x$.

$$e^{t\mu}(1-tI)\quad (0<t<1),\qquad
\exp(tI-(e^t-1)\mu)\quad(t>0).$$

Use one on skipped dates. Each product starts at one. Stopping at its first crossing of 80 or a finite horizon keeps expectation at most one by iteration. Taking increasing horizons bounds ever crossing by 1/80. For the first factor take t=.30 on misses and .80 on observed faults. Taking logs gives $\sum b_t\le B$ and $\sum f_t\le F_*$ simultaneously over T dates with failure at most 2/80. This already covers both welfare and oracle claims under arbitrary changes.

For planning only, suppose on each T date $b_t\le.0408$ and $f_t\le.0013$. The second factor with t=.20 and .80 respectively then gives, except with additional probability 2/80,

$$X\le22+1.11(.0408)n,\qquad
\mathrm{Ycount}\le6+1.55(2/3)(.0013)n.$$

Thus with probability at least .95 **jointly**, safety holds forever and the following progress bounds hold. Substitute these affine ceilings. Write the resulting A as $gn-c$ with $g>0$. Just before any P we have $mp\le d+\min(nd,c-gn)\le d+dc/(d+g)$. Hence the total number of P dates is bounded even over infinite time. Substituting that cap in the comparison gives a positive floor from the indicated horizon onward.

| Contract at .10 exclusion | Total P dates at most | Strict cumulative superiority by date and thereafter |
| --- | ---: | ---: |
| Stable | 4,203 | 18,628 |
| Pooled | 3,050 | 35,778 |

These are sufficient horizons. A long pause followed by manipulation remains possible. The rule may resume P if evidence deteriorates. Run `python -I -B reserve.py` for the pointwise checks, adverse boundary, exponential enclosures and exact progress arithmetic. The probability proof and connection to welfare require separate review from the deterministic Lean argument.
