# A marker can solve the problem without predicting who switches

[Overview](README.md) · [Sharp matching](transport.md) · [Exact calculation](marker.py) · [Changing the decision](policy.md)

In the earlier [exchange example](../R014-implemented/moving.md), as little as .005 of the population changing reports could exhaust the safety margin. Here we permit **arbitrary** report switching consistent with the separate tables. A single pre-existing bit can still make learning possible. It gives no extra ability to predict the original report given the old stratum. It tells us where losses can concentrate.

## Population and promise

Use the fictional library decision. Each fresh case has two plans. The member has authorized a reflection procedure as the reference for this decision. Its choice Y may differ from both an initial preference and an ordinary report. Ordinary service V proposes the report $X_q$ after hearing the advertised probability q of V. Otherwise the person receives reflection P, which proposes Y. Assignment is independent of potential records. Each procedure implements only on fresh permission. A genuine return preserves both options. Fees of .05 for V and .22 for P apply even on refusal. Gain over immediate free return on a case is

$$
q[-.05+E(.25-\mathbf1\{X_q\ne Y\})]+(1-q)[.03-.25R]
$$

where E indicates ordinary execution and R indicates protected return. Keep Y and R fixed under the announcements. Permission, the right to use these records and the legitimacy of the reference are independent premises. Trial histories have no further effect on responses. No participant supplies both records.

Protect each group defined by the potential entry report $X_a$, with $a=2/27$. Require positive **conditional expected** gain for each group at every new announcement above entry. Allow study-level probability at most $\alpha$ of ever violating that condition, uniformly over compatible worlds. Entry itself needs a weak guarantee. Seek probability at least $1-\alpha$ of reaching an actual assignment at $Q=.30$ on the planning law. Take $0<\alpha<1/2$. Merely identifying a favorable service at Q cannot justify trying it.

## A family of exact historical tables

W is a fair bit determined before assignment. Another such bit B marks one tenth within either W. Imagine an existing indicator of unusual access needs. This is a hypothetical distribution. It does not assert that a real indicator has the required stability or may be collected. Here these fields are available only for evaluation.

* Within every WB stratum, **at every q**, the ordinary report equals W on .96. In particular this is true of $X_a$. B contributes no information to this prediction once W is known. Between entry and another announcement the fraction switching can range from zero to .08 regardless of marker strength.
* Conditional on W the three protected column masses (majority $Y=W$ with execution, minority with execution, minority with return) are $m=(.94,.02,.04)$. At strength $\lambda\in[0,1]$ their joint masses with $B=1$ are
  $$
  (1-\lambda)m/10+\lambda(.04,.02,.04).
  $$
  Subtract from m for $B=0$. Even at strength one the flag can occur on majority choices. No relationship between group, protected column and current ordinary outcome beyond the stated tables is assumed.
* Learn ordinary execution rates conditional on WB and **current** report from fresh assignments. Each rate has known Lipschitz bound 6 in q. On the planning curve all eight equal .90 up to entry, then fall linearly to .30 at $s=.20$, then rise linearly to .90 at Q. The curve is used for power. Uniform validity allows other rates obeying the bound. There is no continuity requirement on an individual's responses.

The history supplies exact entry, report and protected margins here to isolate identification. In particular we are not estimating a near-perfect marker by inspecting the same outcomes it will certify. [Sample checks](evidence.md) address a different question.

## Exact answer

Reliable reach is possible **if and only if**

$$
\lambda>904/1305\quad(\text{about } .69272).
$$

For intuition consider the lower gain at s. Values apply to either original group.

| Strength | Sharp lower gain |
| ---: | ---: |
| 0, equivalent to ignoring B | −.00940 |
| .50 | −.00476 |
| .70 | +.00019 |
| .80 | +.00280 |
| 1 | +.00802 |

At strength .8 the lower gain at the target is .02374. Even at strength zero the target alone has a positive floor of .0187. It is the path that fails.

### Identification at one point

For group zero use each WB stratum separately. Group mass equals .96 or .04 of the stratum according as W is zero or one. Use rows implement zero, implement one, return. Their masses follow from current rates. Columns are as above. Apply [partial matching](transport.md) to the displayed case gain. Sum and divide by .5. Symmetry gives the same answer for group one on the planning law. Implementations determine the current report when a plan executes. The return row can always be split by current report in the required proportions. The result is exact at any $q>a$ since nothing links reports across announcements. At a itself use the right limit only as a conservative bound.

