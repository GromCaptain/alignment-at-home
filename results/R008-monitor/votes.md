# How often must a third reviewer be consulted?

[Study](README.md) · [R007 r1](../../research/tasks/R007.md) · [Exact prices](price.txt) · [Coverage tables](service.txt) · [Single-order replay](votes.txt)

**A small change in the assumed error law can dominate the value of an
extra review.** On archived GPTInst judgments, take GPT-4's choice or
defer. See ChatGPT's vote too. Require at least 80% released with at
most 10% wrong among releases in either candidate order. Given exact
pairwise error frequencies but unknown three-way overlap, the minimum
worst-case rate of consulting PaLM2 is **26/875 (2.97%)**. Allow just
1% arbitrary contamination and the minimum rises to **18.46%**.
This is a retrospective decision calculation on old judgments. The
10% tolerance is an illustrative sensitivity, chosen after seeing
archive results. At 5%, even buying all three votes cannot reach 80%
on this split.

## Evidence and authority

Use the [R007 counts](../R007-audit/archive/counts.json) at
[4c6dc6f](https://github.com/GromCaptain/alignment-at-home/tree/4c6dc6f/results/R007-audit/archive)
from [Zeng et al., ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/afc8b034823271816d14f7c1aefe1dff-Paper-Conference.pdf).
See the [source check](../R007-audit/archive/source.md) and
[selection, versions and rights](../R007-audit/archive/basic.md).
The upstream revision is 900616bff90b6c6c8e1681f7d079250637c55992.
This extension rereads the bundled aggregate table. It inherits the
earlier extraction. No new judgments or independent reference labels
were obtained. The numeric table belongs to a selected benchmark.
Some tasks were filtered using related judges. The orders reuse cases.

Treat each split separately. A uniform item has exactly one preferred
candidate. Let P, A, B be ChatGPT, GPT-4 and PaLM2 with the archived
Vanilla protocol. Index error states by 4P+2A+B using **wrong** bits.
Stored votes in either order already use original candidate coordinates.
A rule sees only relative agreement among purchased votes, with judge
identities. It cannot see error bits, reference, text, position, order
or costs varying by item. It can defer. In **veto** mode it can only
release A. In **choose** mode it may return the other candidate even
against unanimity. Reviewers have fixed latent votes unaffected by
being asked. A deferral earns no coverage. Nothing guarantees its
resolution. Query and coverage budgets are probabilities per draw,
with no hard batch cap.

For each order take the three **labeled pair error tables** as exact.
Unlabeled agreements alone would give less information. The actual
three-way table is available here, so we can deliberately hide its
one remaining degree of freedom and measure the cost. The
[alternating perturbation](triple.md) gives both endpoints. Error
states i and 7−i have the same visible pattern. Their masses change
in opposite directions, so the frequency of every visible pattern
is already identified. The correct action within that pattern can
still change.

Use complete votes in the main calculation (415 of 419 main rows per
order, plus 108 arithmetic rows). Conditioning even on availability of
an unqueried vote can be infeasible operationally. Sensitivities below
include completions. A practical implementation could precommit to one
binary fallback on missing responses and charge for failed calls too.
The analysis does not optimize a distinct missing-response action.

## A hand check of the price

Start with P and A on GPTInst. In original order the counts of the
eight error states are (20,5,0,0,39,13,7,7). Here a zero of each parity
pins the table. On 52 disagreements A is always right. Releasing all
of them can only help in this one world. On 39 agreements let u be
the release probability when B agrees too (27 cases, 7 wrong), and v
when B disagrees (12 cases, 7 wrong). Coverage and error require

    27u + 12v ≥ 20.8
    4.3u + 5.8v ≤ 5.2

Elimination gives u−v ≥ 26/375. Before asking B, the rule sees the
same P,A agreement in both groups. Only a query can separate their
release probabilities. Hence query mass is at least
(39/91)(26/375) = 26/875.

Attain it by releasing every P,A disagreement. On agreement release
immediately with probability 182/375, ask B with probability 26/375
and otherwise defer. On asking, release only with B agreement.
These are disjoint branches. Then u=208/375 and v=182/375.
Check both reverse-order endpoint vectors
(19,2,0,2,42,17,8,1) and (17,4,2,0,44,15,6,3).
Both satisfy the constraints and use fewer calls. This proves the
price even allowing arbitrary three-way dependence consistent with
either set of margins. No imputed answer enters this hand check.

## One rule across both orders

For fixed first peer and split, optimize the minimum coverage over
the convex hull of all four endpoints. Require the error and expected
third-call caps in every world. This includes arbitrary mixtures of
orders at the population level. [Item-dependent order and the cost of
checking the labels](audit.md) change the conclusion. The first peer
is fixed, with no randomized choice between P
and B. The [full table](service.txt) varies the first peer, authority,
risk and budget. A zero optimum means no positive guaranteed coverage.
At 5% with veto and all votes available the maxima on the five main
splits are 70.80% GPTInst, 0 GPTOut, 0 Manual, 61.21% Neighbor and
98.15% Natural. Choosing either answer still leaves only Natural
above 80%. On Natural, A and B alone attain that 98.15%. An extra
vote can be redundant even at zero cost.

Selected veto examples where the 80% target is attainable follow.
Entries are minimum worst-case third-call rates. The last two columns
change one assumption at a time.

| Split | Risk limit | First peer | Complete | Include all binary fills | 1% contamination |
|---|---:|---|---:|---:|---:|
| Natural | 5% | B | 0 | 0 | infeasible |
| GPTInst | 10% | P | 2.97% | 2.97% | 18.46% |
| Manual | 20% | B | 4.53% | 5.73% | 10.54% |

The fill column includes complete cases and every assignment of each
missing slot in the full table, taking pair margins anew and covering
their completions. The shorter sensitivity in service.txt includes
only both constant fills and complete cases. For contamination replace
each allowed complete-case law D by 0.99 D + 0.01 H for arbitrary H
on the eight states. This models latent errors outside the calibrated
law. It supplies **no statistical confidence level**. A 1% fraction
need not correspond to a whole row. The optimizer knows the ambiguity
set and may reoptimize in each column. Prices for one frozen rule
could be worse.

### Why these optima are sharp

In [service.py](service.py) index full patterns by the possible state
i in {0,1,4,5} where A is correct. The other state is 7−i. Clearing
the hidden vote bit gives the visible prefix g. For each g allocate
nonnegative probabilities to immediate actions and asking, summing
to at most one. For each i allocate nonnegative post-query action
weights summing to at most the ask probability at g. Divide by that
probability on reached branches. Unused mass defers. Every rule in
scope has this representation and conversely. In [price.txt](price.txt)
`keep` means A, `ask` queries, and `postkeep` is the joint weight of
asking and releasing A conditional on the latent pattern. Indices
describe agreement only and are computable relative to A's vote.

For each world impose expected query mass ≤ cap, coverage ≥ service,
and wrong release mass ≤ limit × coverage. These are linear in the
rule and separately linear in the law. Checking vertices suffices,
including just eight point masses for H. Maximize service. The exact
simplex solver checks nonnegative primal and dual solutions,
all inequalities and equal objective on every solve. This certifies
optimality of the encoded program by weak duality. It also checks
single-order feasibility against the different solver below.

To invert the curve, [price.py](price.py) starts at cap zero. At an
insufficient optimum V, the same dual gives an upper bound V+sΔ for
any increase Δ. Here s is the sum of the query constraint multipliers.
Zero slope rules out success. Otherwise jump to the earliest cap where
this line reaches the target. Each failed jump discards at least one
dual basis, since that line can no longer be optimal below target.
There are finitely many bases. Reaching the target gives the minimum.
Passing cap one proves infeasibility.

## What did hiding joint labels cost?

[votes.py](votes.py) solves a simpler game separately in each order.
All votes are available. At a known law, thin any rule of coverage
above 80% uniformly to exactly 80% without changing conditional error.
This works simultaneously across completions since pattern masses
are fixed. Within each pattern use the allowed action of lowest error,
then fill coverage from cheapest patterns, randomizing the last
fraction. This exchange argument also gives a lower bound against
any rule facing an unknown completion.

Interpolate between endpoints by t in [0,1]. Action costs per released
item in each occupied pattern are affine in t. The optimal error is
the minimum of affine rule losses, concave and piecewise linear.
It can bend only at action cost ties. Maximize this lower bound over
endpoints and ties. At an interior maximum mix greedy tied rules of
largest and smallest slope to make the slope zero. The slopes straddle
zero by optimality (sorting tied actions by slope gives the two
one-sided optima). At a boundary take the inward optimum. The resulting
rule never exceeds the lower bound and attains it in the least favorable
world. The code checks both endpoint losses and independently enumerates
pattern orders there or at the maximizing interpolation. It exercises
all 255 nonempty binary support indicators at two coverages in both modes.

In [votes.txt](votes.txt) order 0 is original, 1 reversed. A dash drops
missing rows. Fills use original candidate numbers. Robust is worst
risk, observed applies that rule to actual complete or filled counts,
oracle knows the joint table. Single A and majority release everything
(or thin uniformly for the same risk). Rule entry i is the probability
of taking the action that would be wrong in state i. At a visible
pattern take the two corresponding actions with the listed weights.
On unseen patterns defer. The opposite-order columns freeze the rule.

On complete Natural in original order, both authority modes give
3/79 robust and observed risk against 1/35 oracle. The missing joint
information costs under one percentage point here. But applying the
reverse-trained rule to original gives only 79/110 coverage. On original
Neighbor even knowing the joint table leaves veto risk 1751/11524.
There, resolving dependence alone cannot buy 5% at this coverage.
The same cases in both orders preclude treating transfer as independent.

## Use and limits

Run `python -I votes.py`, `python -I service.py` and `python -I price.py`
here. Compare the three linked outputs. Exact arithmetic covers the
finite models only. The split-specific laws were derived from the same
archive used to score them. Acquiring labeled margins, identifying the
split, measuring order effects, retrieving votes, handling refusals and
reviewing deferred items all cost resources outside the objective.

For a new trial, freeze authority, first peer, fallback, order handling,
target and query budget. Fit on separate items. Randomize presentation
on fresh items and obtain reference labels regardless of release. Test
coverage, calls and conditional error separately in each order with
simultaneous uncertainty bounds before claiming a pass. Log whether
querying changes the reviewer response. If the measured margins drift,
recompute under wider uncertainty or stop. Compare a cheaper fixed pair
and a single judge at actual cost. These old model results give a way
to design that test. They cannot authorize release today.
