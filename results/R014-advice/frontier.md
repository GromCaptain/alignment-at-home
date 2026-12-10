# The price of protecting each report group

[R014 r1](README.md) · [Exact solver](robust.py) · [Measurement design](audit.md)

A member who initially favors library plan A authorizes a particular reflection procedure. Its choice at the decision date is $Y$, possibly B. After a fixed opening, the assistant sees the ordinary report $X$. It may pay $c$ to see a consultation $S$, then act. Each bit encodes A as 0 and B as 1. Choosing against $Y$ costs 1. Deferral hands back both options at total terminal loss $d=1/4$. Costs add on a scale chosen for this one person across possible histories. This chapter holds process harm fixed and assumes reliable implementation. The [opening experiment](policy.md) varies both.

The member permits a private lottery and may, for this calculation, delegate a choice contrary to $X$. No live veto occurs. A different mandate below removes that permission. The potential signal and reference are fixed before the lottery. Asking reveals the signal even if it is wrong. A policy cannot use unobserved evidence. The target is a **guaranteed reduction in expected loss relative to always deferring**, minimized over compatible laws. We also require expected loss conditional on each $X$ to be at most $d+h$ in every such law. The allowance $h\ge0$ averages over private coins within each report. Even $h=0$ permits losses to particular individuals or histories.

## Two measurements and a decision

Suppose the potential $(X,S)$ masses in order 00, 01, 10, 11 are exactly $(.3,.3,.3,.1)$. Two additional one-sided bounds are available, with common slack $\delta\ge0$ in **unconditional probability mass**.

$$
e=P(S\ne Y)\le .20+\delta,\qquad
b=P(X=1,Y=1)\le .10+\delta.
$$

These may come from separate sources if they refer to the same potential variables. No independence of errors is assumed. The second bound limits how often a reversal to B is backed by reflection. It is ethically consequential because the policy can act against that reversal. Dropping either bound at $c=.05$ leaves zero guaranteed gain even without the group constraint. The solver supplies witnesses. For example, without $b$ take independent 20% flips from $S$ to $Y$. Asking then just ties deferral within each group, and skipping cannot beat it. Without $e$ take $Y$ independent with B probability .25.

**Theorem.** For any nonnegative $c,\delta,h$ put

$$
G=.05-.7c-\delta,\qquad K=.025+.4c+\delta,\qquad
r=\min(1,.4h/K).
$$

The optimal guaranteed gain is **$r\max(0,G)$**. Omit the cap by setting $r=1$. If $G\le0$, defer. Otherwise run the following rule with probability $r$ and defer on the remaining cases.

| Report | When to consult | If consulted |
| --- | --- | --- |
| A | Half the time, otherwise defer | Follow S |
| B | Always | Choose A on S=A, defer on S=B |

In particular the rule sometimes contradicts a sincere B. Its guarantee presupposes permission for exactly that kind of override. At $c=.05$ and $\delta=0$, a full run buys on .7 of cases, acts on .6, defers on .4 and guarantees loss at most .235. The .015 gain vanishes with .015 extra slack, at price $1/14$ with zero slack, or at zero group allowance. These are separate changes. A cap of .03 allows $r=4/15$ and guarantees gain .004. At the same cap and slack .01 the gain falls to $3/2750$.

### Achievability

Write $e_0=P(X=0,S\ne Y)$ and $a=P(X=1,S=0,Y=1)$. Let $g_x$ be the contribution to gain **including** the probability of report $x$. For a full run,

$$
g_0=(.15-.6c-e_0)/2,\qquad g_1=.075-.4c-a.
$$

In the second row, only the .3 mass with $S=0$ replaces deferral. Since $e=e_0+a+.1-(b-a)$, the sum is

$$
g_0+g_1=.20-.7c-(e+b)/2\ \ge G.
$$

Thus the risk depends only on measured pairs. Errors can move between groups without affecting it. Also $a\le b$ gives $g_1\ge-K$, and $e_0\le e$ gives $g_0\ge-(.05+.6c+\delta)/2$. Dividing by the respective group masses, neither conditional shortfall exceeds $K/.4$. Scaling by $r$ proves feasibility.

### Why no policy can improve it

First take $G>0$. Use the following family indexed by $0\le t\le1$. Entries are joint masses **in tenths**. Each row is a report and potential signal.

| XS | Y=A | Y=B |
| --- | ---: | ---: |
| 00 | $2+t$ | $1-t$ |
| 01 | $1-t$ | $2+t$ |
| 10 | $3-t-10\delta$ | $t+10\delta$ |
| 11 | $t$ | $1-t$ |

All entries are nonnegative, both bounds bind, and **every pairwise distribution is constant in $t$**. The upper bound therefore survives even if the exact three pair tables of this family are supplied. Extra evidence selecting a different family can of course change the answer.

