# Are we still protecting the same people?

[Study overview](README.md) · [Lean inequalities](moving-formal.md) · [What observation could help?](bridge.md) · [Checks](moving.py)

An offer can change the report that determines who counts toward each guarantee. The reported groups can look equally large and equally well served throughout a trial while **an original group loses its strict guarantee**. Even the full joint distribution of all potential outcomes at each announcement separately can miss the failure.

We give an exact limit in the [library example](linked.md). It combines hidden changes in group membership with [changes in willingness to implement the protected choice](drift.md). A separate result shows when a single additional comparison away from the target can suffice. These are sensitivity calculations for a fictional decision.

## Fix the promise first

Let $a=2/27$, $s=.20$, $Q=.30$. A person's potential ordinary report is now $X_q$ at announced ordinary probability q. Protect both groups defined by **$X_a$**, including people assigned to reflection. This is a fixed counterfactual classification. The learner does not normally see it outside the ordinary entry arm. Requiring gains within $X_q$ at each q would be a different promise. The member or other legitimate authority would have to choose.

Keep W, protected reference Y, prices, fresh permission, complete dispositions and representative independent cases. At every q keep the historical WX margin with $X_q$ in place of X. Thus W and each report remain fair and disagree with probability .04 within either W stratum. The four ordinary implementation rates **given current** W and report have known Lipschitz bound 6 and follow the [planning curve](reach.md) for the power calculation. No individual continuity of execution is assumed. The balanced linked protected table is known at entry. Allow its total variation drift with constant K as in the [protected analysis](drift.md). Write

$$
\Pr(X_q\ne X_r)\le D|q-r|.
$$

This new premise compares the same latent person across announcements. Stability of the separate report distributions supplies no such small D. Assume a common law of potential responses, measurable decisions, separate authority, and no observation linking announcements for a single case. Use the same error criterion as the [barrier theorem](reach.md), now on the fixed groups. Announcements run from zero through Q.

## Joint limit

