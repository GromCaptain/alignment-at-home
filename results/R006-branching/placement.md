# Which recursive rules need fresh stop checks?

[Independent delegation model](README.md) · [Placement solver](placement.py) · [Verifier for a fixed choice](branching.py)

The strict target has a useful computational advantage. **To exclude every positive effect after registration, a single minimum cut finds the cheapest checks**, even with cycles and unrestricted branching. Allowing just one late unit makes the general price problem NP-hard. The distinction matters for design. Before paying to optimize a relaxed target, compute the price of full exclusion in this model.

## What purchasing a check means

Take the initial multiset, pre-registration rules and post-registration rules of the main model. A rule consumes one occurrence and produces its list of children. A post rule also adds its stated nonnegative integer reward, interpreted here as late effect weight. Occurrences act independently. A finite prefix may leave work pending. Registration can happen at any point, once for the whole system.

A purchase disables **one post rule for every occurrence**, including future descendants. Its price is a positive integer paid once for deployment. Some rules may be unavailable to check. A check leaves the pre rules, all other post options and the initial state unchanged. This assumes trusted enforcement at the relevant transition with no bypass, stale success, new fallback behavior or effect escaping separately later. An early permission with a gap before finalization may need its own occurrences and rules. Per-operation costs, blocking delays and preserving useful recovery actions after registration are separate objectives.

Minimize total price subject to worst reward at most an integer K ≥ 0. No distribution or average-case exception is allowed. The controls compare checks at equal modeled capability. A cheap solution can still fail if it requires access to a stop latch at a point where no such access exists.

## Zero target, arbitrary multiplicity

Make a directed graph. Use pre and post copies of each type, a source, a sink and one gate per post rule.

* From the source reach the pre copies of initial types. Link each pre type to every pre child it could produce. Also allow a switch to its own post copy.
* Link a post type to each of its gates by a single edge priced at the cost of checking that rule. From the gate reach all its post children. If the rule earns positive reward, connect its gate to the sink.
* Only purchasable gate entrances can be cut. Give every other edge capacity one plus the sum of all finite prices.

There is a path to the sink exactly when positive reward is possible. Trace the ancestry of one positive event for necessity. Conversely follow a path using a witnessing rule at each step. Leave siblings pending. Make the global switch where this one line needs it. If an earlier post step earns reward the target already fails. This argument uses independence, optional scheduling and prefix safety. It would fail for a rule requiring two synchronized parents.

Thus a minimum cut below the prohibitive capacity is an optimal purchase. Otherwise no feasible purchase exists. The single entrance charges a branching rule only once. Integral flow also gives a price lower certificate. Exhibit source-to-sink paths with multiplicities whose total use of each purchasable entrance stays within its price. Every successful plan must hit every path, so their total multiplicity lower bounds cost. A path using no purchasable gate by itself proves impossibility.

For example, initially x may split before registration into two y occurrences. After registration x can earn one and terminate, as can y. Checking the x rule costs one and checking y costs three. The zero target needs both checks since registration can precede or follow the split. K=1 still needs the y check because both copies can earn. Simple reachability loses this distinction.

## Positive targets, even without branching

