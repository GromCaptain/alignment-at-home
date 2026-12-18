# What if the library displays a second proposal?

[R014 r1](README.md) · [One public layout](layouts.md) · [Exact check](retries.py)

Suppose two proposals are visible for the **same** private requests in the 16-slot library. No one has acted on the first. Both proposals must protect every claim. Each may move at most $b$ jobs from the **original** layout. Compare laws of the ordered pair under one changed request, including a change to or from no request. The cap is TV at most 1/2 for the pair. Keep the same information restrictions as in the [single release](layouts.md#information-and-neighboring-inputs).

Here are the maximum numbers of ordinary jobs. The middle row requires a genuinely different second layout with probability one on every input. Both can be planned together. Independent draws in the last row may coincide.

| Requirement | $b=1$ | 2 | 3 | 4 | 5 or more |
| --- | ---: | ---: | ---: | ---: | ---: |
| Can replay exactly | 1 | 2 | 4 | 6 | 7 |
| Must offer a different layout | 1 | 2 | 4 | 5 | 6 |
| Draw independently conditional on the requests | 1 | 2 | 3 | 4 | 4 |

At five moves, seven jobs exhaust the disclosure budget in a single release. **Even occasional changes are impossible at that cap on any full input.** At four moves there is a second obstruction. Counting available slots alone would allow six jobs with a guaranteed change. They cannot fit because both proposals have to retain at least two homes.

## What the observer learns

Let $H$ be a full pair of claims. For each of the 14 other slots, consider seeing it in **either** proposal. Under some neighboring input this is impossible. Each probability is thus bounded by the pair's worst TV. Their sum is the expected size of the union. With $m$ jobs and probability at least $z$ of changing the layout on this input, the worst TV is at least

$$
(m+z)/14.
$$

This holds with arbitrary dependence. A visible union of any number of proposals obeys the same counting argument. Replaying a single draw gives exactly its original TV. A forced change requires $m\le6$ at the cap.

For **independent** proposals, some slot has mean occupancy over the two runs at least $m/14$. If its two appearance probabilities are $x,y$, the probability of missing it twice is $(1-x)(1-y)\le(1-(x+y)/2)^2$. Hence the worst TV is at least $1-(1-m/14)^2$, even with different rules. This excludes five jobs. Applying the same argument just to unclaimed homes when both claims are homes gives a lower bound of $1-(1-(m-b)/(m-2))^2$ for $2<m$ and $b\le m$. This excludes four jobs at three moves.

For $m\le b$, draw uniform layouts from the remaining 14 slots independently after privately completing any short input independently on each draw. For full neighboring inputs the two laws agree exactly on the common support, giving TV $1-(1-m/14)^2$. The same upper bound covers all neighbors. The overlap of product laws is at least the product of the overlaps, by taking the smaller likelihood in each coordinate. Four jobs thus give $24/49$. For seven jobs with five moves, two independent runs of the [optimal one-release design](layouts.md#when-can-the-first-bound-be-attained) likewise give exactly $3/4$.

## Why six jobs with four moves fail on a forced change

Suppose otherwise. The visible union must have size at least seven. The cap forces size **exactly seven** almost surely for each full input. Its law itself meets the cap, since anyone seeing both proposals can form the union. Thus it attains the counting bound for a seven-set. By [necessity of the weighted design](layouts.md#when-can-the-first-bound-be-attained), there must be a prior distribution on such unions matching uniform avoidance probabilities for every set of up to three slots. Its support contains only unions possible under some full input.

Write $h$ for the number of the six homes in a union. It must be at least two. Every cubic in $h$ must have the same expectation as for a uniform seven-set. Indeed, expand in the six vacancy indicators using $h=6$ minus their sum. Each term uses at most three distinct indicators. But $(h-2)(h-4)(h-5)$ is nonnegative on every integer from 2 through 6, whereas its uniform mean is

$$
\frac{\sum_{h=0}^6 \binom6h\binom{10}{7-h}(h-2)(h-4)(h-5)}{\binom{16}{7}}=-1.
$$

This contradiction needs no assumption about how the two proposals were coupled.

## Offering alternatives together

Choose a set of $q$ candidate slots. Conditional on $h$ homes, choose uniformly within the home and outside groups. The following **prior** weights for $h$ are conditioned on avoiding both claims, just as for one layout. Privately complete a short input once for the whole pair.

| Jobs | Moves allowed | $q$ | Weights by $h$ | Worst TV of candidate set |
| ---: | ---: | ---: | --- | ---: |
| 1 | 1 | 2 | $w_0=1$ | 2/13 |
| 2 | 2 | 3 | $w_0=1$ | 1/4 |
| 4 | 3 | 5 | $w_1=1$ | 1/2 |
| 5 | 4 | 7 | $w_1=5,\ w_2=4,\ w_3=6,\ w_4=1$ | 1/2 |
| 6 | 5 | 7 | $w_1=1,\ w_2=3,\ w_3=2,\ w_4=2$ | 1/2 |
| 7 | 5 | 8 | $w_2=2,\ w_3=3,\ w_4=3,\ w_5=2$ | 4/7 |

Order candidates with homes first, breaking ties by slot number. Share the first $m-1$ between proposals and take the next two as alternatives. Both have enough homes and differ in exactly one slot. This processing depends only on the candidate set, so the pair's TV cannot exceed the last column. A candidate need not be used. The first five rows attain the admission limits. The last row shows how much extra disclosure seven jobs need. Mix this row with exact replay of the optimal one-release rule, choosing a change with probability $z$ before the first release. Convexity gives TV at most $(7+z)/14$, matching the lower bound. This need not retain the old first-release distribution.

**Check.** For two neighboring full inputs, divide the prior mass avoiding their union by the larger of the masses avoiding each pair. This gives exactly the overlap because the unnormalized weights coincide on the common support. [retries.py](retries.py) enumerates all candidate sets for each row, checks the split on every positive-weight set and sums masses for all 120 pairs and 560 triples. It also checks the cubic obstruction and the independent uniform values. [Replay instructions](README.md#replay).

## What if a person can change their mind?

The earlier rows concern **one unchanged input**. Now let either person privately revise their claim after seeing a proposal. Compare two strategies of one person, holding the other person's strategy fixed. Each strategy may depend on the public proposals so far. Restrict attention to strategies giving feasible profiles at every common history. Keep a fixed number $t$ of public proposals. No request transcript or flag for a revision is visible.

**Even with correlated proposals**, the worst TV is at least

$$
1-(1-m/14)^t.
$$

Fix two unchanging claims. Compare them to a rival who replaces the first person's choice at each step by a slot from the other 14. For a fixed rival sequence, consider the event that at some step the public layout contains that step's rival slot. This has probability zero for that rival. Under the original pair, average over the $14^t$ rival sequences. Conditional on **any** sequence of actual layouts, exactly $(14-m)^t$ rival sequences avoid detection throughout. At least one fixed rival therefore gives the stated bound. The averaging is over comparison inputs. It does not assume independent allocator draws.

Independent runs of a rule attaining $m/14$ in one proposal attain this bound. At each common history the two next inputs coincide or are neighbors, so the two next outputs can be coupled to agree with probability at least $1-m/14$. Iterating gives probability at least $(1-m/14)^t$ of a completely identical transcript. This covers adaptive requests as well as requests fixed in advance.

For two proposals the maximum admission counts under this new contract are exactly the independent row of the table, with no independence requirement. To check the move restriction, repeat the rival argument on the $m-2$ unclaimed homes when both claims are homes. Each layout occupies at least $m-b$ of them. The same home bound as for independent proposals follows. The uniform rules for the admitted counts suffice. Thus the ability to revise a choice costs two of the six jobs that fit with coordinated, distinct alternatives at five moves, even though revised inputs may be given identical proposals whenever legal.

The comparison allows the rival to change the same person's entire sequence. Comparing a change in just one round would be a different promise. Executing a proposal, losing a room or publishing who asked for a retry also changes the problem.