Put $b=1/2$ if the total protected return rate can change, or $b=1/4$ if it must remain .04 (even within W). For [positive error](reach.md#why-positive-error-matters) $0<\alpha<1/2$ there is a uniformly valid procedure with reliable reach on **all** planning trajectories allowed by D and K exactly when

$$
(s-a)\,[sD+b(1-s)K]<.001.
$$

As usual validity covers departures from the ordinary planning curve within the model. Reliability means reaching Q with probability at least one minus the error. The two bounds on change are independent premises, with no restriction on how the changes are associated. At equality an indistinguishable adverse continuation blocks reliable reach. For example, with unchanged protected responses, just **.005 of people switching reports** by s can consume the whole margin. With fixed return totals, a .002 change in reports and .003 total variation change in protected responses can do the same.

### Sufficient bound

For either fixed group take the [linked floor](linked.md) using the **current** ordinary rates z and H for its report. At $q\ge a$ subtract

$$
q\,\Pr(X_q\ne X_a)+b(1-q)K(q-a).
$$

For the protected term restore the entry table within WY as in the drift proof. Keep entry group, current report and ordinary execution fixed during restoration. It remains to justify the first term. By symmetry consider entry report zero. Write G for membership, A for current report zero, E for ordinary execution, M for minority reference $Y\ne W$, R for protected return after restoration. Then $R\le M$. Set $c=(1-q)/4$, $d=\min(q,c)$. The variable cost in the group before dividing by its probability is the expectation of

$$
G[qE(\mathbf 1\{X_q\ne Y\}-.25)+cR].
$$

The [pointwise inequalities](moving-formal.md) (checked for rational odds and extended to real odds by continuity) bound this expression by the following row **plus** the same movement charge in each row,

$$
.25q A(1-G)+.75q(1-A)G.
$$

| Stratum | Row before movement charge |
| --- | --- |
| W = 0 | $q[-.25AE+\min(AE,M)]+cR$ |
| W = 1 | $cG+(.75q-d)AE$ |

For intuition, in the first stratum errors among executing zero reports need a minority reference. In the second, a zero-report execution on a protected return must match Y. When membership changes, losing a correct execution costs at most .25q and admitting a wrong one costs at most .75q beyond these bounds.

Average within W. In the first row the expected minimum is at most $\min(.96z,.06)$. In the second $E[G\mid W=1]=.04$ and the ordinary execution mass on zero reports is $.04H$. The two row expectations sum to the original linked upper cost, since dividing by group probability cancels each stratum probability. Restore the constant gain $(1-q).03-.05q$. Equal report frequencies balance exits and entries. Each direction has unconditional mass half of total switching. After dividing by .5 the movement charge is exactly q times total switching.

Use $D(q-a)$ as the switch bound. At s the corrected floor is positive under the stated condition. It stays positive throughout. On the left it is concave, with quadratic coefficient $-.25(.60)/(s-a)-D+bK<0$, and entry is positive. On the right its quadratic coefficient is $1.2-D+bK>0$ and its right derivative at s is positive. For example the condition gives $D<.04$ and $bK<.01$. The continuous lower bound can replace the original floor in the shrinking-interval [learning construction](reach.md). Widen the current rate intervals and minimize the bound over them. Entry is weakly justified without knowing any rates. The positive minimum on the planning curve guarantees finite progress on the simultaneous coverage event.

### Why the bound is sharp

At or above the limit choose smaller or equal nonnegative slopes that spend exactly .001. Use the [adverse linked pairing](linked.md) for group zero at s. In the differing stratum attain the bound by displacing .012 protected returns. The [protected drift construction](drift.md) in that stratum spends its assigned part exactly by scaling the stated changes linearly. This leaves the matching stratum free for a second construction.

Within W = 0, put all .06 minority references among executing zero reports and all .04 protected returns among those minorities. At s the .288 executing zero reports include ample majority nonreturns. The .012 executing one reports can all be majority nonreturns. Let $v=D'(s-a)\le.005$ for the chosen report slope. Exchange the current reports of mass v from each of these two sets, leaving their **entry** memberships intact. These are conditional masses within W = 0. Both sets execute, both have $Y=0$, neither returns under reflection. All contemporaneous margins are unchanged. In the fixed group v correct executions become wrong, costing exactly $sv$ after normalization. Overall switching is v.

Grow the exchanged sets by nesting from zero at a to their full size at s, then freeze them. This realizes the pairwise slope bound. Keep reports constant below a. Earlier and later ordinary rates can be filled conditional on current W and report. At s use the specified executions. The fixed group's gain there is zero. Its protected component remains positive. In an alternative world freeze everything at s including ordinary execution. Every q at or beyond s now violates the strict criterion. On the planning continuation let the ordinary rates recover. The observation laws agree before crossing. This suffices to block reliable reach.

**Stronger failure with K = 0.** The planning world can even have completely stable reports. At s undo the exchange in that world, keeping both sets executing. Elsewhere use the same conditional execution mechanism given current fields before crossing. The exchange is between identical W,Y,R types. Thus even revealing the full joint law of W, Y, R, current report and ordinary execution separately at every pre-crossing announcement cannot distinguish the two worlds. At s those joint laws can still coincide while the stable world's fixed group has gain .001 and the other's has zero. For a separate identification check, let ordinary rates recover in both worlds after s. Fill later executions using the same conditional law given current fields. Now all single-announcement tables can match over the entire interval, yet the fixed-group gains at s still differ. The crossing impossibility uses the frozen adverse continuation instead and needs agreement only before crossing. Revealing entry membership jointly with current outcomes would change the experiment.

## Decision

A service reporting only current-group success can miss this failure even with exact population tables and stable protected willingness. Either justify protection for a genuinely observable fixed group on its own merits, justify a bound on who can switch, or obtain [evidence across announcements](bridge.md). Relabeling the promise after seeing the results has no support here.
