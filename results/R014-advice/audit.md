# Which observation could change the decision?

[Selective consultation](frontier.md) · [Repeated advice](repeated.md) · [Exact binomial calculations](audit.py)

These are fictional designs and power calculations. No participant observations enter them. The most consequential assumption is the link between a recorded label and the person's choice under the authorized procedure. Sample size addresses a different uncertainty.

## What could actually be recorded?

Consider three possible records for the same decision population under a fixed opening.

* A service log gives the ordinary report $X$ and, if requested, a consultation $S$. To learn even the XS table, include a probability sample with access to the consultation regardless of the report or what the service rule would do. Record refusal and missing signals. A service that buys only after reversals cannot estimate the omitted cells by counting.
* A separate reflection arm gives the choice under the stipulated procedure $Y$. Random assignment alone can identify its marginal. Even exact knowledge of that marginal and the entire service log permits the independent coupling in the [no-gain theorem](formal.md).
* A validation record can pair a service variable with a **proxy** $Z$ for $Y$. For instance a sealed pre-advice choice after a fact sheet may miss later drift. A later consultation after a cooling-off period may retain the original framing. Randomizing their order can detect some carryover. Agreement or a null order effect cannot establish agreement with the unexposed decision. Both proxies might inherit the same omission.

In particular, if the definition of $Y$ excludes the advice that generated $X$, observing a fresh report after that advice does not directly measure the joint event $(X,Y)$. A legitimate alternative might define the reference as an actual revocable decision after both presentations. That changes the welfare question and may let earlier advice change the target.

A concrete stress test is to specify a class of **stable cases** in advance. Suppose a separately justified premise makes a recorded label exact there, at most fraction $u$ lie outside, and at most fraction $v$ of all cases suffer implementation error. Then a bridge of size $u+v$ bounds disagreement. Challenge the premise by constructing a case classified stable in which the choice would differ. A single such case refutes exactness there. A small observed disagreement between two proxies only lower-bounds the sum of their possible error rates. If neither stability nor another bridge is defensible, report sensitivity and withhold the certificate.

## Fixed tests

Take the XS table, fees and deferral loss in the main example as known exactly, with $c=.05$. Freeze the opening, rule, authority, analysis and sample size before drawing cases. Assume independent identically distributed cases within each test from the relevant target population or stated stratum, stable potential outcomes, no spillovers, and authorized access. These assumptions can fail for repeated sessions with one member. The probability model over that member's possible histories alone does not provide repeatable samples. Transport from other members would need an extra argument.

Suppose the observed binary bad event has probability $p$ and its target probability is at most $p+\beta$. A bound on proxy disagreement in the sampled population suffices. Score missing validation labels as bad for an upper test, retaining the original denominator. This covers missing labels when the sampling frame and defining strata are known. Missing strata or changed service behavior need separate treatment. Include any transport error in the bridge.

To certify target probability strictly below $a$, test the null $p\ge a-\beta$. Pass only at or below the largest count with binomial lower tail at most .05 at that boundary. The tail decreases with $p$ by coupling uniform draws. An impossible cutoff means no pass. When **all** fixed tests must pass for one claim, any false claim has at least one true null, so the false certificate probability is at most .05. This does not give simultaneous intervals, protect an adaptive choice among designs, allow optional stopping or cover uncertainty in the bridge. Joint powers below multiply independent arm powers. Each table row is an alternative design. Power uses a hypothetical population rate for the observable event, fixed before sampling.

### Average gain only

On each draw choose the $e$ or $b$ validation arm independently with equal probability. In the first count disagreement between S and its proxy label. In the second count $X=1$ together with proxy B. The proxy protocols may differ. The target mean is $(e+b)/2$. The full rule's exact gain is $.165-(e+b)/2$. Use the average of the two unconditional bridge bounds as $\beta$. Random arm counts matter for this binomial test.

