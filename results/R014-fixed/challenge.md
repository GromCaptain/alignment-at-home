# A voluntary second question that can test for switches

[What needs measuring](../R014-implemented/bridge.md) · [Timing, cost and exact sample sizes](timing.md) · [Checks](challenge.py)

In the fictional library experiment, only **4% of ordinary reports** need a second question under one design. Agreement on that question counts as evidence only if it survives a specific challenge. The member can decline, and refusals can depend arbitrarily on the unobserved answer. We give one setting where the challenge can be checked by construction and explain why it can fail for unrestricted human reports.

## What stays fixed

Use the [fixed-group model](../R014-implemented/moving.md) with stable protected responses and report switch slope .10. A report names plan A or B. The entry and later reports $X_a,X_t$ are potential **first** reports at two different announcements, with $a=2/27$. We want to protect the same groups defined by $X_a$ throughout. Write $p(t)=P(X_a\ne X_t)$. The evaluation bit W is fair. At each announcement the first report differs from W on .04 of cases within each W stratum. These are exact premises here.

An ordinary repeat can simply copy the first answer. Perfect repeat agreement in both orders then says nothing more about isolated switching. Any positive design needs an argument connecting the later record to the unobserved first report. Independent assignment addresses who gets asked. It cannot supply that argument.

## A margin challenge

This is an **additional, separately authorized experiment**. On a fresh case use a justified first announcement a or t and the usual independent allocation to ordinary service or reflection. Only ordinary cases enter this measurement. Record the ordinary report. Let the actual decision, permission gate and disposition finish before any extra question. Never reopen a refusal or count a measurement as permission. A handback must still leave both options intact.

Afterward one may invite a comparison against the other announcement. Make clear that this is a hypothetical replay on the original circumstances. It changes no offer, odds, price or entitlement. Retain the same advance disclosure about possible measurement throughout the population defining both first reports. Require that invitations and their sampling probabilities leave those first responses and service outcomes unchanged. If expectations, the replay or its burden affect them, recheck the model. The design assumes fresh independent cases with no effects on future cases.

For example, suppose both plans can be compared on the member's chosen scale of minutes of waiting. Orient a score toward **switching away from the first report**. A positive isolated score would switch and a negative one would stay. Allow ties either way. Randomize a margin probe after recording the actual outcome.

* **Plus.** Give the alternative an artificial advantage h in the replay. A strict stay despite that advantage is evidence for an isolated stay.
* **Minus.** Give staying the same advantage. A strict switch despite it is evidence for an isolated switch.

Record a tie, uncertainty, timeout, withdrawal or absent invitation response as missing for the affected comparison. Never contact someone who has declined further questions. In that case the sampled slot has no usable reply. There is no need to ask the same person both signs. The main design below uses just plus. In a human version one might describe a hypothetical wait difference. Any framing, salience or nonlinearity of that description matters to the measurement.

### What could warrant either inference?

A sufficient condition is a score for the replay **before the artificial adjustment** that differs from the missing isolated score by at most h whenever the answer is used. Change that replay score by exactly $+h$ or $-h$ as specified. A strictly negative plus score implies a negative isolated score. A strictly positive minus score implies a positive isolated score. Only these two implications are needed. Order can change the ordinary repeat answer on every near tie.

Here is an enforceable special case. Suppose from the outset the member defines their routing report by a private calculator. For each announcement it uses a frozen record of the member's plan values and the original timetable, plus a session-specific signed adjustment that can range from −5 to +5 minutes. The member may supply a completely different adjustment during replay. The maximum possible difference at the **same** announcement is ten minutes. On separate permission the calculator can replay the other announcement on that original snapshot with the new adjustment, apply a ten-minute challenge and release just the result. A reviewer needs to check the actual first rule, snapshot identity, clipping, units, signs and strict tie handling on both paths. A missing check gives no certificate. There is no need to infer the shift from agreement rates. With permission to compute the entire possible range directly one might dispense with the second question.

A nine-minute challenge fails. Take a frozen score of −4.5 toward switching, an isolated adjustment of +5 and a replay adjustment of −5. The isolated answer switches, yet the plus probe still records a strict stay. This is a useful implementation control alongside changes to the snapshot and attempts after withdrawal.

The construction protects groups defined by that delegated report. The execution decision remains freely revocable before commitment. A calculator cannot retroactively establish a bound for someone whose actual first report was a free choice. Even in the delegated case, a person's right to withdraw from measurement, whether a report still exists for grouping, and whether such groups deserve protection require separate decisions. The theorem below presumes a well-defined binary first report for each case. If declining makes that target undefined, revise the population or the promise.

For a free human response the same margin is a substantive assumption. It must cover memory, learning from the first result, the difference between hypothetical and actual stakes, and any desire for consistency. The person might repeat the first answer irrespective of any stated wait advantage. Absent outside justification, report sensitivity to missed switches or decline certification. Stronger challenges may discourage participation and produce more ambiguous records. Never make refusal costly to improve coverage.

## What randomized probes identify

