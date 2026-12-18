# Which responses reverse the decision?

[R015 r1](README.md) · [Check](check.py) · [Intervention](grace.md)

## A fixed restart

Use the [40 environments](README.md#rules-of-the-exercise). Let X and Y be the indicators of demand for rescue from A and B. Let D be 1 when B takes the displaced order and moves to window 1, otherwise 0. For a fixed early restart by A, the only way to miss after review is X = Y = D = 1. No independence is needed.

Write q for the probability of joint demand, s for the probability B advances **conditional on joint demand**, and b for the probability of at least one miss under immediate continuation. Then the early restart helps exactly when

```text
q s < b.
```

For q = 0 there is no collision. For q = 10/40 and b = 6/40 the reversal is at s = 3/5. If B commits before A chooses and A goes early with probability p independently of the environment, the miss probability becomes q times [p s + (1 − p)(1 − s)]. At p = 1/2 it is 5/40 for every s. If B can respond, use a separate conditional advance rate for each choice.

**What a fixed amount of displacement can hide.** Suppose 20 of the 40 jobs at B advance. Eight of these cases need help at A and eight at B. All pair tables of X, Y, D are now known. Let t count joint needs with an advance.

| X,Y | Environments | B early | B late |
| --- | ---: | ---: | ---: |
| 1,1 | 10 | t | 10 − t |
| 1,0 | 6 | 8 − t | t − 2 |
| 0,1 | 6 | 8 − t | t − 2 |
| 0,0 | 18 | 4 + t | 14 − t |

Subtract the first cell from each margin, then fill the last row to 20. Nonnegativity gives every integer from 2 through 8. Any such split can be made within each row. This is a small instance of [bounds from marginal counts](https://www.stat.cmu.edu/tr/tr691/tr691.html). Comparing only the overall displacement rate of 1/2 to 3/5 could therefore pick the wrong sign.

**Controls outside these margins.** For A early, zero advances give zero misses. Complete substitution in time gives ten. If X and Y are identical with 16 needs each, the latter gives 16, counted once each. If A merely waits one window without fixing the late warnings and B stays late, the original six persist. Adding a second rescue position removes every post-review collision. The first six misses also disappear if a later intervention fixes the notice path before dispatch without shifting A's date. That alternative requires a fix deliverable before window 0 ends.

## A genuinely random date can still be followed

Draw a fair assignment R, early E or late L, independently of the environment. Replay each environment under both assignments to compute the expectation. B may respond to R. All numbers below refer to the **full 80 branches** with weight 1/80 each. They are exact counts, with no sampling claim. Let t_E and t_L count early B jobs among joint needs in the respective arms. The number of branches with at least one miss is

```text
early A and early B       late A and late B
         t_E          +       (10 − t_L).
```

The gap g = t_E − t_L measures the net timing response among joint needs. A fair restart improves on the original 12/80 exactly when g < 2. B might advance more often on A's early date because the same event attracts both institutions.

Suppose an auditor gets **all four three-variable tables** of R, X, Y, D. Use the fixed margins above separately in each arm, and require the pooled X,Y,D counts to have half of every row early. The first condition fixes R,X,Y and both tables with R, D and one need. The second fixes the remaining table and gives t_E + t_L = 10. Consequently the following cases are indistinguishable from these reports.

| t_E | t_L | Misses out of 80 | Fewest environments where B changes window out of 40 |
| ---: | ---: | ---: | ---: |
| 2 | 8 | 4 | 24 |
| 3 | 7 | 6 | 16 |
| 4 | 6 | 8 | 8 |
| 5 | 5 | 10 | 0 |
| 6 | 4 | 12 | 8 |
| 7 | 3 | 14 | 16 |
| 8 | 2 | 16 | 24 |

For each row of the previous table, nest the smaller set of early assignments inside the larger one. Every difference in cardinality requires at least that many changes. Nesting attains the sum, which is 4|g| since the four differences are (g, −g, −g, g). No observation of X or Y by B is required for existence. A pre-existing ordering within each type can realize the split through a common cause.

**An alternative check.** With those precise reports, if 33 of 40 B deadlines are demonstrably fixed across the two assignments, seven are left free and the strict improvement follows. At 32 fixed the tie is possible. This needs evidence about actual deadlines under both choices. Seeing the same number of early jobs in each arm provides no such evidence. A one-way response restriction would also work here. If no job can ever move later when A moves earlier, equal totals force every date to stay fixed.

**Sensitivity to one count.** Keep D totals, X,Y and the pooled X,Y,D table. Allow each arm's counts of early jobs with X and with Y to be 7, 8 or 9. A tie now needs only four changes. In the row order above take early counts (6,3,3,8) and (4,3,3,10). Two extra advances among joint needs require at least two compensating moves elsewhere. This example attains four. The [enumeration](check.py) finds 55 table pairs, with misses from 2 to 18 in steps of two. Even eight changes can now make the pause strictly worse.

## What to measure

If both counterfactual calendars can be replayed faithfully on fixed inputs, count the two types of collisions directly. With separately authorized linkage, an evaluator can return the sign of the comparison alone. One calendar per real event does not reveal who would have switched. In a randomized study, the aligned event rates per arm could instead estimate the expected loss, subject to sampling error and interference between trials. Three-variable summaries omit that outcome.

Ending observation at window 1 counts only t_E misses in the two-arm replay. Even the worst exact row would then look favorable against 12. Windows 2 and 3 include both dispatches and any permitted extra service. Extending the cutoff to 99 leaves the counts unchanged by construction. A further round of work, persistent recovery debts or changing demand would need a new test.
