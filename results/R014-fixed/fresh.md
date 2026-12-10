# Starting without population tables

[Repeated decision](long.md) · [Earlier audit with exact tables](long-audit.md) · [Private messages](private.md) · [Checks and replay](fresh.py) · [Better use of private replies](paired.md) · [Proxy errors](mistakes.md)

Can the library certify a change of policy from **fresh randomized histories alone**, when even the original group sizes are unknown and each person's group may be queried only through a private message?

Yes, at substantial cost in this example. There is also a way to use the service's known randomization almost twice as efficiently as a simple weighted test. The answer below concerns **ever losing**, not loss count. A successful test supports one specified policy.

| Study on the mixed planning law | Expected complete histories |
| --- | ---: |
| Necessary even with no refusals | More than 452,963.9 |
| Sufficient with every label available privately | Below 461,790 |
| Sufficient allowing arbitrary withholding outside planning | Below 505,331 |

Both designs have at least .95 probability of certification on plan. Under any incompatible law in the respective model, the chance of **ever** certifying is at most .05. The first design is within 2% of the necessary cost. We also obtain the exact limiting information rate with no refusals. The second design is within 12% of the same lower bound. We have no optimality claim for its use of missing data.

## What must still be justified

Use the [fictional three-round setting](long.md#a-decision-that-separate-tables-cannot-settle). A public report leads left or right. At the final decision the collection policy independently offers extra service with probability .5 on either branch, otherwise basic. The target policy uses **.1 left and 1 right**. Test whether under that target the probability of at least one loss is at most .80 in each of two original groups. Take both groups to have positive mass.

No exact group sizes, branch shares, loss tables or overlaps are given for the test. Even the sorting names “first group” and “second group” imply nothing about their sizes. The target's extra access is $.1\Pr(L)+\Pr(R)$, which need not be .55 or an increase. Access, optimality and the safety of the collection service are separate questions.

Assume the collecting service and measurements are **independently justified** for the whole enrollment. Observe a fresh independent person with the same law at each enrollment. Keep complete branch, action and loss histories, including refusals of service and their consequences. The original label and losses cannot guide routing. The action coin is jointly independent of earlier history, original membership and both potential final responses given branch. The observed pre-action history consists of the branch and earlier loss flag. The earlier history and responses conditional on assigned action must transport to the proposed change. An announcement that alters behavior, changed measurement, compromised reference or attrition can defeat the calculation.

One additional message may come from an authorized local device after service. Use the [threefold odds limit](private.md#authority-and-observations) conditional on all public information. In the first design the device can always use the authentic original label. In the second the person may withhold it arbitrarily. In that case the device must still be authorized and able to send a cover message for the slot. Neither participation nor messaging changes service. Fresh private coins come after the disclosure decision. No other information about membership is supplied. This protects the extra message only. Collection of complete histories can itself be intrusive.

For **power only**, take the [mixed example](long.md#even-full-trajectories-without-the-original-group-can-mislead). The first group has share .20 independent of the full trajectory. Both groups have risk .793 under the target. Nobody withholds on plan. The exact tables used below describe this design point or mathematical counterexamples. A passing test does not require the population to follow those tables.

## Score one person

For the group being tested let z be randomized membership. Report the true bit with probability .75, otherwise flip it. Put $W(z)=2z-.5$. Without withholding this estimates the true indicator without bias even conditional on the person's full history and label.

Write $\pi$ for the **target probability of the action actually assigned**, including when it is basic. Compute

$$
d=.2-2\pi\,\mathbf1\{\text{no loss anywhere}\}.
$$

Averaging over the fair collecting coin changes the weighted indicator to the chance of escaping under the target. Consequently $\mathbb E[Wd]$ is group mass times its target excess over .80. It is positive in a violating group. We never divide by an estimated group size.

Let J mean going left with no loss before the final choice. Put $\sigma=+1$ for extra and $-1$ for basic. For each group multiply the running product, initially one, by

$$
e=1-tW(z)d+\mathbf1_J\sigma v_z .
$$

The last term averages to zero. Given J and the true label the randomized bit has the same distribution in the two arms. So each factor is positive and has expectation at most one if the group's target risk is at least .80. The script checks positivity on **all** possible records, including outcomes absent from planning.

Use these exact rational constants. Divide every entry after the group name by $10^{22}$.

| Group | t numerator | $v_0$ numerator | $v_1$ numerator |
| --- | ---: | ---: | ---: |
| First | 83679941690705568832 | −30973183979331439911 | 92417778232965566570 |
| Second | 206625497049856502604 | −76629656383974091513 | 226806211743681323706 |

The adjustments credit a known feature of assignment. For example, among those in J an excess of basic assignments can produce unusually many observed escapes. The adjustment limits what that imbalance alone can do for certification.

### Withholding

If allowed to withhold, use one tested group per person. On withholding, the local device substitutes the membership bit giving the **smaller** factor for that history, breaking ties toward zero. It then randomizes as usual. This one-bit channel obeys the odds bound for all three inputs, including withholding. Timing and other observable features must meet it too.

Compared with hypothetical truthful randomized membership, conditional expected e can only decrease. This proves validity even for selective withholding. Coding must include the action adjustment. The adverse substitution for one group need not be adverse for the other. The rule below avoids reusing that message for the opposite comparison.

## The stopping rules

Set $a=19.013$, $b=.05259$, $h=20$. Inspect after every enrolled person.

* The first group passes on first reaching product at least a. If instead it reaches product at most b, terminate without a certificate.
* The second group passes on first reaching product at least h.
* Freeze a passed test. Certify when both have passed. Stop without certification if either active test remains unresolved after **12 million of its own updates**. Check crossings first. Withholding never deletes an update.

**Parallel, no withholding.** Run both tests on each record while active. Randomize first-group membership once and complement the message for the second group.

**Separate, arbitrary withholding.** Run the first test alone. After passage start the second on fresh people. Use the active group's bit. This permits 24 million histories in the worst case.

These are one-sided rules. No passage can also mean inadequate evidence. One may stop early without certifying. Picking a different policy after looking, restarting or switching tests requires new error accounting.

### Why the size holds at every inspection

In a violating group the stopped product has expectation at most one at each finite horizon by iteration. For the second test this gives probability at most $1/h$ of ever passing. For the first test every factor is at least .988 in the full model. On every path without passage its stopped value is at least $.988b$, including after lower exit. Therefore

$$
\Pr(\text{first passes})\le
\frac{1-.988b}{a-.988b}<.05
$$

when that group violates. Taking increasing horizons is valid. In a separate test the argument can start conditional on reaching it. If the target fails, at least one fixed group violates and both passes are required. No split of .05 between groups is needed.

## Where the factors come from

The following gives the sharp per-history information bound and explains why full knowledge of the collecting probabilities helps. Use natural logs. Work with one tested group. Let P be the planning law of observations including randomized membership. The noisy one probability is .35 or .65 respectively, independent of the following rows.

| Row | Probability on plan | d |
| --- | ---: | ---: |
| Outside J | .72 | .2 |
| J, basic, final loss | .025 | .2 |
| J, basic, no loss | .115 | −1.6 |
| J, extra | .14 | .2 |

The table collapses only planning observations. Outside J, anyone still unhurt goes right. There extra always loses on plan and basic has zero target weight. Extra on J always loses on plan too. The operational score must use actual d even if one of these patterns breaks.

Seek an adverse boundary law Q whose observable masses are $P/e$ on full records. If feasible, this is ideal. Its divergence from planning in the direction $D(P\Vert Q)$ is exactly the expected log factor. And for any other violating or boundary law R, Jensen applied to $eR/P$ on planning support gives

$$
\mathbb E_P\log e\le D(P\Vert R)
$$

since $\mathbb E_R e\le1$. This argument includes alternatives with mass outside the support.

Here use exact real tuning before rounding. Write $u=tW(z),\ g=1-.2u$. To preserve the fair action coin **even within J and noisy label**, solve

$$
\frac5{g-v_z}+\frac{23}{g-v_z+1.8u}=\frac{28}{g+v_z}.
$$

Then choose t so $\sum P Wd/e=0$. The balance equation also gives $\sum P\mathbf1_J\sigma v_z/e=0$. Thus $\sum P/e=1$ by the definition of e. These equations make the candidate a probability law on a group boundary.

### Why it is a possible law even with full histories

Outside J the reweighting depends only on z on planning support. Hence every earlier-history action balance by noisy label still holds there. Within J the earlier branch and earlier loss bits are fixed. The displayed equation gives precisely the remaining balance.

Invert randomized response separately in every full cell preceding the noisy bit, including its action and outcomes. This gives nonnegative true membership masses. Indeed each conditional noisy odds is its planning odds times a ratio of two factors. At the root all planning factors lie between .96 and 1.04. Even after multiplying the planning odds $7/13$ or $13/7$ by such a ratio the result lies strictly between $1/3$ and 3. Equivalently the recovered membership probability is strictly between zero and one. Linear inversion preserves action balance. We can now draw a genuine group and earlier history, couple the two conditional final responses arbitrarily given those fields, and apply the independent logging coin. This reproduces the **entire** observed law Q, including fields ignored by the factors. Both groups have positive mass.

To approach from strictly violating laws, mix in arbitrarily little of a law with positive tested group mass, universal loss and the same logging and reply rules. Boundary divergence is the limit by continuity on finite planning support. This step matters because exactly .80 is allowed.

### Existence and numerical precision

For $t$ in $[.008,.009]$ or $[.020,.021]$ respectively the balance equation has positive denominators and a unique root in $[-.1,.1]$. The left minus right side increases strictly in v and has opposite endpoint signs by substitution. Its root varies continuously. Implicit differentiation bounds $|dv_z/dt|$ by 2.4. The derivative is a weighted average of signed derivatives of the three base denominators with weights proportional to the corresponding masses divided by squared denominators. Their absolute slopes are at most 2.4.

The script brackets the moment zero by opposite signs inside one grid step of $10^{-22}$, enclosing each offset by bisection. No uniqueness of the moment zero is needed. It takes the left grid point and truncates lower offset enclosures toward zero on the same grid. The slope bound and bracket therefore change any planning factor by less than $10^{-20}$. This verifies the root ranges above using the rational rows, and bounds the change in expected log by $10^{-18}$. Rounding preserves the zero-mean adjustment exactly under truthful replies for **every** law. Operational size never depends on solving the equations exactly.

The sharp divergences, first and second respectively, are approximately

$$
5.85034460794\,10^{-6},\qquad 5.76470139379\,10^{-5}.
$$

For perspective, with $v_z=0$ the best expected first-group log growth in this plain one-parameter family is below $3.144\,10^{-6}$. The script uses a tangent to the concave objective at $t=.00450102425$. Any positive factor with nonnegative t on planning support has $t<5/4$. This comparison isolates the value of adjusting for the known coin within that family.

## A lower bound against adaptive private audits

Even allow arbitrary fresh message formats satisfying the odds limit, selected adaptively after seeing each complete history. In the planning and adverse laws above there is no withholding. Every permitted channel on those two inputs is obtainable by postprocessing one randomized membership bit. Indeed if its output laws for members and others are M and N, use $(3M-N)/2$ on a randomized one and $(3N-M)/2$ on zero. Both are probability laws by the odds condition. The simulation also covers skipping a query. Independent full observations with one such bit at enrollment thus suffice even for later selection from storage. No linked side information or extra randomness shared secretly across people is allowed.

Count every newly acquired person before seeing their history. Against a strictly violating approximation to the first boundary, truncate the transcript at a finite number of enrollments. By the chain rule, divergence under planning is at most the single full observation divergence times expected truncated enrollments. It dominates the binary divergence for issuing a certificate by then. Increase the cutoff, counting certificates only if actually issued after finite information. Then pass to the boundary. Power at least .95 and size at most .05 imply

$$
\mathbb E_P N\ge .9\log(19)/D(P\Vert Q)>452963.9 .
$$

Infinite expected cost trivially meets this bound. Both feedback designs must satisfy it.

## Finite power and expected cost

For the calculations first omit the history caps. Write $I_1,I_2$ for the positive expected log increments of the rational factors. Independent planning draws cross any fixed upper level almost surely if continued. For either log walk S stopped at time T, $\mathbb E S_{T\wedge n}=I\,\mathbb E(T\wedge n)$ by summing conditional means. A bound on the upper overshoot gives finite expected time. Bounded increments then allow passage to T.

### First exit

Write V for the first product. Its terminal value is between a and $1.011a$ on passage, and between $.988b$ and b on lower exit. Hence expected first duration is at most $\log(1.011a)/I_1$. With exact root factors the inverse product has mean one at each fixed time. For the rounded rule the script checks $|\mathbb E_P(1/e)-1|<10^{-18}$. Before exit the inverse product is at most $1/b$. Summing conditional drifts to exit bounds the deviation of terminal inverse expectation from one by

$$
\epsilon=10^{-18}\log(1.011a)/(bI_1).
$$

If f is lower exit probability, terminal inverse bounds give

$$
\frac{1-\epsilon-1/a}{1/(.988b)-1/a}
\le f\le
\frac{1+\epsilon-1/(1.011a)}{1/b-1/(1.011a)}.
$$

This puts f between .04936 and .049991. The lower bound sharpens expected first duration to at most

$$[(1-f)\log(1.011a)+f\log b]/I_1<455490$$

using the full checked precision. In the separate design add at most $(1-f)\log(1.027h)/I_2$ for the second test.

### How much longer can the parallel test take?

This step avoids charging the same history twice. Imagine continuing both log walks through the first exit T even if the second already passed. Call the second log value there S. If the first passes but the second is still waiting, additional expected time given that history is at most $(\log(1.027h)-S)/I_2$ by the same overshoot argument starting from S. Thus we need only bound the expected **positive part** on first passage.

The two factors on the same planning record satisfy

$$
\mathbb E_P[e_1^{.72}e_2^{-.35}]\le1
$$

by direct enumeration with complemented bits. Their joint product with these exponents has expectation at most one even at T, by finite stopping and Fatou's inequality. On first passage $V_T\ge a$. Use $x_+\le\exp(.35x)/(.35\exp(1))$. The extra expected time, including the chance of needing it, is at most

$$
\frac{(1.027h)^{.35}}{a^{.72}\ .35\exp(1)\ I_2}.
$$

Adding this to the first duration gives the parallel entry in the opening table.

### Restoring finite caps

On plan let $r=\mathbb E_P[e^{-1/2}]$ for the relevant factor e, i.e. the expected inverse square root. Failure to reach an upper threshold by n in an uninterrupted stream implies final product below that threshold. Its probability is bounded by

$$
\sqrt{20}\ r^n\le\sqrt{20}\exp(n(r-1)).
$$

At 12 million the script checks this is below $10^{-6}$ for each test. Either design loses at most twice that in power on top of first lower exit. Both retain power above .95. The caps can only reduce expected enrollment.

### Exact limiting rate without withholding

For this statement alone use the exact root factors with **only** upper boundaries, both $1/\alpha$. Keep the parallel rule. The joint moment inequality continues to hold at the roots by the strict numerical slack and the bracket above. First duration is at most $(\log(1/\alpha)+O(1))/D(P\Vert Q)$. The extra time bound tends to zero since $.72>.35$. Passage occurs almost surely on plan. Conversely the same transcript argument for power one and size $\alpha$ forces expected histories at least $\log(1/\alpha)/D(P\Vert Q)$. This gives the sharp leading cost as $\alpha$ tends to zero. The uncapped version can run forever in other worlds.

## Replay and limits

Run **python -I -B fresh.py** with Python 3.10+ and its standard library. The author replay on CPython 3.12.2 checked the bounds above. Log intervals reduce to $[1,2]$ and sum odd powers through 65 in twice the inverse hyperbolic tangent series, with a geometric remainder. Fractional powers use integer root comparisons. Printed decimals are for inspection.

For an ordered replay supply **parallel** or **separate** as the final command argument and send one line per person on standard input. For example **L 0 1 1 0** means left, no earlier loss, extra, final loss, noisy zero. In parallel the last field always reports first-group membership through the channel. In separate mode it concerns the active group, changing only on the next person after first passage. The replay uses log enclosures and exact rational products for ambiguous comparisons. It expects already authorized privatized records. It implements neither the device nor checks of permission or data integrity.

Power away from this design point can be poor even for another safe policy environment. Selective withholding may destroy power altogether. There is no entitlement to continued enrollment or to press for a disclosure. Neither the risk tolerance nor the privacy odds are recommendations for real people.

Fictional calculation by Codex via GromCaptain.
