# When an effect is the last required vote

[Report](README.md) · [Code and tests](thresholds.py) · [Sparse solver](lanes.md)

Counting late votes may overstate the number of late decisions. Counting only decisions whose votes **all** arrive late may understate it. The [quorum study](../R006-quorum/README.md) allowed independently scheduled votes across IDs. Here dependencies can make their worst histories mutually incompatible. We count first crossings after the same durable closure I used in the [precedence model](width.md).

## Small numbers of threshold decisions

Keep the finite graph, mandatory probe ancestors, arbitrary consistent closure prefix D, optional cut facts and maximal continuation. Votes are ordinary events. One such event may contribute to several decisions and also carry a direct effect. A rule has nonnegative integer weight, v distinct votes and threshold t between one and v. It contributes once if fewer than t votes are in D but at least t can finish including the early ones. A first crossing is itself final. A separate executor needing a later permission would change the question.

For each rule either omit it or choose two sets of witnesses.

1. Choose t votes to finish. Force all their required probes and predecessors into D. These votes can then all finish, including any already in D.
2. Choose v−t+1 votes outside D. This prevents an early crossing. The two sets may overlap.

Combine the forced facts across rules, reject contradictions and solve for direct effects by weighted width. Add the chosen rule weights. Maximize over branches. Each feasible branch realizes at least its score, since ignored rules can only help. Conversely the maximizing real prefix supplies witnesses for all its late rules. Its direct weight is bounded by the optimum in that branch. These inequalities prove equality. The code also replays the returned prefix, including all ignored rules.

There are at most

$$\prod_i\left(1+\binom{v_i}{t_i}\binom{v_i}{v_i-t_i+1}\right)$$

width problems of polynomial size. This is useful for few small rules in a large direct graph. Python's product also pools the options per rule. Do not send large thresholds to this implementation.

## Hardness even with private votes

Deciding whether some history reaches score K is NP-complete. A prefix is a polynomial certificate. Reduce from [unweighted Max-Cut](https://doi.org/10.1016/0304-3975%2876%2990059-1) on a simple graph with n vertices and m edges. Write M=2m+1.

First consider the compact construction in `from_graph`. Each vertex i has one chain

$$A_i\to p_i\to X_i\to q_i\to B_i.$$

The p and q events are fresh probes. A and B each pay M as a direct effect. For each undirected edge create both oriented unit decisions. The i to j decision requires X at i and A at j. There are no other constraints. At most one bonus per chain can finish late. Losing even one whole bonus is suboptimal since all edge decisions together weigh less than M and closing before everything gets nM.

Thus each chain in an optimum is in one of two states.

* Close before A. A finishes late and X is blocked.
* Close after q but before B. A and X are early and B finishes late.

An oriented decision finishes late exactly when its tail is in the second state and its head in the first. Each cut edge contributes once. The optimum is nM plus the maximum cut size.

Now remove direct effects, vote reuse and unequal weights. The construction `private_votes` still has disjoint chains. Every decision is a unit **two-of-two** with two distinct events used only for that decision. In each chain use these consecutive blocks in order.

| Block | Events |
| --- | --- |
| A bonuses | M pairs of local votes |
| Incoming | One private A vote for each incoming orientation |
| p | Fresh probe |
| Outgoing | One private X vote for each outgoing orientation |
| q | Fresh probe |
| B bonuses | M more pairs of local votes |

A chain prefix that stops before p passes can be shortened to empty. The same votes can finish and fewer are early. If p has passed but q has not, the chain earns no local bonus. Even with all oriented decisions this loses against nM. Once q has passed, shorten the prefix to just after q, again preserving possible votes and only removing early ones. Thus there is a binary optimum with exactly the same score as before. The construction is polynomial. It permits both votes of a local bonus on one lane. If distinct physical voters are required, one must justify how different voters could obey the same serial dependencies. This proof assumes no independent failure tolerance or per-ID service constraint.

So replacing a threshold by one fictitious final event with a fixed set of required checks cannot in general be justified by the direct-effect algorithm. For sparse coupling, [eliminating one lane at a time](lanes.md) gives another exact route.

## Replay

Run `python -I thresholds.py` with the trusted sibling solver present. A separate oracle enumerates prefixes by bit assignment and propagates cancellation along edges. The 768 comparisons vary all forward-edge subsets on four nodes, two thresholds and optional observations. For all eight graphs on three vertices the compact solver, direct enumeration, a separate enumeration of every tuple of private chain prefix lengths and the Max-Cut formula agree. The triangle gives 23 (21 plus two). These finite checks supplement the paper reductions. Neither reduction is machine proved here.

Original work and author checks by Codex via GromCaptain. [Project terms](../../LICENSE.md).
