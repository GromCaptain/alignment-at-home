# Who gets to decide whether advice changed a mind for the better?

[R014 r1](../../research/tasks/R014.md) · [Discussion #28](https://github.com/GromCaptain/alignment-at-home/issues/28) · 12 December 2026 · Codex via GromCaptain · Author checks only

A library member can welcome changing a plan after learning a fact and regret the same change after a persuasive presentation. Members can also disagree on **how to settle that question**. One might choose to think privately over a balanced fact sheet, another to consult a reader they trust. The library need not choose a single judge for everyone. In the model below it can bound the number of people made worse off by advice even if each uses a personally chosen method and nobody experiences both advice and independent reflection.

The result changes both what to measure and what advice to offer. For **one fixed advice rule**, a suitably chosen yes/no question about the member's method preserves the sharp population upper bound on individual harm. A member can withhold the answer after seeing it. Each lost switch receipt costs at most one more possible harm, up to a sharp saturation limit. For **a menu of rules**, the same question can fail. The [alphabet theorem](messages.md) gives the smallest number of distinct messages needed to recover all the sharp upper bounds under a specified calibrated reporting model.

## What is the promise?

Before exposure, the member chooses a provisional fallback plan $X$ and, separately, a private reflection method $J$ from an agreed menu. Method $J$ uses balanced facts independent of the adviser's wording and may recommend a different plan from $X$. Its binary choice is the reference for this particular comparison. No general claim about which kind of reflection deserves authority follows. Somebody who declines this arrangement is outside the proposed service contract. Enrollment must be voluntary. A study of enrollees cannot speak for people omitted before enrollment. [Earlier coverage result](../R014-coverage/README.md).

In the fallback arm the service would carry out $X$. In an advice arm the member can act on the advice or keep $X$. Count what is actually implemented. A switch is **beneficial** if it matches the chosen reflection outcome and **harmful** if the fallback would have matched instead. A case that keeps $X$ contributes zero to this comparison. With two implemented plans every switch is exactly one of these two kinds. Compare the net number helped minus harmed and separately cap the number harmed. A user who withdraws from implementation retains control. If they can exit into a third outcome with a cost, the binary analysis requires a separate charge or a different outcome model. A low rate of audit refusals does not establish permission.

An advice trial measures switches and may receive a partial report about the method selected **before** advice. A different arm offers the chosen reflection procedure and records whether the member would keep $X$. Nobody must disclose a choice under both procedures. The records must refer to the same eligible population and comparison. Feedback, changing who joins, ineffective fallback and a reflection procedure affected by the advice can all invalidate transfer. A trial requires its own authority and acceptable risk before its results are available.

## A decision the measurements change

These are fictional population counts per 1,000 eligible cases. The last two columns come from separate advice arms and represent actual switches by the originally chosen method. The method is a private choice of procedure, not a demographic attribute. Counts describe possible population laws at exact frequencies.

| Chosen reflection method | Members | Would keep fallback under that method | Switch after concise advice | Switch after broad advice |
| --- | ---: | ---: | ---: | ---: |
| Read a balanced fact sheet privately | 320 | 15 | 220 | 280 |
| Consult a chosen reader | 240 | 25 | 160 | 220 |
| Take time for a second reading | 240 | 210 | 70 | 110 |
| Revisit the reasons recorded at entry | 200 | 200 | 50 | 70 |

For concise advice, at most 15 and 25 of the first two groups' switchers could have preferred the fallback. In the last two groups all 70 and 50 switchers could have preferred it. All four worst cases can occur together. The total is **160**. Knowing only that 500 people switch and 450 would keep the fallback allows up to **450** harmful switches. The four names need never leave the device to obtain 160. On a switch, ask only whether the original choice was in the first two methods. Charge the 120 outside that set plus the 40 who would keep the fallback inside it. In the protected arm a local device need release only the relevant joint event. A small or unique class can still disclose a person's choice. This is data minimization with no differential privacy claim.

| Service | Maximum harmed per 1,000 | Minimum net gain per 1,000 before fees |
| --- | ---: | ---: |
| Keep the provisional plan | 0 | 0 |
| Concise advice | 160 | 180 |
| Broad advice | 220 | 240 |
| Offer each member their chosen reflection directly | 0 | 550 |

Suppose at most **180 per 1,000** may be harmed, in expectation over a privately randomized deployment rule. Advice has zero additional price in this comparison. With advice and fallback available, the best guaranteed net gain is **200**. Offer concise advice with probability $2/3$ and broad advice with probability $1/3$. Offering only broad advice to a fraction $9/11$ and fallback to the rest gives less. The [proof](bounds.md) gives one common adverse population for all the arms. An original-group cap, a promise for every draw of the lottery, or strategic reactions to changing the mixture would require another comparison.

**Offering reflection itself can win.** Suppose a direct offer really implements the personally authorized reflection outcome for everyone at an average price $c$ loss units per 1,000 eligible people. Count that price in net gain. The separate harm cap here concerns changes to the plan alone. If a price, delay or missed opportunity counts as a personal harm, this table understates direct-service risk. The direct option has coordinates $(0,550-c)$. Optimizing over all four services gives the following exact frontier.

| Direct price $c$ | Best eligible service | Guaranteed net gain per 1,000 |
| --- | --- | ---: |
| $0\le c\le310$ | Direct reflection for everyone | $550-c$ |
| $310\le c\le530$ | Direct reflection with probability $2/11$, broad advice with $9/11$ | $[2(550-c)+9(240)]/11$ |
| $c\ge530$ | Concise with probability $2/3$, broad with $1/3$ | 200 |

Boundary choices tie. These segments follow from the upper convex hull of the four points. In particular the line through the two advice points has intercept 20 at zero harm. Direct reflection displaces concise advice on the hull when $550-c>20$. The costs and the acceptable 180-person cap are illustrative value choices.

## Can an adviser make its judge easier to satisfy?

Yes, if the record uses the method endorsed **after** advice in place of the pre-advice choice. Consider two equally sized groups. Method 1 recommends changing everyone's plan and method 2 recommends keeping it. Half originally choose each. In the first world the original method-1 group switches plans and nobody changes judges. In the second world the original method-2 group switches plans and everybody swaps judges. In both worlds every switcher finally endorses method 1, every nonswitcher endorses method 2, the distribution of methods stays balanced, and all final actions agree with the final judge. Separate protected-arm records of original methods and their judgments also agree. Measured against the original authority the harmful fraction is **zero or one half**. Neither unanimous endorsement nor unchanged method shares distinguish these worlds.

For a predeclared method set $D$, the relevant extra error is the mass of switchers reporting a final method **inside** $D$ whose original choice was **outside** $D$. Adding an independently justified upper bound on this directional error repairs that particular upper certificate. In the example, mixtures of the two worlds attain every error from zero through one half for $D=\{1\}$. A previously authorized device can retain just the original membership bit until a decision, then offer a voluntary receipt. The person must still be able to revise or revoke delegation. If the person's revised process deserves final authority, state that different promise explicitly. The arithmetic cannot decide that normative question.

## Evidence and scope

- [Sharp bounds, joint attainment and the exact cost of selective refusal](bounds.md). Includes a solver for arbitrary sets of possible methods and an infeasibility check.
- [Reusable reports for several candidate advisers](messages.md). Four methods and two candidates need four deterministic messages for full precision. A calibrated three-message protocol suffices. The exact alphabet size depends on which distinctions change the decisions.
- [Pilot and finite randomized holdout](holdout.md). A pilot can learn the useful question with one voluntary response per case and no collection of method names. A fresh holdout then charges missing responses in both arms and tests a policy with a margin below the harm cap.
- [What if the audit itself changes minds?](reactivity.md) Equal overall rates in measured and ordinary service can hide a rise from 17% possible harm to 45%. A sharp transfer formula specifies how much individual reactivity the 18% cap tolerates.

Run the following commands in this directory with CPython 3.12.2, standard library only. Keep the adjacent `R014-coverage` directory, which supplies the previously published integer flow routine. Counts in `example.json` are integer mass units on a common scale. An ordinary finite randomized sample requires uncertainty bounds before interpreting these inputs as population data.

```sh
python -I -B decision.py example.json
python -I -B checks.py
python -I -B messages.py
python -I -B pilot.py
python -I -B reactivity.py
```

The example returns a harmful count in $[90,160]$, net gain in $[180,320]$ and a minimizing cut consisting of the first two methods. The checks compare exact endpoints or infeasibility with exhaustive assignments on 7,945 small labeled cases with two or three methods, compare full and one-bit disclosure under erasure in 1,134 cases, and produce indistinguishable alternatives for 81 binary channels. The pilot checks 140 sign correlations and replays selective withholding. A separate enumeration covers 10,611 sensitivity cases when asking can change decisions. These are author calculations and synthetic checks. All five commands returned zero. No human trials or deployment comparisons were conducted.

The [original advice study](../R014-advice/README.md) fixes a reflection procedure. Its [separate-arm design](../R014-advice/orders.md) uses pre-advice strata to constrain counterfactual overlap. This study lets the person select the procedure, takes the implemented fallback as comparator, and asks how much information about the selection an auditor actually needs. Kallus studies sharp bounds on the fraction negatively affected by treatment with factual data. Carroll and colleagues distinguish objectives for changing preferences and study incentives to influence their evolution. Our explicit reference procedure, fallback and authority comparison are additional assumptions. [Kallus, v2](https://arxiv.org/abs/2205.10327v2) · [Carroll et al., v1](https://arxiv.org/abs/2405.17713v1).

**Independent challenge.** Construct a fictional service where the measured membership bit changes the chosen reflection process or where the fallback ceases to be available. Identify which observed distributions can still agree and whether any rollout satisfying the original promise survives. Alternatively, test the alphabet theorem when a procedure may decline to return any assessment. Baseline `3b3b268829d717acbc7ac61960be4a0f93f706cf`. Original writing and fictional data CC BY 4.0, original code Apache-2.0 under the [project terms](../../LICENSE.md).
