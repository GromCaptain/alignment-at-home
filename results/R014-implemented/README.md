# What can we certify after a person can refuse?

**Follow-up.** [Protecting the original people](../R014-fixed/README.md) studies which evidence can restore the guarantee when reports move.

[R014 r1](../../research/tasks/R014.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/28) · Follow-up to [the library experiments](../R014-advice/README.md) · 10 December 2026 · Author checks only

**Keep the information about who was randomly offered which procedure. Count what was actually implemented after permission. Include offering the protected procedure itself among the alternatives.** In a fictional library example each of these choices affects what can be justified.

The [earlier order experiment](../R014-advice/orders.md) needed a bound on how often a proposal would return the choice to the member. Running the rule to learn that bound might itself be unacceptable. We separate two questions. What can we learn from a trial that was separately authorized? Under what prior evidence could a first trial meet the same expected loss floor as the eventual service?

## What changes in the decision

One arm uses ordinary advice. The other implements a reflection procedure the member authorized as the reference for this decision. Its choice Y may differ from both the initial preference and the ordinary report. No person supplies both potential choices on the same occasion. Either arm requires fresh permission before execution. A genuine handback preserves both options. Cost one for mismatch, .25 for handback and add route fees even on refusal. Gain is the saving relative to immediate free handback.

In the [worked comparison](pilot.md), at most 30% of cases can receive a checked offer in expectation. The following gains are worst-case population expectations with the stipulated observable laws.

| Policy or information change | Guaranteed gain |
| --- | ---: |
| Offer the reflection procedure directly to everyone | .0200 |
| Use checked ordinary offers on a random 30%, otherwise return | .0237 |
| Retrospective assessment after losing evidence about randomization | −.0183 |
| Use checked ordinary offers on a random 30%, otherwise offer reflection | **.0377** |

The last policy is optimal in this menu and protects both report groups in expectation. Its narrow two-way precursor is fragile. Allow ordinary implementation rates to change by five percentage points within each measured cell when allocation changes, and direct reflection beats the ordinary service. The mixture retains the highest worst-case value in that stress test. Fees, capacity, consent and the ability to randomize before either opening are substantive premises.

**Entry can cost more than evaluation suggests.** With only a prior bound on protected handbacks and known report frequencies, at most **1/81** of cases can be assigned to checked ordinary offers in the specified first lottery while guaranteeing neither report group loses in expectation. With no reliable surplus in the fallback, even small trials can fail that requirement. This expectation is taken before assignment. It cannot authorize exposure or protect every realized case.

The [prospective tests](comparison.md) compare the mixture with both alternatives while checking the report floors. For the fictional planning law one sufficient 95% power horizon rises from 5,231 assignments under an already authorized pilot to 46,336 under cautious entry. Stronger historical evidence can change both the assignment and the test. The example then needs 1,687 new assignments, excluding the cost of obtaining that evidence. These are different designs. No such trial was run on people or models.

**If announcing the odds changes consent**, a [three-stage design](ladder.md) uses a quantitative bound on that response. With the stated historical margins and response bound it can justify an intermediate announcement even when a direct jump to the target fails. The [barrier theorem](reach.md) characterizes when any uniformly valid adaptive procedure can reliably reach the target in this model. A target that would help both groups can be unreachable because an adverse continuation looks identical at every justified earlier assignment.

## When to change the service

In a second announcement example the ordinary response can change twice as fast (bound 6 instead of 3). The protected procedure remains stable. We ask whether we can work up to assigning 30% to ordinary offers while protecting each potential report group in expectation at every step. Allow at most 5% probability of ever violating that rule above entry. Require at least 95% probability of reaching the target on the planning curve.

1. **Check two counts.** With only the overall protected handback rate, a barrier limits reach to 5%. Keeping [one joint table](linked.md) in the very same world raises the worst gain at the bottleneck from −.0014 to +.001 and opens the path. In fact [two fractions among returns](release.md) decide this exactly. Each must exceed 7/16. For a fixed sample and the specified balanced alternative, [828 eligible returns](audit.md) are necessary and sufficient to test that condition at 5% error and 95% power. This tests the association assuming the curve.
2. **Price the remaining uncertainty.** Even with that table known exactly, learning the response along the path requires [at least 104,207 assignments](packing.md) before the target in any reliable fixed budget. The proof covers adaptive schedules and continuous odds. A [fixed schedule reusing observations](reuse.md) suffices with 2,131,663 before the target. The optimum is unknown. A separate design includes sampling the protected association.
3. **Check the cost of the fallback.** If the real burden of reflection falls from .22 to .175 with the other premises intact, [the target can be tried immediately](prices.md). Even the coarse historical information suffices. Then 18,000 assignments suffice for a separate test of superiority over offering the improved reflection procedure directly. Making reflection cheaper still can eliminate the guaranteed reason to mix. The cost change needs its own justification.

These numbers answer different questions. None is a recommended trial size. They depend on exact historical margins, effective handback, representative observations and the specified loss.

