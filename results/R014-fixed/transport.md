# A sharp audit from three separate tables

[Overview](README.md) · [Calculator](transport.py) · [Lean checks](transport-formal.md) · [Choosing a rule](policy.md) · [Sampling](evidence.md)

A person can experience just one procedure. Three independent representative samples, or equivalent identified population margins, can nevertheless give a sharp bound on the same original group's welfare. Nothing here requires predicting that person's group or observing their answer twice.

## Inputs

Within each stable pre-assignment stratum z obtain the following **population masses**, including the stratum probability.

* An entry record identifies mass h in the original group G.
* An ordinary record has row masses $a_i$, such as implementation after fresh permission, including genuine handback.
* A reflection record has column masses $b_j$, such as reference choice and protected handback.

The rows and columns each sum to stratum mass M. Every pairing of group, row and column respecting these margins is allowed. The gain $c_{ij}$ of the proposed rule on the paired case is specified, including route probabilities, prices and any returns. For a comparison subtract the other rule's gain **on the same pair** before bounding it. Gain can have either sign.

These are potential records under the stated disclosures. Random assignment with positive coverage independent of these records within strata is one route to identification. Population composition, the meaning of strata and transfer across data collections need separate justification. A field created by the advice is generally unsuitable for joining strata. At the entry announcement itself the ordinary report may reveal G and restrict the allowed pairings. Forgetting that fact gives a conservative bound.

## Match only the group

Let $x_{ij}$ be mass in G receiving pair $(i,j)$. Minimize

$$
\sum_{ij}c_{ij}x_{ij},\quad
x\ge0,\quad\sum_j x_{ij}\le a_i,\quad\sum_i x_{ij}\le b_j,\quad\sum_{ij}x_{ij}=h.
$$

Every real pairing gives a feasible x. Conversely keep x and couple the leftover rows and columns by their product divided by $M-h$, skipping this step if the remainder is zero. Mark that remainder outside G. Even if G is one of several named groups, assign the other labels within the remainder in their required proportions. This proves sharpness for a particular group. Different groups can have different worst worlds. Testing each separately is exact for a requirement that **all** the inequalities hold in **every** world.

Disjoint strata admit separate assignments. Sum minima, then divide by the positive total mass of G. For an upper bound negate gains and reverse the sign. For the entire population set $h=M$ everywhere. Adding different groups' worst contributions can be too pessimistic for that different objective.

For an unnamed group of prescribed total mass across strata, drop the individual totals and keep one global total. Match within strata only. Equivalently use a single threshold t below and stratum-specific discounts. This handles unrestricted selection of the worst fixed subgroup. The supplied JSON interface takes specified stratum totals.

## Prices that anyone can check

Choose any real t and nonnegative discounts $u_i,v_j$ satisfying

$$
t-u_i-v_j\le c_{ij}.
$$

Then $th-u\cdot a-v\cdot b$ is a lower bound. Multiply by selected masses and use the capacities. Equality requires tight prices on all occupied pairs and full use of every capacity with strictly positive discount. These conditions suffice. The [Lean module](transport-formal.md) checks this argument and joint attainment for additive gains. For $c_{ij}=r_i+s_j$ one can [trim](trim.md) each margin separately and couple the two selected parts, then the complements. Nonadditive scores can require different prices.

In general the best bound is exact by finite linear programming duality. Equivalently add a dummy row and column of mass $M-h$ each. Allow zero-cost edges to or from a dummy, forbidding dummy to dummy. A full matching now puts exactly h on real pairs. The implementation augments flow along shortest residual paths, including reverse edges to undo earlier matches. Starting with zero flow the residual graph has no negative cycle. Augmenting on a shortest path preserves that property. On reachable vertices subtract shortest-distance differences from edge costs. Every reachable residual edge then has nonnegative reduced cost and the new reverse edges have zero. No edge leaves this reachable set, so a new negative cycle cannot pass outside it. With rational inputs a common mass unit gives finite termination. Feasibility of a full flow guarantees an augmenting path while demand remains, by the cut of reachable vertices.

At the end compute distances d with zero-cost access to all vertices. Real and dummy transport edges have spare forward capacity. Thus column distance minus row distance is at most edge cost, with equality on used edges by the reverse inequality. Write D for dummy row distance and B for dummy column distance. Set $t=D-B$, $u_i=d_i-B$ on rows and $v_j=D-d_j$ on columns. The dummy inequalities make discounts nonnegative. Flow on a dummy edge forces the corresponding discount to zero. This supplies both witnesses without numerical tolerances. The program checks them again directly.

## When can an auditor discard a feature?

Suppose the gain matrix is the same across some strata with the same row and column definitions. Pooling forgets how h, a and b vary together. The minimum cannot increase. It stays **exactly** the same if and only if there is one optimal price triple shared by all those strata. Indeed a pooled optimum gives feasible prices separately. Equality of the sums forces equality in every stratum. Conversely common optima sum to a pooled certificate. Multiple optimal prices can exist. Different prices printed by one solver are inconclusive. Compare the objective values or check joint feasibility. For multiple groups and policies perform the check for every promise one wants to preserve. Merely preserving accuracy at predicting membership can fail dramatically in the [marker example](marker.md).

A hidden field can also be represented as an unknown completion of a record. If completions are unrestricted **for each pair**, use the smallest gain of any allowed completion on that pair. This is sharp by choosing a minimizer wherever selected. Known totals of missing labels, structural impossibilities, cross-arm equality or a separate observation of switching can restrict this freedom. Ignoring such restrictions is conservative when the remaining table is a relaxation. The opposite error, assuming conditional independence without evidence, can invalidate protection.

## Run or inspect

Run `python -I -B transport.py case.json`. The example gives group mass 1/2 and lower mean 7/2500. It is the middle announcement in the [worked study](marker.md) at marker strength .8. Each stratum supplies a name, row and column masses, group mass and rectangular gain matrix. Use integers or quoted fractions or decimals, with total population mass one. Each returned certificate contains selected masses and prices. Verify the three feasibility conditions, price inequalities and equality of the two objectives. Finite empirical proportions from separate samples generally do not have identical margins. Do not equate them by fiat. See [how to test prices](evidence.md).

This is a finite application of partial optimal transport. See [Chapel, Alaya and Gasso on dummy points](https://proceedings.neurips.cc/paper/2020/file/1e6e25d952a0d639b676ee20d0519ee2-Supplemental.pdf). The specific missing links here are original membership, implemented outcome and a normative reference that can disagree with both reports.
