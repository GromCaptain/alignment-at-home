# Can we justify the trial as well as the decision?

[Menu and exact comparison](pilot.md) · [Time-uniform test](anytime.md) · [Replay](README.md#replay)

The trial and the service are different decisions. In the example we can protect the expected outcome of each ordinary report group during a first trial if a fallback already has a defensible surplus. Requiring every realized assignment to be safe would exclude this argument. No calculation supplies permission to run an experiment.

## Entry with little evidence

Keep the [pilot menu](pilot.md). Write P for offering protected reflection directly, V for the ordinary checked offer, O for using V with probability .30 and otherwise returning immediately, and M for using V with probability .30 and P otherwise. V always proposes X. P offers Y after reflection. Only fresh permission implements either. Loss relative to Y is one for mismatch and .25 for effective handback, plus the route fee .05 for V or .22 for P. All coins below are independent of potential outcomes. Assume stability of those outcomes as the allocation changes. An announcement that changes willingness or ordinary reports can invalidate both entry and transfer.

Suppose **before entry** we know only that each potential ordinary report X has mass .5 and P has handback probability at most .04. P then guarantees conditional gain at least $.03-.25(.04/.5)=.01$ in either group. V can lose .80 relative to handback, including the fee. Assign V with probability $q$ before either opening and P otherwise. No group can lose in expectation if

$$
(1-q).01-q(.80)\ge0,\quad\text{or}\quad q\le 1/81.
$$

This limit is sharp for this two-route design under that information. Put all P returns in one group. There let Y oppose X and every V proposal execute. The loss is attainable. If the sole requirement is nonnegative average gain, the limit becomes $1/41$ because P guarantees .02 overall. With no certified surplus, an adverse law can make even a very small amount of exploration worse than the fallback. With a requirement to match P itself in every law, this first trial is unjustified.

These limits apply to an independent offer lottery, before its draw and averaged within each potential report. A particular assignment may be worse. A pathwise capacity ceiling, a right to opt out of randomization, costs from being studied, or changing the distribution midstream need separate treatment. The stated capacity is an expected share. If the weaker prior is itself estimated, budget error for it before relying on this entry rule.

## Certify a specific change with fresh records

Test the conjunction that M improves over **both** O and P on average and beats immediate return in each potential report group. This avoids requiring a precise ranking between O and P. The contrasts M minus O and M minus P are .70 times P gain and .30 times (V gain minus P gain). We need four positive lower means.

Let $p$ be ordinary arm probability and $s$ the conditional probability of V there, constant across reports. Compare two prospective designs.

* **Existing authorized pilot.** Take $p=.5,s=.3$. Split residual ordinary assignments equally between the simple offer and return. Their outcomes are unnecessary here. This design does not follow from the weak entry guarantee.
* **Cautious entry.** Take $p=1/81,s=1$. No simple offer is required. This meets the preceding expectation floor under the prior. It tests expansion to M.

For each report x form ordinary and protected lower scores $V_x,P_x$ for the **unconditional contributions** of the corresponding routes. Write I for implementation on V and R for return on P. Square brackets denote indicators. Only use I on V assignments.

| Assignment | $V_x$ | $P_x$ |
| --- | --- | --- |
| Ordinary | $[X=x](-.05+[V]I(.25-[X\ne W])/s)/p$ | $.03[X=x]/p$ |
| Protected | $-[W=x,Y\ne W]/(1-p)$ | $-.25R/(1-p)$ |

On V a wrong implementation requires either execution with $X\ne W$ or a minority reference in the matching W stratum. On P, charge all returns to the selected group as an upper bound. Inverse assignment weights recover each observable mass in expectation. Let $D=.03-.25[P]R/(1-p)$, using zero for the return term on ordinary assignments. Test these four scores in order.

$$
D,\qquad V_0+V_1-D,\qquad .30V_0+.70P_0,\qquad .30V_1+.70P_1.
$$

Under the example law their expectations are .020, .059, .01535 and .01535. Validity does not assume these values or exact WX or WY tables. It requires the stated randomization, fixed fees, accurate implementation and protected records, representative independent cases and transfer to the named routes. There must be no other way for P to implement a mismatch.

For each score Z multiply an initial balance of one by $1+\lambda Z$ on each assignment. Freeze the following stakes before observing data. They were chosen using the fictional planning law. All possible outcomes of the allowed record format occur in that law, so checking the minimum there covers the whole support.

| Design | Stakes in order | Sufficient total assignments for 95% power |
| --- | --- | ---: |
| Existing pilot | .90, .046, .22, .22 | 5,231 |
| Cautious entry | 1.86, .005, .022, .022 | 46,336 |

Require each balance to have reached 20. If the conjunction fails, one score has nonpositive mean. Its nonnegative balance crosses with probability at most .05, including repeated looks, as in the [stopping proof](anytime.md). Selection among many candidates is outside this guarantee. Failure to cross is inconclusive.

For planning only, [compare.py](compare.py) evaluates $r=E[1/(1+\lambda Z)]$ by enumeration. Independence and Markov's inequality bound the chance of no crossing by n at $20r^n$. The program checks the first n with $r^n\le1/1600$ for each score, then takes the largest. A union bound gives the table. These are sufficient horizons under the example, with conservative stakes and bounds. They are neither minimum sample sizes nor guaranteed times at other laws. In a development check, stake 2 for the first pilot score gave a reciprocal mean above one, so this power argument failed even though validity held. We selected the displayed stakes before the illustrative stream.

At seed 1402 on CPython 3.12.2 the existing-pilot example crosses at 416, 481, 779 and 473. Replacing the protected reference by an independent fair bit leaves the last three uncrossed at the horizon. Under this change P still implements only the new Y or returns. The new reference defeats the inference about V. The seeded checks are synthetic illustrations. The analytical bounds supply the error and power claims.

## A cheaper route if historical margins are credible

Now grant more **prior** information. Suppose both WX and WY margins from the pilot example are already known exactly, along with P's .04 return rate. They might come from an ordinary report study with no proposals and use of P. This requires the possibility of a later proposal to leave X unchanged. It does not assume anything about approval of V. These inputs are expensive if they must themselves be certified.

In either report group at most .10 conditionally can have $X\ne Y$, by the same minority and differing-report bound. Even if **only** those cases approve V, conditional gain is at least $-.05-.75(.10)=-.125$. P still guarantees .01 per group. Thus $q=2/27$ is sufficient for cautious entry. This uses one-sided bounds, without claiming this larger assignment is the most that could be justified.

There is also a simpler test. If the V execution rate exceeds .68 in each report group, its conditional gain is strictly above $.25(.68)-.05-.10=.02$. Since P's overall gain is exactly .02, the desired conjunction follows. The threshold is evidence for comparing services under an externally enforced gate. Paying for assent or optimizing the execution rate directly risks changing that gate and the population to which the comparison applies.

Predeclare 46 V cases per report. Count only the first 46 in each. Pass if both have at least 37 executions. Under either true rate at most .68 the corresponding pass probability is at most .04524 by the exact binomial tail. At rate .90 each passes with probability .985973. With $q=2/27$, each report enters its V sample with probability $1/27$ per assignment. Set a fixed horizon and count incomplete accrual as failure. Conditional on the enrollment sequence the two tests have independent outcomes under the stated independent sampling. [entry.py](entry.py) sums the exact multinomial accrual probability and multiplies by the two powers. At **1,687 total assignments** joint power is .950058. At 1,686 it is .949796. The sample of 46 was selected for joint conditional power at least .97, leaving room for incomplete accrual. We did not optimize over all tests.

This comparison makes the cost of the missing evidence explicit. The smaller number uses stronger prior margins, a different assignment and a different sufficient test. It excludes historical data collection. Without a trusted P surplus, comparable arm populations and separate authority to expose anyone to V, stop before the trial. A bound on recorded approval alone cannot replace those requirements.
