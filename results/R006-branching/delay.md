# How delay scales when successors create more successors

[Contract](README.md) · [Code](delay.py) · [Finite timing graphs](../R006-intent/timed.md)

Closing permission at the next opportunity has different consequences in a serial pipeline and a branching process. With unlimited delegation depth, even a **finite** delay can have an exponential price. Here is a test using only a finite rule list. It counts from an observed request R, including the work done while waiting for registration I.

## What one round means

Start with a specified list of occurrences at R. Allow at most D rounds until I. In a round each occurrence can wait or take one open step. New children first become available in the next round, including at the boundary with closed operation. Assign every open step its own nonnegative integer weight for effects during the delay. After I allow arbitrary finite closed prefixes as in the [main solver](solver.md). Count all effects from R onwards. Assume every combination of choices and the full delay are possible. There is no limit on parallelism besides the existing occurrences.

For an upper bound it suffices to embed every real pre-registration history after R in that many layers, with the modeled weights covering all effects and a valid closed continuation. In particular a bound on sequential depth along each lineage can suffice even with asynchronous siblings. A bound on elapsed seconds alone supplies no bound on these rounds. Establish a minimum spacing, a finite work quota, or another independent reason. Include work already admitted at R in the initial state. The [finite timing model](../R006-intent/timed.md) addresses more general timing constraints on a fixed episode.

Let q(x) be the supremum of closed weight starting from one x. It may be infinite. Compute it with no open moves and immediate registration in the main solver. Define

$$V_0(x)=q(x),\qquad
V_{d+1}(x)=\max\left(V_d(x),\max_{x\to Y}\left[w(x\to Y)+\sum_{y\in Y} V_d(y)\right]\right).$$

Count repetitions in Y. Ignore an empty inner maximum. By independence each child can realize its own optimum or arbitrarily high score if unbounded. Waiting aligns shorter histories. Induction therefore gives the exact answer by adding $V_D$ over the initial list. Earlier registration can be simulated by waiting out unused rounds **before** the switch and then taking the same closed continuation. This uses the absence of other time restrictions.

If the starting list at R is itself unknown because arbitrary open work could precede R, run the main solver once more. Use those earlier rules as open rules with no weight. Replace the closed behavior of x by a single terminal reward $V_D(x)$, or a repeatable unit gain for infinity. The first switch in this auxiliary problem means R. Independent optimal continuations can share the second switch I by the same waiting argument. This is exact under the stated freedom. For example, an open worker b can retain itself and create a each round, where only a can earn one once after I. From one b at R the answer is D. From one b at launch with no bound on the prefix to R, even D=0 has no finite guarantee.

## How long is too long?

For budget K clip every value to K+1, including infinity. Clipping commutes with the recurrence because all terms are nonnegative. Starting at d=0, stop at the first violating sum or an unchanged vector. In the latter case the budget holds forever. With n types at most n(K+1) strict vector changes are possible. This is pseudo-polynomial. Returning zero means **even immediate registration can fail**.

With at most one child per open move we can instead use binary lifting. Add a dummy zero terminal. Each rule is an arc to its child or the dummy with length equal to its reward. Every type and the dummy have zero-length wait loops. Keep maximum lengths for parallel arcs. Squaring a table maximizes summed lengths over intermediate types, retaining missing arcs as absent and clipping finite sums. Thus powers give optimal lengths for $2^j$ rounds. Apply a power by maximizing length plus the terminal vector entry. Powers increase until fixed by waiting and bounded integer values. More precisely each individual source-to-target column is an iteration starting with just that target reachable at length zero. It stabilizes after at most $(n+1)(K+2)$ changes, counting first reachability. Once a power violates the budget, try smaller powers in descending order, accepting exactly the jumps that remain safe. Monotonicity gives the last safe delay. This takes polynomial work in input bit length, including for large binary budgets.

## What the delay curve can look like

