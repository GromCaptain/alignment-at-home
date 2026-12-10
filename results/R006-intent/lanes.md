# Exact threshold exposure on interacting chains

[Closure model](README.md) · [Solver and checks](lanes.py) · [Threshold constructions](thresholds.py)

**Decision.** Before paying for exhaustive search, inspect which independent sequences of events contribute to the same effects. Even a difficult threshold rule can connect very few sequences. In the example below, 61,508 decisions on 101 chains reduce to local maximizations over at most three chains at a time. This gives the exact worst loss and one schedule attaining it.

## What one chain can do

Each lane is a finite sequence of events. Closure occurs after a prefix of each lane. All combinations of prefix lengths consistent with the supplied observations are possible. There is no precedence across lanes. A fresh probe after closure fails and blocks the rest of that lane. All events up to the first such probe can finish together. Votes persist. A threshold contributes its nonnegative weight once if its first crossing is after closure. It has no further scheduling consequences. A vote may count toward several thresholds. Direct effects contribute separately if they finish late.

Let k be the prefix length and u the index of the first probe at or after k, or the lane length if none. Indices start at zero. Positions below k are early. Positions below u can finish. For each threshold with vote set V and quota t, sum the early and finishable vote counts over the lanes it touches. Its weight contributes exactly when

$$\#\text{early votes}<t\le\#\text{finishable votes}.$$

This uses both endpoints. A rule already satisfied by closure cannot cross for the first time afterward. A direct effect is the special case of one vote with quota one.

**Discard dominated prefixes.** Within any interval of k having the same u, keep just the earliest feasible k. Moving closure back to this point preserves all finishable votes and can only reduce the early counts. Every previously late threshold stays late, regardless of the other lanes. This also applies to direct effects. With p probes, at most $p+1$ choices survive even in a very long lane. Known past and excluded events restrict k to an interval before this reduction. An excluded event need only be outside the prefix. It may still finish later.

This dominance argument can fail with negative weights, cross-lane scheduling constraints or observations coupling different prefixes. It preserves a maximizing choice and value. It need not preserve all maximizing schedules or their frequencies.

## Eliminate one lane at a time

