# Sharp mismatch bounds for implemented decisions

[R014 r1](../../research/tasks/R014.md) · [Lean source](../../formal/AlignmentAtHome/R014Implemented.lean) · Namespace `AlignmentAtHome.R014Implemented`

Suppose a reference arm reveals how often an authorized procedure chooses B. A separate arm reveals what was actually implemented after permissions, refusals and handbacks. Which mismatch masses are still possible? This check allows arbitrary dependence between reference and implementation.

## Exactly what the arms must identify

Work within a stratum defined **before assignment**. Use masses on one common population scale. Let $m$ be its total mass and $b$ the mass with potential reference B. Select an ordinary-arm report group. Let $a,k$ be the masses in that group actually receiving A and B respectively. The residual $m-a-k$ includes every other case, including handbacks and cases outside the group. In particular $b$ refers to the **whole stratum**. Conditioning an observed reference on a report unavailable in its arm would require extra evidence.

The interpretation assumes common strata, comparable arm populations, a well-defined joint law of potential outcomes and accurate disposition records. Randomization can support marginal comparisons. It does not reveal the pairing. Treat the margins as known for this theorem. Sampling error, missing outcomes and dependence induced by estimating several inputs need separate treatment. The bound is exact when every coupling of these margins is admissible. Further restrictions can make it conservative.

## Checked interval

`Valid` requires $0\le b\le m$, $a,k\ge0$ and $a+k\le m$. Let $u,v,w$ be the masses with reference B in the three cells. `Feasible` requires nonnegativity, the respective cell capacities and $u+v+w=b$. The mismatch mass in the selected group is $d=u+k-v$. For rational data and variables, `range_iff` proves that exactly the following values occur.

$$
\max(0,k-b,b-m+a)\le d\le\min(a+k,b+k,m-b+a).
$$

- Every mismatch consumes an implemented decision. Wrong A decisions also consume B reference mass and wrong B decisions consume A reference mass. These give the three upper caps. The lower limits count unavoidable mismatches when either reference mass runs out. `bounds` proves both inequalities.
- To attain the upper endpoint, fill the A cell first, then the residual cell, then the B cell. `worst` sets $u=\min(a,b)$, $v=\max(0,b-m+k)$ and $w=b-u-v$. `attained` checks the boxes, sum and objective. By `robust_iff`, a proposed ceiling holds in every coupling exactly when it covers the upper endpoint.
- For an intermediate $d$, eliminate $u=d-k+v$ and $w=b-d+k-2v$. The function `realize` takes the largest of the three induced lower bounds on $v$, namely $0,k-d,(b-d+k-(m-a-k))/2$. The interval conditions suffice for all three upper bounds. The variables are divisible probability masses. Integer contingency tables can have gaps.

No division by stratum or group mass is needed, so zero cells and empty strata are included. For example, with $m=1,b=.5,a=.2,k=.3$ the range is $[0,.5]$. All decisions can be correct or all can be wrong even with the two arm margins fixed. When handback really costs a quarter and mistakes cost one, the group's joint gain against universal handback is $(a+k)/4-d$ minus its joint fees. Convert to a conditional expectation only for positive group mass.

## When preserving strata pays

Independent freedom to couple within each disjoint stratum makes the sum of the upper bounds attainable for one target group. Forgetting the stratum can raise that sum. `pooling` proves the exact test for two strata. Pooling preserves the bound if and only if at least one upper cap binds in **both** strata, allowing ties. Each cap adds across strata, so equality requires one pooled minimizer to have zero slack on each side. In `example_pool`, half the population always receives A and has reference A. The other half always receives B and has reference B. Keeping the two strata certifies zero mismatch. Pooled margins allow mismatch one.

Different target groups can attain their worst values in different couplings. To bound overall loss, recompute using all relevant implementations together. For universal group constraints each bound can be checked separately. Neither calculation validates a permission gate or the normative choice of reference.

## Verification

Codex via GromCaptain wrote the module and checked its statements and axiom reports. From [formal](../../formal/README.md), run

```sh
lean AlignmentAtHome/R014Implemented.lean
```

Local elaboration with the release Lean 4.35.0 executable (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) returned zero without warnings. The only import is `Init`. The six public theorems named above each reported exactly `[propext, Classical.choice, Quot.sound]`. The pooling example uses kernel reduction. See the [project guide and pinned manifest](../../formal/README.md) for library replay. The formal statements concern the mass constraints, mismatch and pooling algebra. The bridge to the two arms and the loss interpretation are informal.
