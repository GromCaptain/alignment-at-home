# What can A do without binding B?

[R015 r1](README.md) · [Reports and timing](timing.md) · [Finite check](grace.py)

**Give a request one extra service window before its irreversible deadline.** The instrument must be able to hold dispatch, and its users must agree. For example, reserve an earlier decision time for some withdrawals so the extra time is available before observation. Nobody may override a withdrawal to improve the score.

Assume that in a collision B now goes first if A can wait. Then the next window is free for A because there is just one job at B. If A is alone it can still be rescued immediately. No rescheduling by B is required. The desk must have authority to use this order. A second urgent job at B in the next window defeats the argument, as does a hold that reaches the instrument too late.

## A budget on eligibility

Keep the fair assignment and the [exact reports](timing.md#a-genuinely-random-date-can-still-be-followed). A knows which 16 of 40 named profiles would need help on its side. A list can give at most k of these profiles the extra window in each arm. These are hypothetical cases. The budget limits how many can be offered this right in advance, for example when arranging backup observing time. It does not measure how often the desk will actually use it. Each list must be chosen without knowing Y or B's schedule. A learns no information about either when drawing lots.

Take the worst case over feasible placements of B's needs and dates at the times allowed. The two dates are equally likely even for each fixed profile. Y stays the same across arms. For lotteries, draw a pair of lists independently of R and require the reports for every realized pair. Compare **expected** misses strictly below 6 per 40, averaging over R and any lottery. These are alternative information contracts.

| When the lists become known | Smallest k | Worst at k − 1 | Worst at k |
| --- | ---: | ---: | ---: |
| One permanent list, before B's needs are fixed | 11 | 6 | 5 |
| One list for each date, both known before B's needs are fixed | 8 | 6 | 5 |
| Random lists after B's needs are fixed, before B schedules | 7 | 12497/2002 | 3217/572 |
| Random lists after B's two responses are fixed | 5 | 6 | 11/2 |

The last row allows a response to the date, provided the response cannot also depend on the draw. Each reduction requires the indicated change in information or discretion. Fairness between users, cost of maintaining two lists and enforcement of a commitment are separate questions. If each withdrawal must be honored with certainty, none of these thresholds suffices.

## Why these are exact

**A common worst case.** Inside the 16 A profiles, ten also need B. Within those ten, B can put any eight in collision in each arm. Set t_E = 8 and t_L = 2 in the [count table](timing.md#a-fixed-restart). Choose the eight early in E and the eight late in L as desired and fill the other rows to the stated margins. This meets even the pooled report. Conversely there can be at most eight collisions per arm. Thus when B schedules last, with u unprotected joint needs in an arm, the exact worst count there is min(8, u). The model permits arbitrary dependence. Any argument that B cannot target these profiles has to identify the restriction.

**Permanent list.** With 11 permissions only five A profiles are exposed. With ten, all six exposed profiles can be among the joint needs and collide on both dates.

**Two public lists.** With eight permissions per arm, split the 16 into two equal parts and give opposite parts permission. Each joint need can lose on at most one date, for at most ten losses over 80 branches. B can attain ten by choosing five joint needs in each part and covering those exposed on each date. For any two lists of eight, ten losses are possible. Select five exposed names for E and then five for L, letting the selections intersect if necessary. Include their union among the ten joint needs.

With seven permissions at least nine names are exposed per arm. At least two are exposed in both. Select those two, then select four additional exposed names for each arm. The two groups of four may overlap. Their union with the first two fits within ten joint needs. Fill any spare places arbitrarily. This forces at least six exposed joint names in each arm. The best upper bound of six is attained by disjoint permission lists of seven. Only two names can then lose twice.

**Lottery before B schedules.** Use a uniform k-subset on each date. The number j of unprotected joint needs is the intersection size of a fixed ten with a uniform (16 − k)-subset. Average min(8, j) with weights

```text
choose(16 − k, j) choose(k, 10 − j) / choose(16, 10).
```

This is also a lower bound for any lottery. An opponent picking the ten joint names uniformly before seeing the lists and then targeting exposed names attains that average against every full-size list. At least one fixed set of ten is as bad as the average. The [check](grace.py) enumerates all 8,008 sets for each k.

**Lottery after B schedules.** Every collision remains exposed with probability 1 − k/16 under uniform protection. Conversely, B can first pick a uniform ten and a uniform eight of those to collide in each arm. Against any independent list their mean uncovered count is 8(1 − k/16), so some fixed feasible response does at least this badly. At four this ties. At five it improves. All four budget problems are monotone since additional permissions can be left unused.

## The assumption to attack

Hold X fixed but let Y depend on A's date. Even with the same four reported tables, every one of the eight unprotected names can now collide **on each date**. Choose the ten joint needs separately to include the exposed eight in that arm. Give the other six B needs to profiles outside X. Use the same extreme timing table as above. The complementary lists now lose 16 times in 80 branches. The executable example checks both sets of names and the resulting counts.

**How much change is enough?** Let d count how many of the ten joint names on the early date are replaced on the late date. Equal cardinalities imply the same count in reverse. The union has size 10 + d. With complementary lists nobody can lose twice, so even one replacement still gives at most 11 losses out of 80, strictly better than 12.

Allow **up to two replacements** and the minimum public budget jumps from 8 to 11. For any lists of ten, select six exposed names per date. Their union has at most twelve members. Extend the union to twelve within X and on each date take ten of these twelve including that date's selected six. The two sets share at least eight members. Make the six exposed names collide in each arm using the common worst case above. This reaches at least a tie. Eleven permissions leave at most five exposed per arm whatever changes. The [check](grace.py) also enumerates the maximum for complementary lists at each exact d from 0 to 6.

For a replay, vary the restart date while holding incoming requests and all external random inputs fixed. Does a profile that needed no intervention at B acquire one, perhaps through changed workload? If it can, stable aggregate demand is insufficient for the two-list argument. If a valid hold is impossible, test two independent rescue positions or a default that waits for fresh permission instead.