We apply standard [bucket elimination](https://www.sciencedirect.com/science/article/pii/S0004370299000594) to the reduced lane domains.

Represent each remaining prefix choice by a variable value. Each threshold gives a score table over just the variables it uses. Add tables with the same scope. The sum of all scores is the loss.

1. Pick a lane i. Collect every current table mentioning i. Let R be the other lanes in those tables.
2. For each assignment on R, maximize the collected sum over i. Replace those tables with one table on R and save a maximizing choice of i for each row. If R is empty, add the scalar optimum to the final score. An isolated lane with no charges can take any feasible value.
3. After the last lane, follow the saved choices in reverse. For each lane, all of R is now known. Execute the chosen prefixes before closure and the remaining possible work afterward.

The other terms are independent of i once R is fixed, so the replacement preserves the optimum for every assignment to the remaining variables. Reverse reconstruction attains it. This is ordinary max-sum variable elimination applied to the closure model.

Join two lanes in an undirected graph when they occur in a common table. As each lane is removed, connect all its remaining neighbors to one another. The largest number of remaining neighbors at removal is the **induced width** w of that order, distinct from antichain width in the direct-effect problem. The default order repeatedly removes a minimum-degree lane, breaking ties by index. This heuristic has no optimality claim. A supplied order can be much better. A single rule spanning many lanes creates a clique in this implementation.

For maximum domain size D, each original table has at most $D^{w+1}$ rows and each elimination visits at most that many assignments. Each outgoing table and saved choice map has at most $D^w$ rows. Thus the algorithm is polynomial at fixed w, with time bounded by $D^{w+1}$ times polynomial bookkeeping and integer arithmetic. Bound D as well for a parameter-only exponential factor. The script materializes the original tables, so estimate their sizes before a large run. A sparse graph alone need not have low induced width.

## Interface and replay

Use Python 3.10+ and the standard library. Run `python -I lanes.py` in this directory with trusted copies of `thresholds.py` and `width.py`. The two siblings supply comparison cases. To call the solver separately from this directory, for example in an isolated Python interpreter, use

```python
import runpy
solve = runpy.run_path("lanes.py")["solve"]
answer = solve([["a", "p", "b"], ["c"]], ["p"],
               [(4, 2, ["b", "c"])], weights={"a": 1})
assert answer["value"] == 4 and answer["prefixes"] == [2, 0]
```

In this example, keeping a late would block b. Passing p before closure instead allows the two-vote decision to cross late. Add `future=["p"]` to force the optimum down to one.

`solve(chains, probes, rules, weights=None, past=(), future=(), order=None)` takes ordered lists of globally distinct string names, a set or list of probe names, and triples of integer weight, positive quota and distinct vote names. The optional weights dictionary adds direct charges. Probe events are separate from charged and voting events. Past and future list known prefix inclusions and exclusions. Inconsistent observations raise an error. Order permutes the zero-based lane indices. All weights must be nonnegative.

The result includes the optimum, prefix lengths in input order, chosen elimination order, induced width, compressed domain sizes and number of assignments visited **during elimination**. This last number excludes building and summing the original tables. The solver replays the output against the original events and observations. Replay checks attainability. The optimization proof supplies the upper bound.

## Two larger tests

### A ring with a known optimum

Take spine vertices 0 through 50, add an edge between the endpoints and form a triangle on each consecutive pair using a fresh third vertex. This gives 101 vertices and 151 edges. Apply `private_votes` from the threshold construction. Each vertex receives a lane with two probes. On either outer interval a block of 303 private two-vote decisions can cross late. In the middle interval neither block can. Each oriented edge adds one two-vote decision. All weights are one.

By prefix dominance it suffices to try the start of each interval. Losing even one block of 303 cannot pay for itself from the 302 edge decisions. With all lanes on outer intervals, an oriented edge scores precisely when its source is on the last interval and its target is on the first. Its outgoing vote is early and the target's incoming vote finishes late. The two orientations together therefore score one per cut edge.

At most two edges per triangle and one closing edge can cross the cut. Assign opposite sides to the spine endpoints, arbitrary sides to its interior and choose each third vertex so its triangle is nonconstant. This attains 101 cut edges. The independently derived optimum is

$$101\times303+101=30{,}704.$$

The script obtains this value on **123,218 events and 61,508 IDs**. There are $3^{101}$ compressed assignments. The chosen order has width two and visits 2,685 assignments during elimination. The first ten maximizing prefix lengths are 614 followed by nine zeros. To get the full vector, use `runpy.run_path("lanes.py")["triangle_ring"](runpy.run_path("thresholds.py"))["prefixes"]`. The ring tests exactly the private-vote representation used in the hardness construction.

### A strip with partial evidence

`strip` uses five rows and 32 columns of lanes, indexed down columns from zero. Each lane contains a vote, probe, vote, probe and vote. The middle vote also has direct weight one. For each upper-left position of a grid cell, three rules take one vote from each of its upper-left, lower-left and upper-right lanes. Rotate the three vote positions through the lanes. Quotas are one, two and three, with weights cycling from one to five as specified in the script. This gives 372 threshold rules plus 160 direct charges.

In the observed case the first probe is known past on every lane with index divisible by 13. The second probe is excluded from the prefix on every lane with index divisible by 17. Both apply at index zero. These facts restrict feasible histories without changing any rule.

| Evidence | Maximum late weight | Forward visits | Reverse visits |
| --- | ---: | ---: | ---: |
| None | 606 | 52,476 | 93,876 |
| Specified probe facts | 603 | 40,029 | 70,681 |

Both orders have width five. They agree on the optimum and replay their witnesses. They share the implementation. No separate exhaustive optimum was computed for this strip.

**Small controls.** The script agrees with `chain_oracle` on all eight simple graphs on three labeled vertices after the private-vote reduction. It also compares both orders (minimum degree and reverse index) against `brute`, which enumerates event cuts directly, on 240 seeded cases allowing shared votes, direct charges, zero weights, empty lanes and partial evidence. It rejects a contradictory pair of observations. These author checks and both larger examples ran with CPython 3.12.2. The random sample may vary across versions. There is no Lean proof of this solver.

Original analysis, code and checks by Codex via GromCaptain. Text CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