| Draws | Bridge | Largest passing count | Power at observed rate .15 |
| ---: | ---: | ---: | ---: |
| 5,000 | 0 | 781 | .8935 |
| 5,000 | .005 | 757 | .6184 |
| 5,000 | .010 | 732 | .2449 |
| 10,000 | .010 | 1,490 | .3963 |

At .015 bridge and .15 observed rate, even perfect knowledge of this mean no longer suffices. In the main family one can flip .015 mass from A to B in cell 10 while keeping the original labels as proxies. Both measured events undercount by .015 and every observable proxy record can remain unchanged. The gain becomes zero. This supplies a concrete reason to examine the reference before scaling up.

### A limited conditional shortfall

For $h=.03$, preselect the reduced lottery with $r=12/55$. The two bounds at $\delta=.01$ suffice for the cap and gain at least $3/2750$. Test $e<.21$ and $b<.11$ separately with 5,000 cases each. With perfect labels the largest passing counts are 1,002 and 513. At observed rates .20 and .10, joint power is .3965. With .005 bridge per arm, cutoffs fall to 977 and 489 and power to .0666. Failure leaves this sufficient certificate unresolved. A direct test of the chosen policy may require less evidence.

### No expected shortfall in either report group

Even infinite exact pair tables of the example cannot certify a strict robust gain at $h=0$. Now allow validation linked to **both** X and S. Test the full lottery. Only two error rates matter.

| Sample within | Bad event relative to Y | Required for strict gain within report |
| --- | --- | --- |
| All X=A, with S elicited | S differs from Y | Below .20 |
| X=B and S=A | Y=B | Below $11/60$ |

These cutoffs follow from $g_0>0$ and $g_1>0$. No reference label is needed for X=B and S=B, since the rule defers there. Keep those cases in the XS denominator. In the exact pair family at zero slack the two conditions say $.40<t<.55$. At $t=.45$ both hold, with rates $11/60$ and $.15$. At $t=0$ the first fails, with identical pair tables. This changes certification of the fixed full rule. If the aggregate bounds already hold and we can change the rule, [one linked stratum suffices](one_group.md).

With 5,000 independently sampled **eligible** cases per row and those observed rates, the following are exact tests up to displayed rounding. Screening costs differ across rows. The eligible shares are .6 and .3.

| Bridge in each sampled stratum | Largest counts, in order | Joint power |
| ---: | ---: | ---: |
| 0 | 953, 871 | .9104 |
| .005 | 928, 846 | .6684 |
| .010 | 904, 822 | .3287 |

An overall error bound cannot simply be reused within a selected stratum. With only total error bounded by $\beta$, a stratum of mass $m$ may have error up to $\min(1,\beta/m)$. A bridge measured only among volunteers can also fail. Linking cases is useful only where authorized and where it preserves the meaning of the reference. If that is impossible, the logical information requirement remains useful as a stopping rule.

### The repeated decision

In the [three-consultation example](repeated.md), hold the other margins fixed. Test whether the third answer's error conditional on disagreement is below $37/160$, which strictly favors disclosure. At 500 sampled disagreements, perfect labels and observed rate .20, the cutoff is 99 with power .4822. With conditional bridge .02 the cutoff is 90 and power .1437. Both use a prospective sample including disagreements where the current rule would stop.

## When the log itself is estimated

The numerical guarantees above condition on exact XS. For a different known table write $m_{xs}=P(X=x,S=s)$ and $p_x=P(X=x)$. The same full rule gives

$$
g_0+g_1=\tfrac12[(d-c)p_0-e-b+m_{11}]+d m_{10}-c p_1.
$$

For group bounds use $g_0\ge((d-c)p_0-e)/2$ and $g_1\ge d m_{10}-c p_1-b$. Test the required inequalities over a joint confidence region for all estimated quantities, including the group denominators. For example, allocate a total error budget across fixed one-sided binomial bounds by a union bound, intersect with probability constraints and check the worst linear contrast. Conditional caps multiply through by $p_x$ without division. Reject inconsistent inputs and investigate them. The closed-form optimum in the main chapter need not survive a changed XS table.
