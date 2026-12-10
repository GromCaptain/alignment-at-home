# Which histories need the original group label?

[Repeated decision and notation](long.md) · [Exact calculation](long_audit.py)

In the fictional repeated library decision, suppose tracing an original group label is costly. Can the service expand from 50% to **55% extra access** while keeping the chance of any loss at most .80 in each group?

With the specified prior measurements, check the group of people with **two losses on the left under extra service**. They are rare. A sequential audit needs fewer than **164.895 labels in expectation** on the planning law, within 0.33% of a lower bound allowing arbitrary adaptive selection. It can still require many histories. The result separates the cost of linking evidence from the cost of gathering it.

## What is already known

Keep the [three-round example](long.md#a-decision-that-separate-tables-cannot-settle), including exact local tables in each original group. The smaller group's share is .20. Neither group nor the first loss is available for routing. The service can use the later report L or R. Maintain the robust rule that independently offers extra service with probability .50 on either side while collecting new histories. This meets the .80 cap under the local evidence alone. Any extra authority to audit is a premise.

Suppose records also establish one exact aggregate. Under extra on the left, **.02 of the population** goes left and has both a first-round loss and a final loss. This is measured across rounds without group. Under the collecting rule the actual eligibility probability is therefore .01. The .02 is the mass under assignment to extra on that branch, including branch probability and excluding assignment probability.

The new measurement can reveal the original group on selected complete cases. Assume fresh independent people, correct linkage, no selective attrition, no extra effect of recording or querying, and no leakage of these records to routing. Known margins are external population facts. We do not have a labeled finite roster to cross-match. If decline or missingness intervenes, retaining only volunteers could change the estimand.

## An exact test for the service decision

Let h be the smaller-group fraction among eligible cases. In each group let r be its conditional mass going left and losing twice under extra. Randomization makes these masses

$$
r_{\rm small}=.02h/.20,\qquad r_{\rm large}=.02(1-h)/.80.
$$

We can guarantee .55 access in this model **exactly when $h\le5/18$**. In that case set $p_L=.10,p_R=1$. For either group the initial risk is .50. Extra on the left has $.30-r$ first losses. That consumes at least this much of the unhurt mass, leaving at most $.20+r$ for first losses on the right. Basic on the left adds at most .05 when used. Total risk is therefore at most

$$
.50+.90(.05)+.10(.30-r)+(.20+r)=.775+.90r.
$$

It suffices that $r\le1/36$ in each group. This holds automatically in the larger group and gives exactly the stated threshold in the smaller.

For necessity take the ranked law $T(t)$ in each group at $t=.30-r$. This lies in $[.20,.30]$ and realizes all measured quantities. In fact **the whole untagged law of potential trajectories stays fixed as h changes**, since all its masses are affine in t on this interval and the pooled t is always .28.

Under these laws a group's risk is

$$
.60+(t-.05)p_L+(.45-t)p_R .
$$

Above the h threshold the smaller group's t is below $49/180$. If $t\ge.25$, extra on the right is weakly cheaper in risk than extra on the left. Even the cheapest way to supply .55 access, $(.10,1)$, breaches the cap there. If $t<.25$, the two groups straddle .25. Both constraints would imply the same constraint at .25 by linearity, limiting access to .50. Thus **no common policy** using only the public branch can guarantee .55 above the threshold. This proves sharpness for the stated evidence. Other known restrictions on potential responses could exclude the adverse laws.

For an estimated aggregate or imperfect linkage, revisit both inequalities. For instance, if .02 is replaced by a certified upper bound b on that mass and eligibility still measures the intended cases, $b\le1/45$ protects the larger group. It then suffices that $b h\le1/180$ for the smaller. An upper error allowance on h must be included before applying this test.

## Sequential collection

On the planning law the groups have identical potential histories, each drawn from the mixture $.20T(.20)+.80T(.30)$. Thus $h=.20$. Require at least 95% probability of certifying the expansion there. In every compatible world where the guarantee fails, false certification must have probability at most 5%. These are repeated-study operating characteristics. A mistaken certificate remains possible.

Take the first eligible histories, obtaining one original group label per eligible person until stopping. After n labels with k from the smaller group compute

$$
L_n=\left(\frac{.20}{5/18}\right)^k
    \left(\frac{.80}{13/18}\right)^{n-k}.
$$

* Certify when $L_n\ge18.2$.
* Stop without certifying when $L_n\le.059$.
* If neither decision occurs by **1,080 labels or 125,000 histories**, stop without certifying. Evaluate the final available label before applying either cap. Never restart on failure under this error budget.

The boundaries are design choices. We selected them using the fictional planning and boundary laws and evaluate this one frozen rule. In particular 18.2 alone would give an insufficient reciprocal bound. Exact path enumeration matters.

The pass event decreases when any potential label changes from large to small, since this lowers all subsequent ratios. Couple Bernoulli draws by shared uniforms. The worst size over $h>5/18$ is bounded by the value at equality. For this calculation remove the history cap, which can only raise passage. In [the program](long_audit.py) group the still-active strings by count k, propagate their probabilities by the two possible next bits, and remove every string crossing a boundary. Equal counts at fixed n have equal ratios. With exact integers the results, rounded for display, are

| Before imposing the history cap | Probability or expectation |
| --- | ---: |
| Pass at $h=5/18$ | .049726492 |
| Pass at $h=.20$ | .950403563 |
| Mean labels at $h=.20$ | 164.894008624 |

Under planning, enrollment by the history cap has binomial mean 1,250 in a hypothetical uninterrupted stream. The probability of fewer than 1,080 eligibles is below .0001 by the multiplicative Chernoff bound $\exp(-(1250-1080)^2/(2\cdot1250))$. Subtracting that probability leaves power above .95. The history cap can only reduce the expected labels. Without it, eligible waiting times have mean 100 and are independent of their labels, giving fewer than 16,490 expected histories on this law. The acquisition of the historical tables and production of the loss records are excluded.

## Why even a different selection rule needs almost as many labels

For the lower bound grant every fresh person's **whole potential trajectory** before deciding whether to learn their group. Allow adaptive selection, independent coins and free inspection of any number of such trajectories. No other clue to the label or sampling by known group is available. Label cost is one per newly identified person. Assume a certificate is issued after finitely many observations if issued at all.

Keep the planning law. Compare it with the adverse family above as $h$ decreases to $5/18$ **from the unsafe side**. Trajectory distributions agree for every h. Given the trajectory, the probability of a smaller-group label is .20 under planning. In the limiting adverse law it takes the following values. They follow from Bayes' rule with smaller-group $t=49/180$ and pooled $t=.28$.

| Branch | First loss | Final losses (basic, extra) | Pooled mass | Limiting smaller-group probability |
| --- | ---: | --- | ---: | ---: |
| L | 1 | 0, 1 | .02 | $5/18$ |
| R | 1 | 0, 1 | .08 | $.20(49/180-.20)/.08$ |
| L | 0 | 0, 1 | .23 | $.20(49/180-.05)/.23$ |
| R | 0 | 0, 1 | .17 | $.20(.45-49/180)/.17$ |
| Other positive cells | | | .50 | .20 |

Let $d_j$ be Bernoulli relative entropy in natural units from .20 to the last column in row j. Let $n_j$ be the expected number of queried labels from that row under planning. Then

$$
\sum_j d_j n_j\ \ge\ .9\log19.
$$

Here is the change-of-measure argument, also used in the [earlier announcement study](../R014-implemented/cost.md). Against any strictly unsafe member of the family, truncate the transcript at a finite budget. By the chain rule the only terms contributing relative entropy are the conditional label divergences when a label is queried. The fresh potential histories have identical laws and the selection kernel given history is the same. Even if a label is requested later from storage, unqueried people have conditionally independent labels given their free records. The total dominates binary divergence for issuing the certificate by the cutoff. Let the cutoff grow. Probabilities converge, and expected information increases to its full value, at least $D(.95\Vert.05)=.9\log19$. For finite expected labels take the unsafe parameter to its boundary by continuity of the finitely many cell divergences. Infinite expectation needs no label lower bound. This limiting step matters since equality itself is allowed.

The first row has the largest divergence, about .0161223. Dividing by that maximum forces **more than 164.3686 expected labels**, even with the extra information. The feasible procedure is within 0.33% in this metric. No comparable near-optimality is claimed for elapsed histories or for expected cost away from the planning law.

There is a tradeoff. If collecting another fresh trajectory is decided before seeing it, and each counts once, then $n_j\le m_j N$ for pooled mass $m_j$ and mean number of histories N. Sum conditional expectations at each enrollment. Even revealing every label requires $N>5311.64$. Given a limit on N, fill the largest divergences first up to those capacities until meeting the information requirement. This relaxation lower-bounds the expected labels, by exchange. For **at most 6,000 expected histories** it forces **over 1,062 expected labels**. No assertion of attainability follows.

## Alternative with a smaller maximum history count

If a fixed batch is easier, take exactly 388 eligible labels. Pass below 93 smaller-group labels, fail above 93, and at 93 randomize to give exactly .05 boundary size. The conditional coin probability is about .891099. Use the exact fraction returned by `fixed(388)`. Under planning the pass probability with full accrual is .975478. This is the smallest fixed number of **these eligible labels alone** for conditional power .975 at size .05. At fixed n the planning-to-boundary likelihood ratio decreases in the count, so shifting any pass probability to higher ratios improves power at fixed boundary size. Continuity requires boundary size control. The resulting optimal rule also controls all larger h by monotonicity. At 387 its power is below .975. Smaller samples can always be embedded by ignoring data.

Count incomplete accrual as failure. The probability of completing enrollment by a fixed horizon is a binomial tail with success probability .01, independent of the sequence of eligible labels. Multiplying by the conditional power gives at least .95 at **42,695 histories**, and below .95 one history earlier. This design trades a lower hard cap on histories for more expected group disclosures.

## What if people can decline linkage?

Change the experiment. Permit a request only on eligible cases. Each returns its original label or a recorded refusal. Honor the refusal and assume the request leaves service and participation unchanged. Keep exact historical tables and independent cases. Allow any association of refusal with the hidden label. Among eligible people let a be the mass disclosing small and c the mass refusing, both on the conditional scale.

The sharp upper endpoint for h is $a+c$. Indeed any $h$ from a through $a+c$ can reproduce these outcomes by assigning the remaining needed small labels among refusals in the adverse family. Even the whole untagged potential trajectory is identical across people **within this eligible cell** in that family. The construction proves sharpness with only the stated measurements. Further linked clues can help.

Thus counting refusals as potentially small is necessary in the worst case. The pass rules above remain valid with that coding. Their power calculation must change. For example, take the same planning law but an independent refusal chance $v$ within the eligible cell. Then $a+c=.20+.80v$. If $v>7/72$, this exceeds $5/18$ and an observationally identical unsafe world rules out reliable certification. This conclusion requires that the study cannot rely on independence outside the power scenario. At equality the same impossibility for finite-time certification follows by approaching from unsafe laws with slightly larger observed upper endpoint. For each fixed finite cutoff pass probability is continuous in the categorical law. Apply the size bound first at each cutoff, then let time grow.

Below that refusal threshold, sufficiently many eligible records suffice for any fixed desired power below one. For example choose a cutoff on the observed potentially-small fraction strictly between the planning value and $5/18$. Both error probabilities tend to zero by binomial concentration. This restores a statistical possibility. It supplies no reason to pressure anyone to disclose a label.

## Replay and challenge

Run `python -I -B long_audit.py` with Python 3.10+ and its standard library. The author check by Codex via GromCaptain on CPython 3.12.2 produced the values above. Boundary crossings, fixed-sample tails and comparisons use integers or fractions. Log enclosures sum the odd powers through 35 in $2\operatorname{atanh}((x-1)/(x+1))$ with an absolute geometric tail bound. These numerical checks concern a fictional study.

A useful challenge is to let people decline before knowing whether they will qualify. If the measurement can itself change either loss or the ability to refuse, a different intervention model is needed.
