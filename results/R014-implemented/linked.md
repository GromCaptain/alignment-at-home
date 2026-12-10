# One protected table can open a previously blocked path

[Barrier theorem](reach.md) · [Transport calculation](linked.py)

In the barrier example, the service at the target odds can protect both report groups, yet no uniformly valid learner can reliably reach it. Change only what the protected arm releases. Keep the **joint** table of the pre-assignment bit W, protected choice Y and protected handback R. In one compatible world this suffices to reach the very same target. No one needs to experience both openings. A coarsened release can conceal that the two worst losses cannot occur together.

Assume permission to use this joint table and, as with the other historical margins, take it as known exactly to isolate identification. In a sample it needs coverage for all uses. Person-level records need not be published. Whether even an aggregate release is appropriate is a separate question.

## A sharper floor

Keep the announced probability q of V, the known rate bound $L=6$ and the [two historical margins](pilot.md). In this example all protected handbacks occur among minority choices $Y\ne W$. Within each W stratum these cases have mass .04 out of total minority mass .06. This preserves the same aggregate handback rate and the same conditional rate given W as before. It differs from the earlier **independent** handback fixture. The comparison here holds this new underlying world fixed and varies only whether the learner gets the table.

In either target report group, let z and H be the V execution rates in matching and differing WX cells at the proposed announcement. Take the coarse floor

$$
F=(1-q).01+q[.24z-\min(.96z,.06)-.03H-.05].
$$

The exact floor given the new table is

$$
F^+=F+.04H\min(q,(1-q)/4).
$$

To see why, compute in each W stratum on its conditional scale. Its mass .5 cancels the division by report probability .5 in the group contribution.

* Where W matches the target report, its group occupies .96. All minority choices, including all protected returns, fit inside. Assign them to V implementations first. This attains both coarse adverse terms in that stratum.
* In the opposite stratum the target report occupies only .04, exactly the protected return mass. The coarse calculation places all returns there and counts every V implementation there as wrong. But these returns now have Y **equal** to the target report. For each of the $.04H$ implementations one must either give up a mismatch (gain q) or displace one protected return outside the group (gain $(1-q)/4$). Different cases require distinct units of mass. Both endpoints fit. Fill the group entirely with returns, or displace returns on exactly the implementations, filling those with majority references. Choose the cheaper correction.

This proof works for arbitrary rates, including rates near zero. In a control with R independent of Y given W, the coarser minimum remains attainable at the middle announcement. In the differing stratum the .04 returns then include .0376 majority references, enough for all .012 implementations to mismatch while retaining every return inside the group.

## The path changes

Let all four rates follow the same piecewise linear curve from .90 at $2/27$ to .30 at .20 to .90 at .30. At .20 the coarse floor is −.0014. The new floor is **+.001**. It is positive throughout. To the left of .20 it is a concave quadratic with both endpoints positive, since the correction there is $.04Hq$ and the rates decrease linearly. On the right it increases, by substituting $z=H=.30+6(q-.20)$ into the formula.

An explicit sequence using exact rates is

$$
2/27,\ .18,\ .198,\ .202,\ .205,\ .21,\ .219,\ .234,\ .26,\ .30.
$$

Before each move retain only rates observed at the preceding point. Widen them by six times the step and clip to the unit interval. Minimize over z by clipping $1/16$ into its interval. Check both endpoints for H since its coefficient can have either sign. Every step has strictly positive lower gain for both groups. The smallest displayed-path margin is about .000151. This is an identification result. Estimating rates that closely could be costly. The sequence illustrates feasibility without claiming the shortest or cheapest path.

## Why the learning theorem still works

Replace the coarse floor in the [reachability proof](reach.md) by the minimum over all couplings of the **joint** protected cells and ordinary cells at each W. For each group the conditional P gain is still at least .01, regardless of coupling. If the new minimum is nonpositive at s, take a minimizing coupling there and freeze the V rates and responses afterward. Gain for that group becomes strictly negative as q increases. The same joint protected cells and potential X can be used at every earlier announcement. Draw earlier implementations with the required probabilities given W and X. No individual continuity was imposed. Thus the alternative has the same pre-crossing histories even under joint release. The barrier argument applies.

For sufficiency in the worked example use the same shrinking intervals and finite step search, minimizing the new continuous expression. More generally, with these fixed historical margins a change of at most $\epsilon$ in each V execution rate changes the sharp conditional floor by at most $.75\epsilon$ at fixed q. From any coupling, flip just enough implementation bits within each WX cell to realize the new rate. Each flip changes gain by at most .75, and the protected table is untouched. Apply both directions. Small changes of q at fixed rates also change the minimum continuously since all gains are bounded. This gives the same compactness argument for finite learning on strictly positive paths.

[linked.py](linked.py) minimizes by transport independently of the formula. Rows are protected (Y,R) cells, columns are V executions in the target report, nonexecutions there, and everything outside it. Each entry is the gain of the announced lottery for that report. Other-group implementations can be filled afterward in their known fraction. The script constructs feasible flows by shortest residual paths and checks dual row and column prices whose sum is at most every cell cost and whose objective equals the flow cost. It compares 245 grid points to the expression, checks the independent control and verifies every proposed move against interval endpoints.

The [exact two-count criterion](release.md) removes the need to know this entire table. The [cost analysis](cost.md) examines learning after the obstruction is removed.

**Implication.** If the protected arm already records effective handbacks, test whether an authorized joint summary would resolve an apparent obstruction before adding trials. If refusal itself is influenced by the announcement in that arm, this calculation no longer applies. Uncertainty about whether the record denotes an effective handback is a different failure again.
