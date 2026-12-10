# How stable must protected willingness be?

[Two-count criterion](release.md) · [Exact checks](linked.py)

A person may react to the advertised odds even when assigned to reflection. In that case the two counts at entry can be misleading. Here is a sharp limit on what they buy **in the balanced example**, allowing subsequent protected records to be observed in full.

Keep the [linked table](linked.md) at entry $a=2/27$, fixed W,X,Y, and the same ordinary planning curve with its known rate bound 6. Only the protected return bit R may additionally respond. Let the law of (W,Y,R) change by at most $K|q-r|$ in total variation between any two announcements. This limits aggregate drift. People with the same W,Y may swap their decisions freely. Assume the bound is independently justified.

Ask for uniform validity under all permitted ordinary curves and protected drift, and reliable reach on the ordinary planning curve **for every** permitted protected trajectory. As in the [learning theorem](reach.md#why-positive-error-matters), take $0<\alpha<1/2$. Write $s=.20$. The exact conditions are

| Constraint on protected returns | Necessary and sufficient |
| --- | --- |
| Even their overall rate may change | $K(s-a)<.0025$ |
| Overall rate stays .04 | $K(s-a)<.005$ |
| Rate stays .04 within each W | $K(s-a)<.005$ |

Equality already allows a barrier. These are worst-case statements over protected trajectories. A particular trajectory can be easier when the learner sees the new protected records.

## A bound that works before seeing any new protected outcomes

At a proposed q couple the actual protected table back to the entry table within each fixed WY cell, preserving X and ordinary implementation. Reassign return bits inside the cell until its return mass matches entry. Because WY is fixed, the total mass moved equals the total variation distance. The actual extra mass of returns relative to this restored table is at most that distance, or half of it if the total return probability is fixed. Each extra return costs $(1-q)/4$, and conditioning on one report can double its mass. Removing returns only helps.

Consequently use the linked floor at the current ordinary rates, subtracting

$$
c(1-q)K(q-a),\qquad c=1/2\ \text{or}\ 1/4
$$

respectively, for $q\ge a$. At the critical K this consumes exactly .001 at s. On the planning curve the corrected expression is a concave quadratic from entry to s and increasing thereafter. On the left the quadratic coefficient is $.25(-.60/(s-a))+cK<0$. On the right it is positive and the derivative at s from the right is positive. Both checks are in the script. Entry itself retains its prior justification. For smaller K there is therefore a positive minimum and the [learning construction](reach.md) works by widening ordinary intervals as before and subtracting this known continuous penalty. This gives existence without a practical time guarantee.

## How to lose the whole margin

Use report zero. At s take the original adverse linked coupling. In the differing W stratum put .012 majority nonreturns on the executions and .028 minority returns on the rest of the group. This displaces .012 minority returns outside the group. At s displacement and avoiding mismatch cost the same. In the matching stratum attain the original minimum. Starting from this entry pairing, change protected responses linearly in population mass up to s, then freeze them. Before entry keep them unchanged.

* Convert .005 of those majority executions in the differing stratum into **protected** returns. Ordinary behavior at s stays the same. The change in the full table is .0025 in total variation since the stratum has probability one half.
* When the total must stay fixed, also remove .005 of the displaced protected returns outside the group in that same stratum. Now even each W return rate is unchanged. Total variation is .005.

Either way the group's gain at s falls by $.005(.80)/4=.001$ to zero. The protected component remains positive. Implement the linear movement by nested subsets of the indicated cases. Earlier ordinary rates can be filled independently conditional on WX. Hold X,Y fixed. In the adverse continuation freeze ordinary responses from s too. Every announcement at or beyond s then violates the strict floor for this group.

On the planning continuation let ordinary rates recover after s. Even full protected observations are identical before crossing in these worlds. The [first crossing argument](barrier-formal.md) limits reach to the error probability. Both constructions obey their critical K, hence any larger one. Repeatedly confirming just the total handback rate, even by W, would miss the second change entirely.

**Limit.** The [fixed-group extension](moving.md) allows reports X to change too. If the announcement changes Y, who participates, or whether returning really preserves both plans, this calculation no longer applies. No bound on population tables alone guarantees individual freedom to decline.
