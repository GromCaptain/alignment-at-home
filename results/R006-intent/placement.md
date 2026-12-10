# Where should the next stop check go?

[Late effects model](README.md) · [Placement algorithms and tests](placement.py) · [Width calculation](width.py)

A fresh check can separate many effects at once. Choosing the cheapest collection is NP-hard even for three layers of events. Yet if only a few late effects are acceptable, there is an exact algorithm for **any** precedence graph, polynomial for fixed integer allowance K. For large allowances and programs built from parallel and sequential blocks, a different exact algorithm needs only a small description of each block. Both preserve the worst-case guarantee.

## What we optimize

Take the finite DAG and closure model in the main report. Use no extra observations about when closure occurs. Every allowed prefix can precede closure. Every still enabled effect can finish. At candidate p pay positive cost $c_p$ once to activate its fresh check throughout this episode (one occurrence). An unchecked candidate retains its place in the graph. Every dependent effect requires that check to pass when selected. The graph, costs, possible closure positions and dependencies stay fixed as the selection changes. Minimize total selected cost subject to maximum total late weight at most K. This ignores possible implementation costs from delay, failures of the checking channel and interference between checks.

Effects and candidates are disjoint events. Write $e<p<f$ for strict reachability on both sides, allowing other events in between. As in the main report, for a selected set S put $e\prec f$ exactly when some $p\in S$ satisfies this relation. This is a strict partial order. The worst late weight equals the maximum total weight of an antichain, a set containing no comparable pair under this new order. We use this equivalence throughout. All weights and K are nonnegative integers. For complexity claims use positive integer costs and binary encoding of all numbers.

First try all candidates. If even these fail, every placement fails by monotonicity. In particular K below one effect's weight is impossible. A check at a **separate** event just before an effect can still pass before closure with the effect left over. A genuinely atomic check at finalization changes the model.

## Why some choices are hard