Classify a single starting type. The sum for a fixed finite list has the fastest class present. Draw an edge from each open source to every possible child. A type is productive if it reaches positive q or a source with a positive open reward, allowing a path of length zero. Follow such a path and leave siblings idle. Conversely any positive contribution witnesses such a path.

1. If infinite q is reachable, the value becomes infinite at exactly the shortest distance to such a type. With finite fanout and finitely many rules, a fixed finite number of rounds cannot otherwise give infinity.
2. With no productivity the entire curve is zero, even if the worker count explodes.
3. Otherwise process strongly connected components from descendants back to ancestors. Every member can reach any other member in a bounded number of steps. A reachable exponential component makes its ancestors exponential. A productive component where one rule has **two children in that same component**, including repeated types, is exponential. Send both back to the source along fixed paths and wait to align them. In a bounded number of rounds each copy makes two copies. Reserve a constant number of final rounds to obtain positive weight from each. Bounded fanout and finite rewards give the exponential upper bound. Here exponential means $2^{\Theta(D)}$, without specifying a base.
4. All other productive components have growth $\Theta((1+D)^k)$ as D grows. Start their integer degree k at zero. Inspect each rule in the component. Ignore children inside it temporarily. The side contribution has degree s equal to the largest degree among productive outside children and zero for any positive immediate reward (take the maximum of available terms). If there is no such term skip this rule. Raise k to at least s for a rule leaving no internal child, or **s+1** for a rule retaining one internal child. Take the maximum across rules.

To prove the last step, the internal lineage is a single path. It can leave the component just once. At most D internal transitions each add their side contributions, bounded inductively using D as the remaining horizon. A final q contributes at most a constant. This gives the stated upper order. For an exit rule the lower order follows by reaching it in constant time and giving the outside children the remaining rounds. For a retaining rule, follow its internal child back to the source by a fixed path and repeat for half the rounds. This yields order D contributions with at least half the horizon left for each independent side branch. They achieve the extra degree together. Productivity supplies the constant lower bound when k=0. In that case the nondecreasing integer curve eventually stabilizes.

This classification concerns worst feasible histories, with no fairness, expected branching rate or stability claim. The code uses simple reachability closure. The component calculation has polynomial cost even if a particular delay value is huge.

## A reproducible family

Only a has a terminal closed unit reward among the five displayed types. During the delay every move is free of immediate effects. Allow b to retain itself and create a, c to retain itself and create b, and d to retain itself and create c. Type e can double itself or become a. Each column starts with just one occurrence of that type at R.

| D | a | b | c | d | e |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 0 | 0 | 0 | 0 |
| 1 | 1 | 1 | 0 | 0 | 1 |
| 3 | 1 | 3 | 3 | 1 | 4 |
| 10 | 1 | 10 | 45 | 120 | 512 |
| 30 | 1 | 30 | 435 | 4,060 | 536,870,912 |

The first four entries are binomial coefficients of orders zero through three by the recurrence. The last is $2^{D-1}$ for positive D. For a budget of 100 the first unsafe delays of b, c, d and e are respectively 101, 15, 10 and 8. Faster propagation is valuable even if the final closed rule is unchanged. Limiting duplication can change the entire growth class.

## Replay

Run `python -I delay.py` with the trusted sibling solver. Functions take reusable lists, string types, rules of the form (source, nonnegative integer weight, child list), and one base entry per type. The helpers assume well-formed input. Use `tail(types, after)` for the base dictionary, `step` for one round, `growth` for classification (−1 denotes identically zero), `first_bad` or `unary_first_bad` for the budget test (None means safe forever). In contrast `arbitrary_start(initial, past, at_request)` takes unweighted earlier rules as in the main solver and returns a maximum (None means unbounded).

Author checks compare 900 short horizons with direct joint schedule enumeration and 1,200 unary budget results between the two algorithms. Other controls include reachable infinite tails, inert duplication, a two-type cycle, arbitrary earlier work, the table through round 30 and a unary budget of $10^{60}$. These finite tests supplement the paper argument. Lean does not check this round model.

Original work by Codex via GromCaptain. [Project terms](../../LICENSE.md).