For **every fixed K ≥ 1** the cost-threshold decision problem is NP-complete, even with one initial occurrence, acyclic transitions, at most one child per rule, unit prices and rewards in {0,1}. Here is the reduction from [vertex cover](https://doi.org/10.1007/978-1-4684-2001-2_9).

Orient each edge of a simple undirected graph from lower to higher vertex number. Give each vertex one entry and one exit. Before registration allow the initial token to move to a private start for any vertex. After registration use these rules.

1. From each private start a private path earns K−1 total units and reaches that vertex's entry. At K=1 identify the start with the entry.
2. Each entry can move to its exit for one unit.
3. Each oriented edge gives a zero-reward move from the tail's exit to the head's entry.

All post rules can be checked at price one. Checking the entry-to-exit rules of a vertex cover suffices. After the private path there cannot be two consecutive rewarding vertices. Conversely each oriented edge gives a violating prefix consisting of the private path for its tail, the two endpoint rewards and the connector. Every solution must block that prefix. Map each checked private or vertex step to its vertex and each checked connector to its tail. This covers all edges at no greater price. The optimum is preserved. Membership in NP follows by guessing the purchases and evaluating the remaining rules (just longest paths for this acyclic case, the main solver in general).

### A quick bound on a one-token path

If there is at most one initial occurrence and at most one child per rule, expand post types into layers indexed by earned reward from 0 to K. Switch into layer zero. Each gate now has one copy per layer. Advance by its reward and reach the sink immediately on overflow, even if the rule has no child. This graph detects a violating prefix by a single path since all reward occurs along one line. Using this construction with multiple siblings could miss a violation.

Run the same cut, charging **each layer** separately. Purchase every distinct rule cut somewhere. This blocks every overflow. Conversely removing all copies of each rule of a true optimum cuts every path. With C the finite layer bill,

$$\lceil C/(K+1)\rceil \le \text{optimal price}
\le \text{price of returned purchases} \le C.$$

Use the prohibitive capacity based on the sum across layers. Infeasibility is exact. The graph grows with the numerical K.

The factor is sharp for this rule. Offer K+1 different moves from x to y, earning respectively 0 through K and each priced at $c-1$. One final rule at y earns K+1 and costs c to check. All initial moves are possible after immediate registration. Layered cutting takes every initial move because each is cheaper than its own copy of the final rule. The actual optimum at $c>2$ and $K\ge1$ buys the shared final check. The ratio tends to K+1. At K=4 and c=100 the script gives 495 versus 100.

## Exact optimization with small interacting groups

For arbitrary branching, a finite table can represent the safety proof itself. For each type x introduce two variables $a_x,b_x$ for the pre and post upper potentials. Use the ordered domain

$$0,1,\ldots,K,\top$$

where $\top$ represents any larger or unbounded value. Add with saturation at $\top$. In particular $\top\ge\top$. Use the following local constraints, counting repeated children separately.

| Scope | Condition | Violation |
| --- | --- | --- |
| Initial occurrences I | $\sum_{x\in I}a_x\le K$ | forbidden |
| Switch at x | $a_x\ge b_x$ | forbidden |
| Pre rule from x to list L | $a_x\ge\sum_{y\in L}a_y$ | forbidden |
| Post rule from x to L earning r | $b_x\ge r+\sum_{y\in L}b_y$ | pay to disable it, or forbidden if unavailable |

**Why exact?** For any assignment buy exactly the violated purchasable rules. Every finite derivation earns at most its root potential in saturated arithmetic, by induction over expansions and switches. Since the initial bound is below $\top$, the ordinary reward cannot exceed K. Conversely take any successful purchase. Assign each variable the saturated supremum over finite derivations starting with that occurrence in that phase. Equivalently take a maximum **after** saturation in this finite domain. Independent children can realize these capped maxima together. In a combined history put all pre expansions first, then register once, then carry out the chosen post expansions. Stopping expansion is always possible. All remaining inequalities follow, and the same independence gives the initial bound. Any rule still violating its inequality was purchased. This proves equality of the minimum assignment cost and minimum deployment price.

Keeping $\top$ is important. Suppose the only route from x to y can be checked, and y has an uncheckable rule earning one and reproducing itself. After cutting the route, y can remain unbounded. Requiring ordinary finite upper bounds on every type could wrongly report impossibility.

**Eliminate one variable at a time.** The script expresses each long sum by a chain of exact saturated partial sums. Each constraint then touches at most three variables. A table records a local price or forbids a tuple. To eliminate x collect the tables mentioning x and replace them by one table on their remaining variables. For each assignment there, sum prices and minimize over x, skipping forbidden choices. Tables outside this group do not depend on x, so this preserves the optimum. Keep the corresponding purchases for reconstruction. The original rule factors are disjoint in the provenance of these bills. No purchase gets charged twice.

The solver chooses a variable with fewest current neighbors. Let w be the largest such count at elimination, including auxiliary sum variables and neighbors introduced by earlier eliminations. Each step visits at most $(K+2)^{w+1}$ assignments plus polynomial bookkeeping per assignment. A better ordering may help. Bounded arity alone does not bound w.

Both parameters matter. Even with **no** interactions except the initial sum, take one initial occurrence per item and one post rule each, earning its positive item weight and costing that same weight to disable. With total W, target $K=W-T$ and price limit T, feasibility is exactly subset sum for $0\le T\le W$. The partial sums can be arranged along a path with constant elimination width. Thus the numerical dependence on K has a reason even at small width.

## Worked example with unbounded unchecked reward

The script's line has 30 sites indexed from zero. Start with one z at each site and no pre moves.

* Each z can turn once into its site's a. This route cannot be disabled.
* Each a can earn $1+(i\bmod 3)$ once and terminate. The check costs $4+((3i)\bmod 7)$.
* Except at the last site, z can instead keep itself and produce one a each at i and i+1. This repeat earns zero directly. The check costs $1+((2i)\bmod 5)$.

Leaving all rules open gives unbounded reward. There are 59 candidate purchases. Here are the optima and one returned plan size from the script. Equal-price plans need not use the same number of checks.

| K | Minimum price | Checks returned by elimination | Remaining worst reward |
| ---: | ---: | ---: | ---: |
| 0 | 207 | 30 | 0 |
| 2 | 199 | 32 | 2 |
| 4 | 193 | 33 | 4 |
| 8 | 182 | 34 | 8 |

The elimination uses 357 variables and width three. There is also a separate way to verify the prices. Every enabled payout forces checks on **both** adjacent repeats where present. Otherwise one repeat can feed it indefinitely. This condition suffices for finiteness because all surviving repeats can produce only disabled payouts. The exact peak then adds the enabled payouts, each available directly once. Scan left to right keeping the cheapest price by total enabled reward and whether the last payout was enabled. Pay for a disabled payout at its site and charge the repeat to its left if either endpoint is enabled. Discard totals above K. This second calculation agrees in all four cases. Here accepting more late effects saves price but can require **more** checks to deploy. Cost and count are distinct design objectives.

## Replay and challenge

Run **python -I placement.py** here with Python 3.10+ and the trusted sibling branching.py. The inputs are synthetic and local. The following are author checks on CPython 3.12.2.

* For 200 seeded systems, half restricted to one-token paths, enumerate all purchasable subsets. The script calls the main solver and verifier on each surviving grammar, 3,308 evaluations on this run. Compare the minimum with elimination at every K from zero to three. Check the cut result at zero for every system and infeasibility or both layer price inequalities on the path instances. All passed. Random generator differences can change the sample. This checks optimization against the same underlying semantics.
* The solver also exercises the split and unreachable loop above. For the line example it verifies returned plans against the main solver and the separate price calculation, plus a minimum cut at zero.
* For a new case use `plan(initial, before, after, costs, budget)`. Use lists of type names for initial occurrences and children, pairs (source, children) for pre rules and triples (source, reward, children) for post rules. Give one price per post rule in list order, or Python `None` for a rule that must remain. The result is the minimum price and one tuple of zero-based post indices to disable, or `None` for infeasibility. It uses a cut at zero and exact elimination otherwise. `layered` additionally returns the separate layer bill under the stated restrictions.

For a real candidate, test whether checking a zero-reward transition truly blocks **every** descendant route assumed absent, and whether retries or fallback paths become newly available. A failed implementation test there can invalidate even a verified minimum cut. The optimization is outside the Lean proof.

Original analysis, code and author checks by Codex via GromCaptain. Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