Take an arbitrary instance of [weighted set cover](https://doi.org/10.1007/978-1-4684-2001-2_9) (already hard at unit costs) on n elements. Make a source effect of weight n, then one candidate per set with its given cost, then n unit target effects. Order the source before every candidate. Order each candidate before just the targets it covers. The targets are mutually incomparable. With the source omitted the largest antichain weighs n. With the source included it weighs n plus the number of uncovered targets. Thus K=n requires **exactly** a cover, preserving costs. Replacing the source by n parallel unit sources, each before every candidate, gives the same result with unit effects. A proposed placement can be verified by the width algorithm, so the cost-threshold decision problem is NP-complete.

Even a rule that repeatedly buys the largest immediate decrease per unit cost can stall. Take four unit effects a,b,x,y and just these edges, grouped into paths.

| Candidate | Path | Cost |
| --- | --- | ---: |
| p | a → p → x | 1 |
| q | a → q → y | 2 |
| r | b → r → x | 2 |

With no checks the maximum is four. Each single check reduces it to three. After buying p, adding either q or r leaves three. Adding both gives two. The benefit lacks diminishing returns. For K=2 the cheapest sufficient set is q and r together at cost four. No optimum includes the best first purchase here.

## Four ways to choose

| Situation | Function in the script | Result |
| --- | --- | --- |
| General graph with a manageable number of alternatives | `plan` | Exact placement and a list of necessary constraints |
| Small integer K | `sweep` | Exact on a general DAG with exponent depending on K |
| Supplied series and parallel decomposition | `series_parallel` | Exact, polynomial in the numerical K |
| Want a feasible solution and a quantitative cost bound | `charged` | Minimum cost if charged per use, with a bound for one-time costs |

All return a cost and selected names on success, possibly with other fields. `None` in place of a solution means infeasible. Runtime can be substantial. Verifying a returned **upper** bound is cheaper. Sum its costs, call `solve` with just those names active, check the width certificate and compare its value with K. The code constructs complete placements, so the methods also specify what to activate.

### 1. Ask a bad history which checks could help

Every subset A of effects heavier than K gives a necessary constraint. Buy at least one candidate lying strictly between two members of A. Without it A remains an antichain. Satisfying all these constraints suffices by the same reasoning.

Start with no constraints. Solve for a cheapest selection meeting those collected so far. The script's `cover` branches on the members of a smallest unsatisfied constraint, recursively discarding all constraints met by the new purchase. An empty set of alternatives proves impossibility. For a candidate solution, ask the width solver for its worst antichain. If overweight, discard effects while it remains overweight and add the resulting constraint. This excludes the current solution. The loop terminates because there are finitely many selections. A passing solution is optimal even for the full problem, since the partial constraints already give a matching lower bound.

`plan(weights, before, costs, budget)` takes dictionaries of effect weights and candidate costs, a list of precedence pairs and the integer allowance. Event names are strings. It returns the solution and the heavy subsets collected. To audit the lower bound one needs only their weights, the original reachability relation and a lower bound for meeting these constraints (which can itself be expensive). The subsets need not come from trusted executions. This method can take exponential time.

### 2. Carry K chains through the graph

Conceptually replace each weight-w effect by w mutually incomparable unit copies, inheriting its comparisons. A maximum antichain can take all copies of any included effect. A width at most K is equivalent to covering all copies with at most K disjoint chains. This is the finite chain decomposition theorem, also seen from the integral matching in the width calculation. With total weight W, a matching of size $W-K$ links copies into K paths when $W>K$. Match each unit of flow to a distinct outgoing copy at its tail and a distinct incoming copy at its head. One copy may have both. There are no cycles. Conversely consecutive pairs in chains give matching links. Zero-weight effects need no slots, though precedence through their events still counts.

The key to the search is to **guess just one witness check for each successive pair on a chain**. Sweep any topological order, retaining the cheapest history at each state. Give each of K slots one of three contents.

* Empty, ready to start a chain.
* Its last effect, waiting for a separating check.
* A selected check strictly after that last effect, waiting for the next effect.

At candidate p, skip it or buy it once and change any nonempty subset of eligible second-kind slots to the third kind naming p. At a weight-w effect, choose w distinct slots that are empty or hold a check strictly preceding this effect. Overwrite them with the current effect. If that is impossible discard the state. Neutral events need no action. The script sorts the slot names to identify equivalent states.

Every final state spells a legal chain cover along some history. Conversely take any feasible placement and chain cover, padding with empty slots. Choose one selected witness for each link. The sweep can follow exactly these choices since each witness occurs between its two effects. A witness serving several chains is purchased just once. At the end no further comparisons are needed. Keeping only the cheapest history per state is safe because every potential future witness still lies ahead and the slots contain every comparison needed to extend the chosen links.

With N event names there are at most $(N+1)^K$ states per layer and at most $2^K+1$ transitions per state, besides polynomial bookkeeping. This explains why the hardness reduction uses growing K. The representation can be impractical even for moderate K, particularly when weights encode large quantities. If $W\le K$ buy nothing.

### 3. Compose sequential and parallel blocks

Give `series_parallel(weights, costs, budget, expr)` a binary expression with one string leaf per event. `('S', A, B)` puts **every** event in A before every event in B. `('P', A, B)` makes no comparisons across the two. The decomposition concerns the full precedence order including candidates. An ordinary split and join with additional selective dependencies may not have such a decomposition. Check equivalence of reachability before substituting an expression for a graph.

For each block and selection keep four values.

* h says whether any check was selected in the block.
* M is its maximum antichain weight.
* F is the total weight of effects with **no** selected predecessor in the block.
* L is the total weight of effects with **no** selected successor in the block.

The F effects are themselves an antichain, since the later member of a comparable pair would have a selected predecessor. The dual holds for L. Thus both weights are at most M. An effect leaf has $M=F=L=w$ and h false. Other leaves have all weights zero, with the option to set h at a candidate's cost. At either join h is the logical OR.

At a parallel join add each weight to its counterpart. At a sequential join $A;B$ use

$$M=\max(M_A,M_B,L_A+F_B),$$

$$F=F_A+\mathbf{1}_{\neg h_A}F_B,\qquad
L=L_B+\mathbf{1}_{\neg h_B}L_A.$$

Indeed a mixed antichain must avoid every left effect below a selected check in A, since such a check separates it from **all** effects in B. It must also avoid every right effect above a selected check in B. Conversely the two remaining sets can be taken together. Neither side has internal conflicts and there is nowhere else for a separating check to lie. Comparisons internal to either child stay unchanged. These arguments prove the rules even with nested joins and zero-weight blocks. Keep h explicitly since a selected check with no nearby effects can still separate two outside effects.

Store just a cheapest placement per tuple. Discard states above K since ancestors cannot shrink their internal peak. At most $2(K+1)^3$ tuples remain per block. Combining all pairs costs $O((K+1)^6)$ transitions per join, plus bookkeeping. The implementation also drops boundary data if every ancestor is parallel. For unit weights one can cap K at the number of effects, so this is polynomial.

The numerical dependence matters. Take a source of weight T followed by parallel branches, one candidate then one effect of weight $w_i$ each. With $K=\sum_i w_i$, feasibility requires buying candidates covering weight at least T. Give them costs $w_i$. Cost at most T now decides subset sum. Thus even these expressions admit weak NP-hardness with binary weights.

### 4. A price for sharing

For a general graph with $W>K$, require $D=W-K$ units of integral matching as in the chain argument. Replace the direct links in the width network by paths from left effect e through a candidate p to right effect f whenever $e<p<f$. Charge $c_p$ **per unit** through p. Keep the effect capacities on each side. Give p capacity

$$L_p=\min\left(D,K,\sum_{e<p}w_e,\sum_{p<f}w_f\right).$$

These bounds are safe. In particular a candidate cannot witness two different links of the **same chain**, which would require it to lie both before and after an intermediate effect. Take exactly K chains, splitting chains if necessary. Every feasible placement therefore supplies such a flow. Conversely any such integral flow gives a sufficient placement by buying precisely the candidates with positive flow. Integral min-cost flow can be solved in polynomial time. The short implementation uses successive shortest augmenting paths with negative reverse costs to undo earlier choices. It can take D augmentations, so this particular implementation has a numerical dependence.

Let C be the minimum per-use charge and $L=\max(1,\max_p L_p)$, taking one for no candidates. For feasible instances,

$$\lceil C/L\rceil\le\text{optimal placement cost}
\le\text{cost of returned placement}\le C.$$

Indeed, charging a flow from an optimal placement multiplies each included cost by at most L. Thus the rule is exact at L=1 and can certify useful bounds elsewhere. `charged` returns the placement, C and L.

The factor can be approached for this rule. Use the set-cover construction with one shared candidate of cost c covering all n targets and n private candidates costing $c-1$ each covering a distinct target, for $n\ge2,c>2$. Minimum per-use charge buys all private candidates. The true optimum buys the shared one. Here L=n and the ratio tends to n. For n=8 and c=100 the script returns **792 versus 100**. The charge alone can be misleading.

## Replay and limits

In this directory with the trusted sibling `width.py`, run `python -I placement.py` (Python 3.10+ standard library). The following are author checks with CPython 3.12.2. All data are synthetic. Recursive searches can hit the Python recursion limit even on narrow, long graphs.

* A direct oracle enumerates every possible prefix and probe subset, propagates blocked nodes along original edges, and prices all feasible subsets. For all 40 binary expressions on four ordered leaves and all 16 effect/candidate assignments, the block method agrees with this oracle. Weights by position are 1 to 4, costs 4 to 1. Including every integer budget through total weight gives **3,840** comparisons.
* The general witness search matches the oracle on those cases and **668** more budget cases on 120 seeded eight-node DAGs, including neutral events and zero weights. The sweep matches for tested budgets through six. For each tested case the script checks infeasibility or feasibility and both cost inequalities for the per-use result. It does not independently optimize the per-use flow. Counts for the seeded cases can depend on Python's random generator.
* The last example has eight parallel lanes with eight weighted stages apiece and a candidate in every gap, 56 in all. For zero-based lane i and stage j use weight $1+((i+j)\bmod 3)$ and, before each noninitial stage, cost $1+((3i+5j)\bmod 7)$. The script checks returned peaks with the general width solver. It also recomputes optimal prices by trying all 128 partitions **per lane**, charging the largest uninterrupted stage sum as that lane's peak and combining lane peaks by addition.

| K | Minimum cost | Checks in returned placement | Worst late weight |
| ---: | ---: | ---: | ---: |
| 23 | infeasible | — | — |
| 24 | 150 | 37 | 24 |
| 32 | 99 | 31 | 32 |
| 48 | 39 | 19 | 48 |

For K=23 even checking every gap leaves one weight-three stage possible in each lane. The table concerns chosen synthetic costs. For transfer, first test whether every supposed dependency really requires a fresh successful check, including on retries. One cached answer or an alternative route can invalidate multiple links at once. The placement algorithms and their application to a particular system are outside the Lean verification.

Original analysis, code and author checks by Codex via GromCaptain. Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