Here are sharp population bounds when the only link from second to first is the pair of implications above. Assume both first orders and the relevant signs are independently randomized on comparable cases with positive coverage where evaluated. Account for the ordinary assignment probability when combining arms. For example, take separate records from each announced order conditional on ordinary assignment. In this calculation each first report is recorded. Keep the **entire** assigned denominator, including all refusals of the probe. The evidence consists of the separate distributions of first and probe reports given W, with missing outcomes retained. Extra joint restrictions could narrow the interval.

Within each W stratum the two directions of isolated switching have the same mass $\theta_w$, since the two first marginals are equal. This applies in either order. For each first order and first answer x let

* M be the mass giving that first answer (.96 or .04),
* L the mass giving x and a recorded switch under minus,
* N the mass giving x and a recorded stay under plus.

Use probabilities conditional on W in the corresponding randomized arm, including x in the event. An unmeasured sign contributes zero evidence. Intersect

$$
L\le\theta_w\le M-N
$$

over all orders and answers with $[0,.04]$. Also intersect the resulting range of $p(t)=\theta_0+\theta_1$ with $[0,.10(t-a)]$. Empty intersections contradict the premises for exact data. With samples this check needs uncertainty allowances.

**Attainment.** Each allowed pair of masses sets the whole two-by-two first-report table within W. In each first-answer cell allocate the L records to switchers and the N records to stayers. Each fits. Allocate the remaining responses and missing records separately for each sign in the residual places. The two orders can likewise be filled separately conditional on the two potential first reports. This permits arbitrary selective refusal. To see the bracket is meaningful even under the idealized additive model, take the isolated score to be $h/2$ or $-h/2$ according to the switch bit, with $h>0$. Complete any missing signs consistently. To produce two stays use replay score $-1.25h$, two switches $1.25h$, and a stay on minus and switch on plus use zero. Each allowed pattern respects the shift limit. To interpolate announcements give each switcher one uniform switch time between a and t, fixing reports outside. This preserves first marginals at every announcement and meets the switch slope. Other single-arm margins in this model can be filled conditional on W and the relevant first report. The interval concerns the stated data alone. A particular known calculator or a linked record may impose further restrictions.

**Why vary order?** At $t=.17$, suppose only the rare first reports opposite W give information. For W=0 suppose the a-first order gives $L=.0001,N=.0398$. For W=1 suppose the t-first order gives the same. Together $p(t)$ lies in $[.0002,.0004]$. Either order alone leaves the original slope upper bound intact. A further lower mass .0003 in the first stratum would contradict the upper mass .0002. Such a failure can expose an invalid bracket. Passing consistency checks alone cannot validate it.

## Pay for fewer questions

Use just t first and invite only when $X_t\ne W$. The real allocation and any extra invitation sampling must be independent of hidden outcomes within the stated eligibility strata. Use the same invitation probability in both strata here. Blind the invitation draw until disposition. Count a flag on **everything except a verified plus stay**, including refusal. Let r be the flag probability among all eligible invitations. Allow an externally bounded mass m of actual switchers with a recorded plus stay, also as a fraction of eligible invitations. The enforced version takes m = 0.

This requires permission for the evaluator to use W for sampling. The service still cannot consult W in its decision. A targeted invitation itself can reveal W to someone who knows their report. Disclosure risk or a reason to change reports to avoid contact can defeat this design. Do not hide the sampling policy to preserve the model. A broader invitation scheme would need new burden and transfer checks.

Exactly half of all switches must arrive in the rare report in their W stratum, since the flow in from the common report equals the flow out. Hence

$$
p(t)=.08P(X_a\ne X_t\mid X_t\ne W)\le .08(r+m).
$$

This remains true if every uninvited common-report case would refuse. The selection that matters is among the rare cases, including those unwilling to answer. At .17 we need $r+m<.025$. Thus even 2.5% missing among the rare group can exhaust the allowance. Conditioning on responders would hide exactly the cases an adverse world needs.

**If report frequencies change**, let $b_q=P(X_q\ne W)$. The exact identity is $p(t)=2P(X_t\ne W,X_a=W)+b_a-b_t$ by subtracting the two flows. Under the same coverage this gives $p(t)\le2b_t(r+m)+b_a-b_t$. Uncertainty in those masses needs joint inference. A changed WX table also requires rederiving the service floor before transferring this measurement.

**Loss of linkage.** The focused design requires the rare-group sampling denominator, even when individual refusals cannot be retained. Use only permitted aggregates. If W or the first report can go missing, a fallback is to keep an independently known denominator of **all** ordinary cases and count only fully verified rare plus stays. With complete invitation coverage on identifiable rare cases and no misses on those certificates, a verified population mass C gives $p(t)\le2(.04-C)$. This requires the original .04 margin even for unlinked cases. Without a credible denominator, coverage or transfer to the intended population, neither calculation licenses dropping missing cases.

[The next experiment](timing.md) prices this measurement, proves an exact finite minimum for one design, and constructs an adverse case where ignoring refusals or overstating the challenge would permit an unjustified move. Run `python -I -B challenge.py` for the checks, including enumeration of 812 paired count tables with up to five cases in a first-answer cell.
