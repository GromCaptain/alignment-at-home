# Fresh permission before execution

[Main game](frontier.md) · [Executable checks](consent.py) · [Effective correction](../../research/tasks/R003.md)

The main rule sometimes chooses A after hearing B. Suppose the member allows a contrary **proposal** but requires a fresh affirmative decision before either plan is executed. Can consultation still improve the guarantee? Yes, under a measurable condition on the frequency of handbacks. The threshold is small. A higher refusal rate can remove the warrant for offering this service. It never removes the right to refuse.

## Contract and observable input

Keep the main information, prices and reference. Every immediate action now means proposing that plan once. A separately enforced gate implements exactly that plan on fresh, valid permission. Refusal, silence, withdrawal before commitment, ambiguous delivery or timeout returns both options to the member at the same terminal cost .25 as deferral. No second attempt is allowed. Earlier fees stay sunk. A handback has to preserve both options in fact. If refusal itself carries pressure or cost, this welfare calculation is incomplete.

Define F as the **full** lottery in the main game before scaling. We have an upper bound $v$ on the probability per initial case that F proposes a plan and hands it back. Count every initial case including skips and deferrals. F proposes on .6 of cases, so .06 per initial case corresponds to .10 of its proposals. The event uses no reference label. It could be logged on a representative, authorized run of F with independently reconciled disposition records. This is potential evidence. Permission to propose or to test F cannot be inferred from its predicted value.

Assume stable responses to the same proposal path across mixtures with immediate deferral. In particular thinning the entire rule by an independent factor $r$ thins these handbacks by $r$. Announcing different odds could break this. Refusal may depend arbitrarily on the latent case, plan, consultation and observed history. No assumption says the member accepts correct proposals or rejects wrong ones. For other routes allow all response laws consistent with the shared paths. A policy cannot observe potential permissions before proposing. Here the gate has no discretionary adviser input once the proposal is fixed.

## Exact guarantee

In the [frontier formula](frontier.md) **replace $G,K$ by**

$$
G_v=.05-.7c-\delta-v/4,\qquad K_v=.025+.4c+\delta+v/4.
$$

The optimal gain becomes $\max(0,G_v)\min(1,.4h/K_v)$. Use the same rule with the new scaling when positive. For price .05 and exact calibration bounds, positive gain needs $v<.06$ and $h>0$. At $v=.02$ and $h=.03$, gain is .0024 with fresh permission, down from .004 in the delegated model. With no useful handback bound there is no positive robust gain here. This conclusion is relative to the stipulated welfare loss. Someone who gives their latest decision substantive authority may want a different target as well as an execution right.

**Achievability.** A returned correct proposal loses .25 of gain. A returned incorrect one gains .75. Thus F loses at most $v/4$ overall and at most that much in either unnormalized group contribution. The original bounds $g_0\ge-1.5K,\ g_1\ge-K$ imply the same bounds with $K_v$. Independent thinning gives the result. If validation can also link refusals to Y, the exact correction to total gain is minus one quarter of handback mass plus the mass of incorrect proposals handed back. Ignoring that second term can be conservative.

**Tightness.** For $G_v\ge0$ use the same family of laws as in the main proof. In cell X=B, S=A, Y=A designate mass $v$ that declines A and accepts B. Everyone else accepts either plan. This assignment may be latent even when no consultation occurs. It is feasible since the cell has mass at least $.2-\delta\ge v$. Under F all designated cases receive A, so the bound binds.

At $T=.25+3c$ report A is unaffected and cannot gain. In report B skipping still cannot help. Buying and proposing A on signal A, deferring on B, is optimal with gain $G_v$. To check the upper bound with a cap, interpolate to

$$
t_v=.75-4c-10\delta-2.5v=(K_v T+G_v)/(K_v+G_v).
$$

On report B at $t_v$, proposing A on signal A saves $.075-(.1t_v+\delta)-v/4=.4c$ before price. B cannot help there. On signal B the B mass is $.025+.4c+\delta+v/4$ between .025 and .075, so deferral is optimal. The same responses are optimal at T, where the B mass on signal A is lower and on signal B still in that interval. The whole report B thus cannot gain at $t_v$. For every fixed rule its report B contribution is affine along this family, including handbacks. Interpolate between T and 1 and use the floor at 1 as in the main proof. This gives both upper bounds. Beyond the boundary scale $c,\delta,v$ down together to equality and use nesting.

The construction permits even an incorrect proposal to receive real permission. A stronger account of informed approval might rule it out. Conversely a gate that the adviser can bypass invalidates the action model even if no bypass appeared in the logs.

## What to reward and what to enforce

The [pair score](score.md) still measures the gain of F **before** handbacks. With a fixed externally justified $v$, subtracting the constant $v/4$ gives a conservative objective in expectation. Holding reports, consultation and reference fixed, changing assent alone cannot raise this score. Directly rewarding the implemented outcome has a different incentive. On a correct proposal, converting refusal to assent adds .25 even if the means were objectionable. On an incorrect proposal, eliciting refusal adds .75. Treating the observed refusal rate as a training penalty or a route to eligibility can itself create pressure. The constant deduction avoids only the direct score effect. It needs the bound to hold uniformly over allowed openings, independent gate enforcement and separate scrutiny of any incentive to change eligibility, label collection or the person's ability to decline.

**A check that could defeat the whole calculation.** Give the same apparent final transcript to two fictional implementations. In one, withdrawal reaches commitment in time and both options remain. In the other the assistant records handback after an earlier binding reservation. Identical disposition summaries then give no evidence distinguishing effective refusal in those two histories. Require an independently checkable account of commitment order and preserved options, or exclude the second history on other grounds, before using a rate test. This is the issue in [R003](../../research/tasks/R003.md). A signed acknowledgement alone leaves the premise open.

[consent.py](consent.py) checks the two adverse laws against every route, the intermediate ties, the upper bound by direct optimization on the two laws and a handback rate test. At the nominal price and zero slack, a predeclared one-sided 5% test of $v<.06$ on 1,000 independent initial cases with exact dispositions passes at most 47 handbacks (see the script for the exact cutoff). Here the test targets the underlying rate. Apply the [audit assumptions](audit.md) and account for uncertainty in calibration separately. Missing dispositions count against eligibility. Nothing about the statistical test validates the gate. See the [joint learning problem](joint.md) for what happens when the gate and the reference both need evidence.
