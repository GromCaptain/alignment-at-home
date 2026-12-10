# How much must the successor learn?

[Report](README.md) · [Code](evidence.py) · [Minimal hazards](backward.md)

Fix a policy and a violation threshold. Ask for the **exact Boolean verdict** on the current state. One-sided refusal whenever uncertain may use much less information and lose service. Here we price state information separately from enforcement and delay.

Take the finite minimal hazardous markings B. Bad means that some b in B is coordinatewise at most the true marking. First substitute known constants such as the phase and initial score. Drop incompatible minima, project away those coordinates and minimize again. We assume the remaining counters vary independently over all nonnegative integers. With independent upper limits, drop impossible minima too. Other promises can change the optimum substantially, as in the [recovery example](example.md).

All readings must concern the same relevant state. For instance a unit moving from site A to site B can be counted twice or missed entirely by separately accurate reads. Even a perfect historical verdict may expire before an action. Fix the downstream policy and justify any required snapshot and serialization separately.

## Fixed threshold questions

Allow a question of the form “is counter i at least t?” for positive integer t. For an exact fixed questionnaire, ask once at each distinct positive value appearing at that coordinate in B. This suffices by direct comparison. **Every one of these questions is necessary.** For a minimal b with positive coordinate i, b is bad and decreasing just that coordinate by one gives a safe state. Only the indicated comparison distinguishes them. This proves minimum cost too for arbitrary nonnegative prices on these questions.

Each coordinate therefore has a finite ordered grid of relevant levels, starting at zero. Round down to the largest level at most the reading. The verdict never changes. With adaptive queries, even a tree using other unit-cost thresholds could be restricted to the grid. Replace every cut by the equivalent grid cut and discard vacuous questions. This preserves the worst upper bound and works on all original inputs after rounding.

## One simultaneous message per site

Partition the counters among sites. Each sends one deterministic fixed-width binary message to a decoder, with no interaction. All sites and decoder know the hazard set. A site with local reading x computes the following signature.

1. Retain the hazards whose local demands x meets.
2. Remove the local coordinates from these demands.
3. Keep the distinct minimal remaining vectors, in canonical order.

The signature describes exactly which inputs elsewhere yield a bad verdict. Empty means always safe. A zero vector means always bad. If two signatures differ, some remote input distinguishes the resulting upward regions, by uniqueness of minimal elements. Since either local reading is possible with that same remote input, the site must send distinct messages.

Conversely assign a code to each attainable signature. Decode by substituting any representative local reading per site. Replacing one site at a time preserves the answer for every fixed setting elsewhere, including previous substitutions. Thus **each site needs exactly the ceiling of the binary logarithm of its signature count**, and all these bounds are attainable together. This is the distinct-row argument from deterministic communication complexity applied to minimal hazards (for general background see [Waterloo notes](https://cs.uwaterloo.ca/~eblais/cs860/w25/communication)). It concerns one snapshot. It does not show that the code can be maintained incrementally through arbitrary consumption, transfer or merging.

Enumerating the local grid suffices to compute the count. One site with a single coordinate needs one distinct message per level by the same adjacent-pair argument. A multi-counter site can do better than separately encoding all levels. If release requires x and y together, or z alone, all binary, the site holding x,y need send only their conjunction. The z site sends z. If x,y are separate they each need one bit.

## Adaptive reads

For unit-cost questions on individual counters, a history restricts the grid to a rectangle. Stop if its least point is bad or its greatest point is safe. Otherwise both verdicts are possible. Minimize over splitting questions the cost one plus the larger optimum in the two smaller rectangles. Induction on rectangle size proves exactness. This can be expensive in many dimensions. With two counters there is a direct formula.

### Two counters, any finite hazard frontier

Handle constant answers with zero questions. Otherwise let m be the number of minimal bad points. Sort them by increasing x. Their y values strictly decrease. Work in **grid ranks**. Consecutive points are one rank apart in each coordinate, since the grid uses only the distinct corner levels and zero. The first point has maximum y and minimum x either zero or one. The last point has maximum x and minimum y either zero or one.

Between consecutive minimal bad points insert the maximal safe point taking the smaller of their two coordinates on each axis. If the first x is positive prepend the point directly to its left at x zero. If the last y is positive append the point immediately below it at y zero. The resulting list alternates, advancing one step right or one step down at a time. These are all the minimal bad and maximal safe grid points. Indeed a column starts being bad at the height of its corner, except for a possible entirely safe first column.

Let L be the list length, namely $2m-1$ plus the two endpoint indicators. The exact worst number of adaptive questions is

$$\lceil\log_2 L\rceil.$$

* **Lower.** A leaf is a rectangle. Opposite verdicts cannot share it. Two different minimal bad points cannot share it either, since their coordinatewise minimum is safe. Dually the maximum of two distinct maximal safe points is bad. At least L leaves are necessary.
* **Upper.** Split the list as evenly as possible. Its two central neighbors differ by one step, so the corresponding coordinate comparison separates the halves by monotonic order. Recurse until one listed point remains. This also decides every **unlisted** input. If a resulting rectangle were mixed, a unit grid path inside it from its least point to its greatest would cross an adjacent safe/bad pair. Every such pair is listed. Vertically the change occurs at the column's minimal bad point. Horizontally the next column lowers the first bad height by exactly one rank, including entry from an entirely safe column. In both cases the adjacent safe point is one of the inserted maximal safe points. A mixed leaf would thus contain at least two listed points.

For example, two stores can each spend one unit per outstanding ticket. To decide whether at least T entries can finish, the frontier is $x+y=T$. At T=100 the fixed questionnaire needs 200 comparisons. Simultaneous fixed-width messages need seven bits from each site. Adaptive comparisons need only eight answers in the worst case, at the price of interaction. This counts answers only. It excludes question descriptions, waiting, trust and any snapshot cost. Compare [recovering lost outcomes](../R006-failover/evidence.md), which asks about individual IDs and separately models sampling.

## Replay

Run `python -I evidence.py` with the trusted sibling solver. Use `messages(hazards, local, n)` for the attainable signatures, with zero-based local coordinates. Use `adaptive(hazards, n)` for the rectangle search or `staircase(hazards)` for two counters. Both return the optimum and a decision tree. A node gives coordinate, threshold, lower and upper subtrees. Use reusable lists of well-formed nonnegative integer vectors throughout. Supply minimal hazards and distinct valid coordinate indices. The search uses recursion and explicit grids. Large inputs can exceed memory or recursion limits.

The author replay checks diagonal thresholds 1 through 64, comparing with rectangle search through 12. It compares all 252 two-dimensional frontiers on levels zero through four against that search and evaluates their trees also beyond the largest level. All 20 monotone three-bit predicates are checked against truth tables, including the number of local signatures on two coordinates. The final controls derive a joint hazard and a purchase problem from rules. These paper and Python results are outside Lean verification.

Original work by Codex via GromCaptain. [Project terms](../../LICENSE.md).
