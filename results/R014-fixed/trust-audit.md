# Exactly 28 protected-record checks in one marker experiment

[Discrepancy model](trust.md) · [Calculations](trust.py)

Use recorded strength .8. Assume the entry and ordinary procedures **already use the same reference bit T**, even at future announcements. Only the protected procedure may record a different bit. Its record, including that bit, is stable across announcements. There is no prior cap on disagreement. Can occasional comparisons against T restore the path?

**Twenty-eight checks suffice and 27 cannot.** Count the maximum number of protected records on which the learner obtains T. Let the learner choose records adaptively and use unlimited ordinary and unlinked protected observations. Require at most .05 probability of any unjustified move, uniformly, and at least .95 probability of reaching .30 on the truthful planning law. The minimum uses a private lottery and leaves a very small margin. A 36-check variant has more slack.

This assumes an independently maintained reference that really matches the ordinary field. The proposal does not recover the member's entry preference. A check reveals T on an identified protected record, under separate permission. Assume correct linkage, no selective refusal or attrition, no extra effect on behavior and independent fresh people. Only the stated records and these checks are available. The historical tables are population facts. A finite linked roster or the ability to select people by hidden characteristics could change the result.

## Which errors matter?

Call a reference a minority choice if $Y\ne W$. Use the following conditional **false marking** rates among records with $B_P=1$, within each W.

* $u_w$ is the probability of $T=0$ on a minority execution.
* $v_w$ is the probability of $T=0$ on a minority return.

For either specified w, these cells have population masses .0082 and .0164 respectively under protected assignment. Using the [column price differences at .20](trust.md#why-the-strict-inequalities-suffice-along-the-entire-path), an upper penalty for original group zero, before dividing by .5, is

$$
C_0=.00164u_0+.00328v_0+.00123u_1+.00574v_1.
$$

For $C_1$ exchange W labels. Moving a marked minority record to its actual unmarked stratum can lower the certificate. Moving one the other way only helps. Both directions on majority records have zero price difference here.

In fact bounding these two sums suffices for the **whole path**. At the endpoints used for price interpolation the script checks that the majority differences remain zero and the minority differences are nonnegative. Let $k(q)$ be the largest ratio of a minority difference to its corresponding value at .20. The conditional penalty is at most $2k(q)C_i$. The maximum of these ratios is convex in prices, so the endpoint chord still bounds it between endpoints. The same quadratic checks show a strictly positive floor away from .20 for $C_i\le.0014$. At .20 use a slightly stronger **closed** budget $C_i\le(1-\delta).0014$ for some known $\delta>0$. This gives the uniform positive margin needed for learning. These conditions are sufficient. Some populations with offsetting discrepancies could pass a more detailed check.

## A stratified audit

Collect records at the independently justified entry announcement. Put $A=.00164$, $B=.00574$, $f=.0014/(A+B)=70/369$. For each $i=0,1$, take 14 independent checks from this design.

1. With probability $A/(A+B)=2/9$ request a marked minority **execution** with $W=i$. Otherwise request a marked minority **return** with $W=1-i$.
2. Take the next fresh protected record of that kind and compare its bit to T. Stop without advancing on disagreement. Repeat with a fresh cell draw.

If all agree, continue with probability **.9502**, otherwise stop. On continuation use the conservative budget with $\delta=10^{-6}$ and a single error allowance .00001 for the entire [ordinary learning path](trust.md#why-the-strict-inequalities-suffice-along-the-entire-path). Freeze the rule before the audit. There is no repeat after failure.

Write $x_i=(Au_i+Bv_{1-i})/(A+B)$ for a check's chance of disagreement. Direct comparison of coefficients gives

$$
C_i/(A+B)\le x_i+.75x_{1-i}.
$$

If a budget fails, this last expression exceeds $d=(1-\delta)f$ for some i. Then

$$
(1-x_i)(1-x_{1-i})\le1-d.
$$

Indeed maximize the product on $x_i+.75x_{1-i}=d$ by taking $x_{1-i}=0$, since $.75<1-d$. Thus the chance of continuing on a budget failure is at most $.9502(1-d)^{14}$. Adding the ordinary error allowance gives less than .05. On truthful planning data every comparison agrees. The chance of reaching the target is at least $.9502-.00001>.95$ by the learning guarantee.

The design limits **checks**, not total assignments. At entry each requested kind has positive probability. Serial waiting for all 28 comparisons takes about 2,254 entry assignments in expectation under truth, including ordinary assignments while waiting. The tiny margin can also make subsequent learning very slow. For a less brittle alternative take 18 checks per design, set $\delta=.10$, always continue after full agreement and give ordinary learning .01 error. The same calculation gives total error below .045. These rules assume enough time and continuing authority.

## Why 27 checks fail even with adaptive selection

Use two possible worlds, one targeting each original group. In world i set

$$
u_i=v_{1-i}=f,\qquad u_{1-i}=v_i=0.
$$

Move exactly those falsely marked records into the reference-unmarked stratum, exchanging the same mass of unmarked majority executions within W. No other records disagree. The [script](trust.py) constructs a zero-gain matching at .20 for group zero. Relabeling gives the other one. Freeze there as in the [barrier construction](trust.md#why-even-equality-can-block-the-path). Every assignment at or above .20 is a violation in the corresponding world.

Before crossing, all free observation laws agree with truthful planning. The ordinary bit equals T. On a given protected record, let $d_0,d_1$ be its conditional probabilities of **agreement** in the two alternatives given its free fields. Always $d_0d_1\ge1-f$.

* Each of the four targeted cells disagrees with probability f in one world only.
* An unmarked majority cell has mass .4446 within the population for its specified W. The two disagreement probabilities, in some order, are $.0082f/.4446$ and $.0164f/.4446$. Their complementary probabilities have product larger than $1-f$.
* Other cells agree in both.

Consider any transcript that crosses on truthful data. Include private coins and all free records used before the crossing decision. Every answered comparison agrees there. In either alternative the likelihood factor for seeing the same pre-crossing transcript is the product of the agreement probabilities of its newly checked people. Selection and stopping contribute no extra factor given history. This holds even for selection from earlier records because distinct fresh people have independent labels conditional on their free fields. Rechecking one record supplies no new factor.

With at most n checks, the arithmetic mean of the two likelihood factors is at least their geometric mean, at least $(1-f)^{n/2}$. Integrate over the truthful crossing transcripts. The **average** crossing probability in the alternatives is at least

$$
.95(1-f)^{n/2}.
$$

One can first sum over crossings by any finite cutoff and then take the limit. At $n=27$ this lower bound exceeds .0555. Some alternative therefore violates the .05 error requirement. This argument allows the learner to use every free field and adapt announcements subject to the given random assignment. It does not treat the number of unlinked observations as scarce.

## What would break the repair?

The result uses stable protected recording, authentic ordinary recording and a comparison source outside the adviser's control. If a checked case can be rewritten before comparison, agreement loses its meaning. If some comparisons cannot be obtained, counting those as agreement is unjustified. A conservative variant stops at the first missing comparison, which can sacrifice the power claim. If ordinary markers can change selectively at a new announcement, even a complete protected reconciliation cannot address the [ordinary-only obstruction](trust.md).

Run `python -I -B trust.py`. The author check on CPython 3.12.2 gives error upper bounds approximately .04999549 and .04439625 and verifies the 27-check obstruction by squaring the inequality. The numerical claims concern this fictional study and exact historical margins.
