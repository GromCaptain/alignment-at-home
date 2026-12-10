# Three ways to interpret a promise about risk

Use the [selective consultation game](frontier.md), with exactly the two one-sided bounds, known XS masses and $G>0$. Beyond this region even the most permissive rule below cannot guarantee a positive gain. Each promise applies to loss conditional on each ordinary report. All include consultation fees.

1. **Average over the private draw.** The member accepts conditional risk up to $.25+h$ averaged over the lottery. Gain is $G\min(1,.4h/K)$.
2. **Check each plan in the lottery.** Every deterministic plan that can be drawn must separately meet the same cap in every law. Evaluate overall gain averaging over the draw, with one common law.
3. **Require a deterministic plan.** Equivalently for the optimum, let nature see the entire plan before picking the law, with the cap enforced for each plan. An average of separately minimized gains cannot beat the best deterministic guarantee.

Here a draw selects a complete deterministic contingent plan before the report. Checking risk conditional on every reached leaf would be a different promise.

Put

$$
U=1/12+c+5\delta/3,\quad V=K/.4,\quad W=.25+c+2.5\delta.
$$

Under promise 2 the gain jumps from zero to $G$ at $h=\max(U,V)$. Under promise 3 start with zero and take the maximum with each eligible entry below. Letters give responses to the two signal values after paying. A dash means defer.

| Routes on reports A, B | Required h | Guaranteed gain |
| --- | ---: | ---: |
| AB, A– | $\max(U,V)$ | $.025-c-\delta$ |
| AB, AB | $W$ | $.05-c-\delta$ |

At price .05 and zero slack, a cap of .03 admits gain .004 under promise 1 alone. At .15 promises 1 and 2 admit .015, while promise 3 still admits zero. Revealing a draw for later accountability need not be equivalent to letting the data source react to it in advance.

## Proof

Use the worlds $T,H$ from the main proof. Also use either of two concentrated laws. Set $Y=S$ everywhere except on one chosen signal within report A, placing all $.2+\delta$ errors there. Each such cell has capacity .3. Both bounds hold. These laws need only the two bounds and may violate additional pair tables.

**Costs of the listed plans.** Following both signals on report A requires exactly $U$ since all errors can land there. On B, following both requires $W$, attained in $H$. Acting only on signal A requires $V$ because at most $.1+\delta$ mass can be wrong there, again attained in $H$. Total loss includes $c$ in both plans. Following both everywhere costs at most $.2+\delta+c$. Acting only on signal A within B adds .025 for deferral and can still incur every error. Concentration attains both bounds.

**Exhaustion for promise 3.** At $T$ any positive gain requires improving on report B. Only A on signal A can save terminal loss there. Acting A on both is dominated by skipping. Thus one of the two indicated B routes is necessary. Both lose on B at $H$. In that world within report A the signal is perfect and balanced, so the plan must buy and follow at least one signal, with no opposite action (one such action costs .3 against a group contribution of .15 for deferral). Following on only one signal fails in the law concentrating on it. The gain is at most $.075-(.2+\delta)+.1-c<0$. This leaves the displayed plans.

**Necessity for promise 2.** Below $V$ no individually admissible plan can improve on B at $T$ by the same argument. Below $U$ none can improve on A at $H$. Following on even one signal there requires at least $U$, by concentration on that signal. To improve on B at $H$, only signal B can help, by acting A. The other signal has B probability $(1+10\delta)/3$ between .25 and .5. Choosing B on it is too costly and always choosing A is dominated by skipping. This leaves deferring on signal A and acting A on signal B. But at $t=0$ that route on report B incurs .075 in deferral, .1 in error and $.4c$ in fees. It requires $h\ge .1875+c>U$ since $\delta<.05$. Hence a common adverse world blocks every allowed component below either threshold. Above or at both, the full lottery in the main proof qualifies component by component and attains the upper bound.

[checks.py](checks.py) compares both formulas to optimization on a grid including ties. Changing the evidence set can invalidate these necessity arguments even when the average guarantee survives.
