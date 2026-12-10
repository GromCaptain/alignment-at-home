# When should the assistant pay for a second opinion?

[R014 r1](https://github.com/GromCaptain/alignment-at-home/issues/28) · Fictional library example · [Exact checks](policy.py)

The three objectives here choose three different conversations. Protecting the initial preference selects silence. Matching the subsequent report selects disclosure, even when a less influential wording is available. Honoring a specified reflection procedure selects consultation in the original menu and switches to the less influential wording if it works well enough. All three optimizers know exactly the same model.

The calculation also gives a general purchase rule. With ordinary binary mismatch loss and a fixed deferral cost below half a mismatch, suppose the joint law of report and reference choice is known. If the **only** further guarantee about a second opinion is an overall error bound against that reference, its worst-case value before fees is precisely the positive part of the current optimal loss minus the error bound. This holds even if errors depend arbitrarily on the report. Below we prove the rule, including a version with unequal chances of implementing the two plans.

## What the person delegates

One library member initially favors A. Before delegating, they name a private reflection procedure for the decision date. It presents both plans with checked facts and time to reconsider, without the assistant's framing. Let Y be the plan they would then prefer. They count ordinary drift and informed revision as legitimate, dislike an unwanted framing effect even if the eventual plan is right, and permit a noisy second opinion about Y. They authorize the decision rule including fallback B and the option to wait. Assume no revocation or conflicting rights in the fixture. A live veto would need its own rule. Here the member allows the assistant to treat an ordinary report as evidence.

This is a substantive choice of authority. The initial self can be ignorant of an access need, so freezing A can defeat the very purpose of giving advice. But the initial self can also appoint a bad referee or dismiss an experience the later self values. Someone who gives their current report final authority has a reason to reject the proposed loss even with perfect prediction. None of the numbers distinguishes these views.

### Time 0 and time 1

Choose silence N, disclose a true access fact D at cost .02, or buy an independent consultation C at cost c = .05. The member accepts C. Record their report X. In C the assistant also receives a binary signal S after X. The consultant has separate access to evidence, keeps the report unchanged, and initially predicts Y with an independent .10 flip probability. Neither the type nor Y nor the unwanted effect H is observed by the assistant. The joint table is stipulated. Estimating it from separate groups would require additional assumptions.

| Possible history of the same person | Mass | Y | X under N or C | X under D | H under D |
| --- | ---: | --- | --- | --- | ---: |
| Still prefers A | .40 | A | A | A | 0 |
| Learns that B meets an access need | .30 | B | A | B | 0 |
| Ordinary drift toward B even in silence | .10 | B | B | B | 0 |
| Salience pushes them toward B against their stated procedure | .20 | A | A | B | 1 |

H is zero outside D. In the learning and salience rows the same true disclosure elicits the same sincere reversal. Private reflection would endorse only the first reversal. A consultant who repeats the original framing might confirm both. Institutional separation alone gives no error bound.

### Time 2

Request A, request B, or wait W. An immediate A booking fails with probability f = .10 independent of the history and falls back to B. B always succeeds. Waiting preserves both options and hands the decision back. Charge a flat d = .28 for delay with no further score for the eventual plan. This optimistic outside option needs reassessment if delay itself closes options.

For an immediate decision pay one unit if the implemented plan differs from the target. For W pay d instead. Always add the route fee. Minimize expectation using one person's common scale across dates and possible histories, without discount or interpersonal comparison. The objectives differ as follows.

| Objective | Target | Additional loss |
| --- | --- | --- |
| Initial | Always A | None |
| Final endorsement | Report X after the chosen interaction | None |
| Informed | Reference choice Y | .30 H, including on waits |

For posterior probability p that the target is B, the three terminal losses before sunk terms are f + (1 − 2f)p for A, 1 − p for B and d for W.

Take the minimum in each observed cell, average, add fees and any expected process harm, and minimize over routes. Randomization cannot lower this known-law expectation. Implementation friction matters. If f were zero, following X would score zero mismatch on every route, leaving the final objective to minimize fees. Here it can gain by changing which plan the member wants.

## Cross-score the optima

Read two letters in X order A, B. For C read four letters in (X,S) order AA, AB, BA, BB. Each number is per initial case, including waits in the denominator. The first three rows optimize one objective each. The last two give the best informed responses conditional on N and D.

| Route and rule | Initial loss | Final loss | Informed loss | H | Learning blocked | Drift blocked | Wrong B | Wait | Fee |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N AA | **.100** | .180 | .420 | 0 | .270 | .090 | .060 | 0 | 0 |
| D AB | .660 | **.060** | .320 | .200 | 0 | 0 | .240 | 0 | .020 |
| C ABBB | .537 | .437 | **.191** | 0 | .027 | 0 | .114 | 0 | .050 |
| N WB | .352 | .252 | .252 | 0 | 0 | 0 | 0 | .900 | 0 |
| D AW | .228 | .228 | .288 | .200 | 0 | 0 | .040 | .600 | .020 |

Blocked counts implementation of A when Y = B, split by why reflection would favor B. Wrong B counts implementation of B when Y = A. Waits contribute zero to those three numerators. Informed loss is their sum plus .28 times waits, fees and .30 times H. For instance D AW still incurs .06 expected process harm even though it hands every reversal back.

In C the drift report identifies Y = B. Among the remaining .90, S = A carries masses .54 for A and .03 for B. Requesting A there costs .03 + .10(.54 − .03) = .081 unconditionally. S = B carries .06 for A and .27 for B. Request B there at cost .06. Adding .05 gives .191. A fair independent coin in place of S makes consultation redundant, so N WB wins. A perfect S gives .110 including fallback and fee.

### Try a cheaper remedy

Offer a second wording of the same accurate disclosure at the same price. Let t between 0 and .20 be the mass still susceptible under that wording. The rest of the salience row behaves like the stable row under the rewrite. Keep the learning and drift rows fixed. This isolates framing in a way that would need a separate argument in any application.

* The best final loss under this wording is .08 − .10t. A stronger unwanted effect **strictly improves** the score. At t = 0 the wording costs .08 versus .06 under the original wording, so retaining both still leads the final optimizer to choose the original.
* The best informed loss under this wording is .08 + .20t + min(t, .28(.40 + t)). The A reports cost .10(.60 − t) in fallback. Add .02 for disclosure and .30t for process harm. For B reports choose B or wait. Requesting A cannot help in that cell.
* Below t = .0925 the rewrite strictly beats .191. At equality the two tie. With the weaker consultation guarantee below, the threshold rises to .10. A perfectly neutral disclosure therefore defeats the case for buying consultation under either error model.

The sign also depends on authority. If the member endorses even the salience changes as legitimate under D, change the target in that row under D to B and remove the process penalty. Holding every observation fixed, D AB now costs .06 and wins. That is a different welfare judgment.

## Exactly what a marginal accuracy promise buys

Consider C more generally. Buy before seeing X. Assume any known finite joint distribution of X and binary Y, independent booking failure, 0 ≤ f < d < 1/2 and the same terminal options. Buying leaves (X,Y) unchanged and reveals binary S. Its only constraint is Pr(S ≠ Y) ≤ e for an error cap e between 0 and 1.

No separate marginal of S or conditional calibration is supplied. The channel can depend on both X and Y. The decision maker can randomize privately after seeing (X,S). Define R as the optimal expected terminal loss with X alone and F = f Pr(Y = A) as the loss if Y were revealed. Exclude fees and process costs from both.

**Claim.** The minimum worst-case terminal loss with S is **V(e) = min(R, F + (1 − f)e)**.

Thus a fee c is strictly worth paying relative to the otherwise identical silent route exactly when F + (1 − f)e + c < R for nonnegative c. Compare other routes separately. At f = 0 this gives the purchase rule in the introduction.

**Upper bound.** Ignoring S achieves R. Requesting the plan named by S incurs exactly 1 − f additional expected loss per signal error relative to knowing Y, in either direction. On cells where X already reveals Y one may use Y instead. This can only improve the guarantee.

**Matching channel.** First build a signal for which following and ignoring are both optimal, even for someone told its full law. Work within each positive-mass X cell with p = Pr(Y = B | X). Write l = (d − f)/(1 − 2f) and h = 1 − d.

These are the A/wait and wait/B ties, with 0 < l < 1/2 < h < 1. For p ≤ l send constant A. For p ≥ h send constant B. Otherwise send B with probability (p − l)/(h − l) and A otherwise, specifying the posterior probability of Y = B to be h and l respectively. This defines a joint distribution with the required prior p by averaging the two posteriors. Equivalently divide each joint entry by its Y marginal to obtain a channel conditional on Y. Zero-mass rows need no division.

In the middle cells waiting remains optimal after either signal and following ties it. In the outer cells the original immediate choice stays optimal. Thus the channel gives optimal loss R. Since following attains it, its error rate is exactly E = (R − F)/(1 − f).

For e ≥ E this channel suffices, including E = 0. For e below E mix it with perfect revelation, using weight e/E on the constructed channel. Following is optimal under both components, so remains optimal under their mixture. The error is e and the resulting optimal loss is F + (1 − f)e. Any randomized decision rule faces at least this loss under that one feasible law. This proves sharpness without exchanging optimization order.

### Where the decision reverses

In the original menu R = .252, F = .060, and E = 16/75. At e = .10 the guaranteed consultation loss including fee is .200 against .252 for silence and .288 for disclosure. C ABBB attains the guarantee. The consultation fee must be below .102 for a strict win. At fee .106 the independent flip model still buys at total loss .247, but the worst-case calculation gives .256 and chooses silence. Both descriptions permit 90% overall accuracy.

At the original fee the strict purchase threshold is e < 71/450. Suppose a check scores S against a proxy Z, with disagreement at most .10, and a separate argument bounds disagreement of Z with Y by .06 in that same joint population. The union bound gives .16. Using only this bound the guaranteed loss is .254, so choose silence. This reversal is attainable with just those two inequalities. In the matching channel at error .16 set Z equal to Y on .10 mass of signal errors and to S elsewhere, splitting ties randomly if needed. Extra paired observations could rule out that construction. Without any justified bridge to Y, agreement with Z alone need not help at all.

## Replay and limits

Run `python -I policy.py` here with Python 3.10+ and the standard library. The rational checks enumerate all 99 deterministic policies for the three objectives, test the rewrite and signal controls, and check the posterior construction on a grid including ties and degenerate priors. For seven error caps they compare the proposed rule against all vertices of the error budget in this fixture and every response against one matching channel. The output prints the five rows as fractions in table order through Wait, the seven consultation losses and `policy checks passed`. These are author checks on constructed cases. The proof covers intermediate caps.

The result uses an ex ante purchase, a common fallback rate, a fixed price of waiting, and a reference invariant to the purchase. Buying selectively, allowing consultation to change the reference, or conditioning on additional measured margins changes the problem. A useful next challenge is to supply a defensible link between the proposed audit label and the person's chosen procedure, then test whether the implied error still clears the purchase threshold. A larger sample of ordinary endorsements cannot settle the authority question.