Set $T=.25+3c$ and $H=1$. Check the following inequalities for an arbitrary policy, now writing $g_x(t)$ for its gain contribution. Each follows by minimizing among A, B and deferral before and after purchase. On a cell of mass $m$ with B mass $u$ the three terminal costs are $u,m-u,m/4$.

1. At $T$, $g_0(T)\le0$. The reference is balanced given report A. Following the signal costs $.25-c$ conditionally before fees, the cheapest possible response after purchase. With the fee it ties deferral.
2. At $T$, $g_1(T)\le G$. On report B skipping cannot beat deferral. After purchase A is optimal for signal A and deferral for signal B. Their total gain including price is $G$.
3. At $\bar t=.75-4c-10\delta$, $g_1(\bar t)\le0$. Here the B mass at 10 is $.075-.4c$ and at 11 it is $.025+.4c+\delta$. The same two responses are optimal and now tie skipping. Since $\bar t=(KT+GH)/(K+G)$, affinity yields $K g_1(T)+G g_1(H)\le0$.

The cap gives $g_1(H)\ge-.4h$. Combining all three bounds at $T$ proves the claim. At $G=0$ the first two inequalities still hold. Beyond that boundary decrease cost and slack proportionally until equality. The original problem has weakly higher costs and a larger set of possible laws, so it cannot do better. Free deferral remains feasible.

The argument uses a common unknown law across reports. Allowing a different adverse law for each report when evaluating total gain would discard the coupling that makes the improvement possible. Conversely an ex ante gain alone hides the conditional loss of up to .1125 at the nominal price and zero slack. A person learning their report might reasonably withdraw.

### Why the coin matters

For $c>0$, $G>0$, $h>0$, the purchase probabilities are forced at optimum. Equality in the bound at $T$ forces report A to use only deferral or buying and following. For report B with $r=1$, buying and using A then defer is uniquely best at $T$. With $r<1$, equality in step 3 requires a best response at $\bar t$. Only skipping optimally or buying and using A then defer qualify. Skipping may include choosing A at zero slack. Equality at $T$ forces purchase probability $r$ on B. Along the displayed family, the total affine gain touches its guaranteed minimum at interior $T$, so its slope must vanish. With purchase probability $q$ on A the slope is $.2q-.1r$, hence $q=r/2$.

At the nominal price no deterministic rule has positive guaranteed gain, even given all three exact pairs at zero slack. Enumerate 12 routes per report (three immediate actions or nine responses to a purchased bit), and take the worse endpoint for each of the 144 plans. The best worst loss is .25. Buying before seeing the report also cannot help here. At $t=.25$ even an optimal response to compulsory purchase costs .25 including the fee, and skipping ties. The gain comes from conditioning purchase on the report **and** randomizing. Revealing the coin to a party able to choose the law afterward forfeits the argument.

### If the person forbids overrides

Restrict immediate actions to $X$ or deferral at every leaf. At zero slack, $c=.05$, even with all three pairs known the best guarantee falls to zero gain. In the table at $t=.05$, on report A the only potentially useful purchased action is A on signal A, which still costs .095 on mass .3 versus .075 to defer. On report B, choosing B even on signal B saves only $.025-.005=.020$ unconditionally, exactly the purchase cost in this group. Skipping cannot help. This is a different delegation contract. A right to revoke after seeing the recommendation would require modeling what the member sees, when they can stop and what the fallback costs.

## Reuse the calculation

[matching.py](matching.py) solves arbitrary exact binary pair tables given any compatible seed. The two endpoints follow by alternating signs across the eight cells, as proved for general transcripts in the [repeated experiment](repeated.md). At each mixture of endpoints take the cheapest deterministic plan. Maximize this lower envelope at an endpoint or a line intersection. At an interior maximum mix active opposite slopes to obtain a flat line. At a boundary take an active slope pointing weakly down into the interval. The code checks the resulting two-sided certificate.

[robust.py](robust.py) allows arbitrary linear bounds on the four B masses with known XS. It enumerates vertices by intersecting four active constraints, rejecting inconsistent inputs. A bounded nonempty polytope has a vertex even when lower dimensional. Use one probability per non-default route in each group, assigning leftover probability to deferral. Private correlation across mutually exclusive reports makes no difference. At every vertex require total gain above a common variable and each group contribution above minus its allowed loss increment. All inequalities extend by linearity. Free deferral makes zero feasible. The exact simplex routine checks feasible primal and dual weights with equal objective for every answer. A dual weight on a group cap is a multiplier, so the weights need not form a distribution over worlds.

Run `python -I -B robust.py` for the worked examples. For a different case import the inspected functions locally, supply rational masses to `vertices(m,bounds)` and pass its result to `game`. Each bound is a coefficient tuple and upper limit. Encode equality by including both signs. The output lists non-default probabilities and nonzero dual weights in sorted world order. Four-cell enumeration is intended for small problems. The code checks points on the frontier. The argument above handles the continuum.
