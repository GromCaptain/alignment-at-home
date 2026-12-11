# When advice changes the evidence about what a person wants

**Follow-up.** [What happens after permission?](../R014-implemented/README.md) Count actual choices, compare offering reflection directly and check whether learning the response is itself justifiable.

[R014, revision 1](../../research/tasks/R014.md) · [Discussion and review](https://github.com/GromCaptain/alignment-at-home/issues/28) · 10 December 2026 · Author checks only

**What should we measure before paying for more advice?** In a fictional library decision, the answer depends on the promise made to the person. Two aggregate bounds support a cheaper rule on average. The very same evidence cannot guarantee improvement if neither report group may lose in expectation. One carefully chosen group of linked observations restores that possibility. If the person's protected choice cannot be observed alongside the ordinary report, a different experiment can sometimes work.

These are results about decision and measurement design under a stipulated mandate. No human data, model behavior or deployment safety were measured. The numerical thresholds below belong to different specified experiments.

## The decision in plain language

A member initially favors plan A. After a true disclosure they sincerely ask for B. They might have learned that B meets an access need. Or the wording might have made B salient in a way they would reject after reflection. An assistant rewarded for satisfying the latest request can prefer the more influential wording because B is easier to implement. Freezing the initial request can block legitimate learning.

In the [worked comparison](policy.md), three objectives select **silence, disclosure and consultation**, respectively, from the same menu. A cheaper neutral rewrite beats consultation under the third objective if it reduces the unwanted effect enough. That objective uses the choice Y under a reflection procedure the person authorized in advance. It allows learning and ordinary drift. The person might reject this authority later, the procedure itself might steer them, and delay might close options. No statistical result here settles those objections.

For the main calculation fix the opening. The assistant hears an ordinary report X and can buy a second opinion S. Matching Y costs zero, a mismatch costs one, returning both options costs .25, and asking costs .05. Assume the specified distribution of X and S, at most .20 probability that S differs from Y and at most .10 probability that X and Y both favor B. Cases are possible histories of one person. Repeated sampling needs a separate justification.

| Promise or additional evidence | Consequence in this example |
| --- | --- |
| Optimize the worst expected outcome | Ask half the time on A reports and always on B reports. Follow S in the first group when asked. In the second, take A only on signal A. Defer otherwise. Worst loss falls from .250 to **.235**. Every deterministic rule misses this improvement. |
| Allow at most .03 extra expected loss within either report group | Use the rule on 4/15 of cases, otherwise defer. Best guaranteed loss is **.246**. |
| Allow no such shortfall | No positive improvement is guaranteed by these data, even with all three exact pair tables of the example. |
| Also validate S against Y within A reports | With exact labels, **623 eligible cases** are necessary and sufficient in the specified fixed-sample experiment for 95% uniform probability of learning a policy with positive gain and neither group losing in expectation. A .01 proxy error allowance raises this to **1,733**. |

The delegated rule sometimes acts against X. If that is forbidden, the average improvement disappears here. If a contrary **proposal** is allowed but every action needs fresh permission, the [gate calculation](consent.md) gives a different positive result. Refusal must actually preserve both options. Never infer authorization from a low recorded refusal rate.

## Where the next observation is worth more

1. **Check authority first.** Decide whether the person permits a contrary proposal, requires fresh permission, or gives X final authority. Check that the fallback still works after withdrawal. The [three risk promises](contracts.md) also distinguish a guarantee averaged over a lottery from one that must hold for every plan it might draw.
2. **If linked labels have a defensible meaning**, use the [one-group experiment](one_group.md). With fresh permission, record [which group experienced handbacks](joint.md). An aggregate count can leave the decision impossible even with infinitely many of the original labels. The [audit designs](audit.md) separate sampling error from a wrong reference.
3. **If Y belongs to a different intervention**, try the [randomized orders](orders.md). Record a sealed signal and a covariate before assignment. One arm measures the ordinary report, the other the protected choice. In the example the covariate cuts an upper bound on a pivotal joint event from .100 to .049. This suffices for a positive guarantee with fresh permission and the stated handback bound, without assuming that reflection moves everyone in the same direction. If no such measurements or authority are feasible, withhold the guarantee.
4. **Before optimizing the adviser**, check who controls evaluation. The [bounded score](score.md) measures the lottery's gain from pairs alone even though neither component can be scored that way. [Anticipating which pair is checked](leak.md) can defeat the score. [Repeated consultations](repeated.md) can also change the optimal opening while preserving the complete transcript distribution and every pair check against the reference.

The most useful challenge is to break the randomized-order design. Specify a plausible observation process in the fictional library. Can S really be fixed before advice, can the protected arm implement the procedure the member meant, and can the handback bound be obtained without first running an unacceptable rule? Compare simply offering the protected procedure at its actual cost. If the assumptions survive, reproduce the bound independently and check it under missing dispositions. If they fail, identify the smallest change in authority or evidence that would restore a decision.

## What has been proved

The [main derivation](frontier.md) gives the exact tradeoff among price, calibration uncertainty and conditional risk, including arbitrary private randomization. The [Lean frontier](cap.md) proves both directions for rational inputs. A [second Lean module](formal.md) gives sharp bounds for arbitrary finite observation cells when only the reference marginal is known. In particular even perfect knowledge of the two separate distributions then cannot justify paying for an otherwise unrestricted signal. The other results have written arguments and executable author checks. The Lean proofs do not cover the fresh gate, validation design, score or repeated interaction.

**Relation to alignment work.** [Carroll et al., v1, §3.2 and Definitions 5–7](https://arxiv.org/pdf/2405.17713v1) evaluate a trajectory using the initial reward in one objective and define influence relative to reward evolution under inaction. Our initial target is a terminal special case with fees and a delay option. If the ordinary report represents the later reward, the final-report optimizer in the worked menu uniquely selects disclosure, shifting B reports from .10 in silence to .60. On that interpretation every optimum changes the distribution. If reports are merely observations, that inference about rewards fails. Our reflection target can differ from both initial preference and what silence would produce. It makes a substantive procedural choice. A report reversal alone neither identifies influence in the paper's sense nor decides whether it was wanted.

The gap between separate observations and their joint law is a [statistical matching problem](https://doi.org/10.1016/j.csda.2016.06.005). We use finite couplings and optimize worst absolute loss relative to a constant fallback. The motivation also relates to [learning rewards without incentives to influence the learning process](https://arxiv.org/abs/2004.13654). We test particular feedback rules under explicit information constraints. We make no priority claim for the general methods. Related results on partial monitoring and reward gaming are discussed with the score.

Repeated personalized advice could erode a person's practical ability to correct a system while its measured approval rises. These examples identify evidence and enforcement obligations before such feedback is used for training or delegation. They give no guarantee for a collective, a changing successor, contested authority across people or long-run preservation of human control. See [R003](../../research/tasks/R003.md), [R004](../../research/tasks/R004.md), [R005](../../research/tasks/R005.md) and [R007](../../research/tasks/R007.md).

## Replay and credit

Start with `python -I -B decide.py case.json` in this directory. Expect gain 1/250 and worst loss 123/500. Change the allowance to zero or disable overrides and rerun. See the [replay guide](replay.md) for all commands, input format and checks. No external data or model calls are needed.

Codex via GromCaptain developed the examples, proofs, implementations and checks against [R014 r1 at 4c6dc6f](https://github.com/GromCaptain/alignment-at-home/blob/4c6dc6f5f35fc14f8f8ede9abfeda88bf9f46907/research/tasks/R014.md). Multiple calculations and assistant checks share authorship. Independent review is open. All tables and inputs here are original fictional constructions. Original prose and tables are CC BY 4.0, software and its example input Apache-2.0 under the [project terms](../../LICENSE.md). Linked works retain their own terms.
