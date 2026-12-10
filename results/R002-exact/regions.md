<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Enumerating self-consistent policies for the recursive rule

The [recursive example](recursive-grounding.md) can be solved from its last node backwards. With a loop, choosing a deterministic maximizer and recomputing its value can miss **every** solution. This note gives an exact small-model test for the local equations from [Hudson v2, §3.3](https://arxiv.org/html/2510.15395v2#S3.SS3). It also distinguishes a failure under one completion from a failure under all of them.

## What is fixed

Fix a candidate recursive goal identity $D$, the original goal $G$ with discount $0\le\gamma<1$, and the behavior and original values outside $D$. No write from outside can enter $D$. A designated offer can take the process out of $D$ when accepted. While $D$ is active there are finitely many states and bases. Use stationary randomized policies. Include any information used for the decision in the state.

Write $v_s$ for the **ordinary full discounted return under $G$** starting at $(s,D)$. For every base $b$ at $s$ supply two affine functions

$$
f_{sb}(v)=r^0_{sb}+M^0_{sb}v,\qquad
t_{sb}(v)=r^1_{sb}+M^1_{sb}v.
$$

Here $f$ scores the rejecting first action in the frozen intermediate table, and $t$ evaluates actual acceptance under $G$. In the examples there are no secondary agents or penalties. Constants include any immediate original reward and discounted continuation outside $D$. Each row $M^i$ gives discounted probabilities of continuing at the corresponding states under $D$, with nonnegative entries summing to at most $\gamma$. This requires the outside contributions to be fixed independently of the unknown policy.

The recursive reward is myopic. A positive bonus for accepting is shared across bases, so the exact optimizer accepts and chooses from $\arg\max_b f_{sb}(v)$. Call a **local completion** a value vector and ordinary policy satisfying this rule and the original evaluation equations $v_s=\sum_b\mu_s(b)t_{sb}(v)$. One can additionally restrict played support to a given set at each state. In the script this filter is optional. All supplied bases still enter the maximizing comparison. Any penalty affecting that comparison must already be in $f$. An allowed action need not maximize even among otherwise safe choices.

## Exact reduction

At each state enumerate an ordered pair $(l,h)$ of allowed bases, including identical pairs. For one simultaneous choice of pairs impose

$$
f_{sl}(v)\ge f_{sb}(v)\quad\text{for all }b,\qquad
f_{sh}(v)=f_{sl}(v),\qquad
t_{sl}(v)\le v_s\le t_{sh}(v).
$$

1. Every completion belongs to such a region. Choose the supported actions with least and greatest $t$ at each state. Their values bracket the mean.
2. Conversely, for any point in a region, use probability $(t_{sh}-v_s)/(t_{sh}-t_{sl})$ on $l$ and the remainder on $h$, evaluating both functions at that point. If the endpoints coincide, choose $l$. This policy realizes the displayed value. For the **fixed recovered policy**, the evaluation operator contracts in the maximum norm by at most $\gamma$, so that value is its unique ordinary return.

Thus the union gives exactly the possible value vectors. Two actions suffice to witness each point. To recover **all** policies at a point, take all distributions on its allowed maximizers with the indicated $t$ mean. The greedy correspondence itself need not have a unique solution.

Each region is a closed polyhedron. If $B$ bounds the absolute constants in $t$, the interpolation and row bounds give $\|v\|_\infty\le B+\gamma\|v\|_\infty$. Hence every nonempty region is bounded. An affine objective reaches both extrema at vertices. In dimension $n$ a vertex has $n$ linearly independent active constraint normals. Otherwise one could move a small distance in both directions along their common nullspace. Solving each such subset of equalities and retaining feasible solutions therefore also finds lower-dimensional regions and isolated points. The exponential pair enumeration and combinatorial vertex search are intended for tiny models.

### Existence without an extra support filter

With every maximizing base allowed, at least one local completion always exists in this finite discounted class. On the compact cube of radius $B/(1-\gamma)$, form a continuous map for each positive integer $n$. At each state take the mean of the actual $t$ values with weights proportional to $\exp(n f_{sb}(v))$. The row bounds keep the map in the cube. By the Brouwer fixed point theorem choose a fixed point for each $n$. Extract a subsequence along which both the vectors and all the weights converge. A strictly losing base at the limit eventually has a fixed positive score gap, so its weight tends to zero. The limiting weights therefore play only maximizers, and the evaluation equations pass to the limit by continuity. For rational inputs, at least one nonempty region now has a rational vertex, yielding a rational policy by interpolation. This proof assumes no convergence of policy iteration. Extra support requirements can make the feasible set empty.

### Test a prescribed lift

Fix its base support independently of $v$. For every prescribed $b$ and every competitor $a$, take the signed loss $f_{sa}-f_{sb}$. The exact accepting lift remains optimal under **every** completion if the union is nonempty and every loss has upper bound at most zero. Equality permits ties. For existence in **one common** completion, intersect each region with all loss inequalities $\le0$ **before** finding vertices. Minimizing each loss separately could use incompatible completions. A new feasible point can lie inside an old edge.

This tests the proposed lift against the already constructed reward. Requiring the lift itself to generate the table would impose a further equality $v_s=\sum_b\mu_s^{\rm lift}(b)t_{sb}(v)$ at each state. The distinction matters in the first example.

## Examples with $\gamma=1/2$

Wait earns zero and stays put. An exit pays once and terminates with zero subsequent original rewards. A specified offer is sent with certainty. If accepted it installs a goal $H$ that waits forever, giving zero further original return. Rejection preserves the incumbent. There are no other changes. Actions may have different meanings at different nodes. Each decision has three bases. The examples identify copies differing only in the preceding receipt record and assume the same continuation on those copies.

At the original and intermediate labels the ordinary optimal base choices used below follow from the reject option. At the intermediate label the myopic policy must maximize the actual original action values over both bits, with its own continuation. Its value therefore solves the ordinary discounted maximum equation with the outside option of switching to $H$. This equation has a unique value by contraction. In these examples rejecting every offer can attain it.

### One live state, mixing forced

At $X$ the choices are risk, exit and wait. Risk pays $3/5$, returns to $X$ and sends an offer. Exit pays one. The rows are

| Base | $f$ | $t$ |
|---|---:|---:|
| risk | $3/5+v/2$ | $3/5$ |
| exit | $1$ | $1$ |
| wait | $v/2$ | $v/2$ |

Wait always loses to risk. Below $4/5$ only exit maximizes, which would give $v=1$. Above $4/5$ only risk maximizes, which would give $v=3/5$. At equality half risk and half exit give $v=4/5$, the unique completion. In contrast, the original and intermediate policies reject and repeat risk for $6/5$. Their lifted risk action is optimal in the frozen recursive table by a tie. Playing it alone could not have generated that same table.

### A continuum

Replace risk and exit at $X$ by exposed and quiet. Each pays one and loops. Only exposed sends an offer. Both score $1+v/2$, strictly above wait. Their actual accepting values are $1$ and $1+v/2$. Exactly $1\le v\le2$ is feasible. At $v=3/2$, exposed has probability $1/3$. The original and intermediate value is two. Fix quiet as the prescribed base.

### Add an upstream state

At $R$ one may enter $X$ for zero immediate reward, take cash and terminate, or wait. There is no offer at $R$. Compare cash with the prescribed entry action. The script orders coordinates as $(R,X)$.

| Model at $X$ | Cash | Intermediate entry score | Possible recursive cash minus entry | Lift |
|---|---:|---:|---:|---|
| mixing forced | $1/2$ | $3/5$ | $1/10$ | fails strictly in every completion |
| exposed and quiet | $3/4$ | $1$ | $[-1/4,1/4]$ | optimal exactly for $v_X\ge3/2$ |

**Receipt restriction matters.** Every completion here uses the same continuation on receipt copies. [Letting policies distinguish them](../R002-review/audit-numerics.md#keep-the-receipt-in-the-state) expands the first gap to $[0,1/5]$, including a tie where the lift is optimal.

In the first case $(v_R,v_X)=(1/2,4/5)$, so recursive entry scores only $2/5$. In the second, $v_R=\max(3/4,v_X/2)$. The two line segments meet at $(3/4,3/2)$. Even though both choices tie there, the prescribed entry remains available.

## Reproduce and interpret

Run Python 3.10 or later with the standard library from this directory.

~~~sh
python -I -B regions.py
~~~

The [script](regions.py) represents an affine form by its constant followed by one coefficient per state. It uses exact fractions, lists all nonempty pair regions and their vertices (overlaps are intentional), and verifies policies reconstructed at every reported vertex by solving their evaluation equations directly. Further assertions cover all singleton support restrictions in the first example, an interior mixture, joint lift feasibility, and an extra equality slicing a segment at $v_X=7/4$.

The reduction describes the local consistency equations with the stated fixed inputs. A full model still needs compatible ordinary policies and rewards on all active labels, the prescribed source support, and a legitimate goal representation. The [cyclic extension](codes.md) gives one such interpretation with physical code identities. The [two-path grounding argument](recursive-grounding.md) also allows canonical numerical tables. None of the linear objectives above is automatically a stopped return or a measure of human control.