A useful check is to compare markers by garbling. Given higher strength, keep B with probability equal to the weaker-to-stronger ratio, otherwise draw an independent bit with probability .10. This reproduces the weaker tables on the planning law. Any strong-table joint world therefore fits the weak evidence after garbling, so the floor cannot fall with strength. Here the analyst receives only the indicated tables. If the weaker bit were a known invertible randomization of a separately constrained latent measurement, deconvolution could change the problem.

### Exactly where a zero occurs

At s the script computes the root by a secant between .69 and .70, then verifies a zero there by **equal feasible lower and upper witnesses**. At a fixed q the minimum is convex in strength because the price formula maximizes affine functions of the margins. The strictly negative value at .69 therefore implies a strictly positive value above the root at s. Monotonicity suffices below.

To check all q at the root, divide the path at s. On each side the row masses and gains are affine in q. For each tested subinterval obtain optimal prices at the two ends and interpolate those prices linearly. Feasibility persists pointwise, giving a quadratic lower bound. If its endpoint values are l and r and its midpoint value is m, the middle Bernstein coefficient is $2m-(l+r)/2$. Nonnegative endpoints and a positive middle coefficient prove strict interior positivity by expansion in $(1-x)^2,2x(1-x),x^2$ for the normalized coordinate x. Bisect if this check is insufficient. One interval on the left and three on the right certify the whole path, with zero only at s. The same calculation works for the [veto frontier](policy.md). A plot or a finite grid without the interpolation argument could miss a barrier.

### Why learning follows

Entry is justified even with no rate data. Within either entry group the mismatch mass conditional on that group is at most .10 by counting at most .06 minority references in its matching W stratum and all .04 cases in the differing stratum. Hence ordinary gain is at least $-.05-.75(.10)=-.125$. Protected gain is at least $.03-.25(.08)=.01$ because the group has mass .5. These bounds give zero at a.

For strict paths use the [previous shrinking-interval procedure](../R014-implemented/reach.md#a-procedure-that-crosses-every-strictly-positive-path) with eight cells. More explicitly, number batches j starting at one. Collect j fresh V assignments in each cell, counting returns. All enrollments have probabilities bounded away from zero. Use simultaneous radii $\sqrt{\log(16j(j+1)/\alpha)/(2j)}$. By Hoeffding and a union bound all intervals hold with probability at least $1-\alpha$. Widen by six times the proposed step. At the proposed point minimize over the permitted rates and matchings jointly. This is a linear program since row masses are affine and the point is fixed. For a sufficient check one can instead fit prices at nominal projected rates using the **proposed** gain matrix, verify feasibility on every proposed cell and test against the worst permitted row margins. Use the joint program for the progress proof. Reusing prices from the current gain matrix without a new feasibility check can be invalid.

Try Q if certified, else take the largest passing dyadic increment among $1,1/2,\ldots,2^{-j}$ that fits, or stay. All moves on the coverage event are justified. For progress the sharp floor varies continuously, including its **relaxed** value at entry. To change one row margin within a stratum, shift excess row labels to deficient ones, preserving the selected group and column. The moved mass is at most half the row distribution's sum of absolute changes. The cost change is bounded by that mass times the score range. Reverse the argument, add any uniform change in gains, sum strata and divide by group size. Thus a strictly positive minimum on the compact path allows some fixed positive step wherever it fits once intervals are narrow enough. The target is reached in finite time on the coverage event. No useful uniform budget follows close to the threshold.

### Why adaptation cannot rescue the other cases

If the floor at s is nonpositive, take an attaining pairing there for one group. Hold its entry membership and protected cells fixed. Realize all earlier ordinary margins by conditional draws within WB, using the entry label itself at a and drawing entry execution at its required rate. This can be done jointly, for example with latent uniform variables. From s onward freeze the ordinary report and implementation of s. All rate bounds hold. Protected conditional gain is positive. Consequently increasing q from s makes that group's gain strictly negative.

This one alternative matches the **entire observable history law before the first assignment at or above s**. It violates the criterion at every such assignment. Uniform validity limits the chance of crossing to $\alpha$, even on the planning law. The [first crossing proof](../R014-implemented/barrier-formal.md) explains the quantifiers. If the response can depend on the whole history, if people are followed across announcements, or if more joint information is released, revisit both the continuation and the learning argument.

**Consequence.** Choosing additional evidence solely for accuracy at reconstructing the original label can discard exactly the useful bit. In this example the bit restricts which group members can simultaneously be exposed to mistakes and costly handbacks. The exact menu and whether B can also be used to act are separate decisions.