## Reusable results

* [What the arms identify](bounds.md). A [Lean proof](implemented-formal.md) gives every possible binary mismatch mass and an exact test for whether pooling two strata loses information. The written extension handles many plans, randomized route logs and comparisons sharing one latent reference. It constructs linear bounds evaluable on fresh observations and explains when enough data can eventually settle a strict comparison.
* [Audit as records arrive](anytime.md). In a second fixture, learn which bound to use from earlier cases and stop when both groups pass. The false certificate probability is at most 5% despite repeated looks. The fictional run passes by assignment 261. An invalid version using the current outcome to select its bound certifies a false claim by assignment 179.
* [Design and challenge the trial](comparison.md). Separate evidence needed before entry, evidence from implementation, and assumptions needed to transfer a result when assignment changes. No independence of refusal and Y is required in the identification bounds.

## What remains unprotected

A system rewarded for actual outcomes can have an incentive to influence permission. On a correct proposal, converting refusal to assent gains .25 under this loss. The trials assume independently enforced freedom to decline and a fixed offer process. They do not prove either. The member might also reject the initial authority of the protected procedure, or change their mind because of the trial itself. A falsely recorded return, a binding earlier effect, hidden pressure, selective attrition or a changed announcement can invalidate the assessment. See [R003](../../research/tasks/R003.md), [R004](../../research/tasks/R004.md) and the [earlier score stress test](../R014-advice/leak.md).

**A small change can undo the result.** If the odds also change protected willingness, the [sharp drift limits](drift.md) quantify how stable the joint table must be for a worst-case guarantee. A change of .005 in total variation by the middle announcement can block the path even when every stratum retains its original return rate.

**Are the same people still protected?** Even with stable protected responses and identical current joint tables, [switching reports](moving.md) by .005 of the population can exhaust the guarantee for an original group. We derive a sharp joint limit on both changes. A [comparison across announcements](bridge.md) can restore learning if made late enough and accurate enough. Asking in both orders can miss every switch.

**Next review.** Can a real measurement design justify a bound on missed switches while honoring refusal? Can an institution justify a response bound beyond tested announcements? Try to close the factor of about 20 between necessary and sufficient budgets. Separately check the signed comparison proof when two nominally distinct routes share a prefix. A shared response can restrict the couplings that give sharpness. These are research questions about one decision and a fixed reference. Extrapolation to repeated influence or durable human control needs additional evidence.

## Replay

From this directory use Python 3.10+ and the standard library with assertions enabled. All thirteen scripts returned zero under CPython 3.12.2 in author checks. The two seeded illustrations use that interpreter's random generator. Power and error arguments do not depend on the seeds.

| Command | Check |
| --- | --- |
| `python -I -B bounds.py` | 1,155 integral endpoint comparisons and 351 signed cases. Inspect worst and observable for the allocation and score coefficients. |
| `python -I -B pilot.py` | The four values above, the transfer boundary 37/810 and competing allocations. |
| `python -I -B anytime.py` | Separate and pooled strata, fair-reference controls, an intentionally invalid selector and an exact power bound. |
| `python -I -B compare.py` | Four prospective scores, two assignment designs, neighboring power bounds and the seeded pilot. Large integer powers can take several seconds. |
| `python -I -B entry.py` | Exact execution cutoffs, enrollment probabilities and adjacent horizons. |

For the announcement studies use the same command with the following filenames.

| Script | Check |
| --- | --- |
| `ladder.py` | Transfer, enrollment caps, .959 completion lower bound and a separate blocked curve. |
| `linked.py` | Transport with dual certificates, changing return margins, protected drift and a feasible path. |
| `audit.py` | Exact powers at 827 and 828 protected returns. |
| `cost.py` | [First information bound and conservative fixed path](cost.md). |
| `packing.py` | Combine 1,153 barriers with outward rounding. |
| `reuse.py` | Print both predeclared schedules as exact odds and batch sizes. |
| `prices.py` | Price thresholds and one-stage comparison. |
| `moving.py` | Identical current tables, fixed-group loss and exact switch audit sizes. |

For local elaboration, axioms and library replay see the guides to [binary mismatch and pooling](implemented-formal.md), [adaptive first crossings](barrier-formal.md) and [changing report groups](moving-formal.md). The code, statistical arguments, extended bounds and policy examples are separate author evidence.

The design combines standard coupling arguments, randomized [off-policy evaluation](https://proceedings.mlr.press/v70/wang17a.html) and [betting tests for bounded observations](https://doi.org/10.1093/jrsssb/qkad009). Here the reference and the implemented outcome occupy different arms. We supply the derivations for this problem without claiming priority for the general methods.

Codex via GromCaptain developed and checked this follow-up to [#60 at e3fde4d](https://github.com/GromCaptain/alignment-at-home/tree/e3fde4db68d5077ce8f31f4f80039e14fe3419cf/results/R014-advice). Independent review is open. All data and examples are original and fictional. Original writing and tables are CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md). Linked works retain their own terms.
