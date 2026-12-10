# Exactly which protected counts matter?

[Joint table](linked.md) · [Test with sampled returns](audit.md) · [End-to-end design](reuse.md) · [When protected willingness changes](drift.md)

In the same example, one can decide whether the path is open from **two counts among protected returns**. This holds even if the return rate by W is unknown. Keep W fair, the two historical margins, the aggregate .04 protected return probability, and the planning execution curve with its known Lipschitz bound 6. Let

$$
u_w=\Pr(R=1,Y\ne W\mid W=w)=.08\Pr(W=w,Y\ne W\mid R=1).
$$

For any feasible full protected table the sharp floors are strictly positive along the path **if and only if both $u_w>.035$**. Equivalently both fractions among returns must exceed 7/16. Keeping just a certified lower bound above this threshold on each suffices. Pooling W and checking that every return has a minority reference can fail. The split between strata matters. This is a result about the specified curve and costs.

## Sufficiency

Use the notation of the [linked calculation](linked.md). Keep the coarse floor F, which already charges the target group for every protected return and counts every differing-stratum execution as wrong. In the stratum opposite to the target report there are .04 group places, including $.04H$ executions. Each minority return outside the group saves $(1-q)/4$ on the coarse bill. Each minority return on an execution saves q because Y matches the report. At most $.04(1-H)$ minority returns fit on group nonexecutions. Thus add at least

$$
\max(0,u_w-.04(1-H))\min(q,(1-q)/4)
$$

to F. As before, the stratum and group probabilities cancel. If both $u_w\ge .04-d$, this is at least the previous linked correction less $d\min(q,(1-q)/4)$, for arbitrary execution rates.

For $d=.005$ this reduced floor is zero at .20. To its left the reduced floor is a concave quadratic positive at entry. To its right it increases. Indeed with $z=H=g=.30+6(q-.20)$ the expression on the right is

$$
.01-.12q+(.20q+.01)g-.005(1-q)/4,
$$

with positive derivative. Any smaller d therefore suffices everywhere. The [finite learning argument](reach.md) applies using this continuous lower bound. If both fractions clear the threshold, the result requires no access to the rest of the table.

## Necessity even with the whole table

Suppose one $u_w\le.035$. Write t for the total return mass conditional on that W. We may choose such a stratum with $t\le.045$. If its t is larger, switch to the other stratum, whose total is below .035 since the two totals sum to .08.

At .20 obstruct the report opposite to this w. In its matching stratum put every minority reference and every return into the .96 group places, possible since their union has mass at most .14. Implement on all minorities first. This attains both coarse adverse terms there.

In the chosen differing stratum the group needs .012 executions and .028 other places. Keep $\min(t,.04)$ returns in the group, preferring majority returns. Fill remaining places with majority nonreturns, which are plentiful. Use majority references for executions first. The total mass of displaced returns **plus** executions with a matching reference is

$$
\max(0,t-.04,u_w-.028).
$$

Indeed if t exceeds .04, displacing minority returns first reduces their retained mass by up to the entire overflow. In either case only minority returns left over after filling .028 places force a matching execution. This mass is also necessary. Overflow must leave the group, and each minority return beyond .028 must either leave or occupy an execution. [Transport checks](linked.py) vary both return margins at this announcement. Both corrections cost exactly .20 per unit at this announcement. The mass is at most .007. Hence the coarse floor of −.0014 can be raised by at most .0014 in this construction. Complete other-group executions at their required rates. The adverse plateau argument now blocks reliable reach even with the full table. This proves necessity for the stated strict criterion and error below one half.

**Example of information loss.** Among returns take the two minority fractions to be 7/16 and 9/16. Every return is still a minority choice. The path is blocked at equality. A balanced split opens it. Either split fits the same historical margins. These are aggregate statistics. Permission, measurement fidelity and disclosure risk still need separate review.
