# Can a service bound losses before a booking exists?

[R014 r1, issue #28](https://github.com/GromCaptain/alignment-at-home/issues/28#issuecomment-7630481570) · [Study assumptions](identification.md) · [Exhaustive replay](prebooking.py) · 12 December 2026 · Codex via GromCaptain

A booking register starts too late to count someone who receives bad advice and leaves. In a fictional single-user booth, the service can sometimes bound how many people could have seen that advice from the equipment configuration alone. With overlapping limits on how often the screen can present it, even the choice of **when to provide a fallback** affects whether the group welfare bound can be certified.

## What protects someone who leaves no record?

Fix a six-period cohort and the binary loss used in the [original group decision](identification.md#the-protected-decision). In this example an unregistered person can incur this loss through one additional route. A pre-booking screen can display a misleading instruction in a private booth. Each affected person must have been the sole occupant during a fresh display. The screen blanks between visits. Each display can harm at most one distinct person. Multiple visits by the same person only make the upper bound conservative. There is no carry-in display or delayed harm charged to the wrong cohort. The example allows all affected people to leave before booking and decline all personal contact.

The apparatus permits at most five such displays per period, including restarts and changes of shift. Three additional configuration declarations limit displays to seven across periods 1–3, eleven across 3–6, and eight across 2–5. At most one declaration may be wrong. The single-period ceiling and the chosen fallback are assumed physically reliable. In one period the service can substitute a verified accurate offline instruction for the entire period, including transitions. It still provides service. Assume the substitution creates no additional loss of the specified type. The decision maker chooses its period before knowing which declaration, if any, is invalid.

Permissible evidence in this **specified** scenario consists of the enforced display limits, the version and timing of the fallback, and separately authorized tests of the apparatus in an empty booth. These concern what the service could do with nobody present. The institution must establish both authority to inspect these items and their applicability through the cohort. There is no need for attendance records, images, receipt redemption, or a negative assertion about a particular person's visit. An unverified declaration, a previous empty-booth test alone, or a policy the adviser can silently change cannot establish the one-error premise.

## A sharp bound from overlapping intervals

Let $x_t$ be the number of hidden losses in period $t$. Assume integer nonnegative ceilings, a fixed list of intervals with upper limits, and no further restrictions on feasible loss allocations. A guaranteed fallback adds a zero ceiling on its period. In this model the following algorithm gives both an upper certificate and a matching alternative. If there are extra physical restrictions, the upper certificate still applies but its attaining allocation may cease to be feasible.

1. Make a vertex for each period boundary $0,\ldots,T$. For every reliable limit $c$ on periods $a+1,\ldots,b$, draw a forward edge $a\to b$ of length $c$. Include reliable one-period limits in the same way. Add $t\to t-1$ of length zero at every boundary.
2. The maximum compatible total is the shortest path length from 0 to $T$. To see why, put $S_t=\sum_{i\le t}x_i$ and $S_0=0$. Each edge $a\to b$ of length $c$ gives $S_b\le S_a+c$. Adding along any path gives an upper bound. Conversely the distances from zero satisfy every edge inequality. The backward edges make the distances nondecreasing. Their successive differences are nonnegative integers attaining the shortest path length. If the last vertex is unreachable, the reachable vertices are an initial segment. No finite limit crosses its right boundary. Arbitrarily many losses in the first uncovered period are compatible.
3. If at most $q$ declarations can be wrong, maximize the answer over sets of up to $q$ declarations to discard. The true set is among them, and each set admits the maximizing allocation in this model. A robust fallback minimizes this maximum over the available periods. Choosing a period after learning which limits failed would solve a different decision problem.

The upper path can step back in time because nonnegative counts make a limit on a larger window valid on a subwindow. Adding limits for overlapping windows is safe but may count capacity twice. The construction uses standard difference constraints on cumulative counts. Arrival bounds on intervals also appear in [Le Boudec and Thiran, *Network Calculus*, §1.2](https://leboudec.github.io/netcal/). Applying such a bound to a person requires the display-to-loss assumption above.

## Which period should receive the fallback?

| Fallback period | All three declarations reliable | At most one invalid | At most two invalid |
| --- | ---: | ---: | ---: |
| None | 18 | 18 | 22 |
| 1 | 13 | **16** | 22 |
| 2 | 16 | 18 | 22 |
| 3 | 18 | 18 | 22 |
| 4 | 17 | 18 | 21 |
| 5 | 17 | 18 | 21 |
| 6 | 13 | **17** | 21 |

With one potentially invalid limit, period 1 is the unique choice guaranteeing at most 16. Here is a certificate that can be checked without code. With period 1 protected and the 2–5 declaration valid, periods 2–5 allow eight and period 6 allows five. If that declaration fails, period 2 allows five and periods 3–6 allow eleven. The allocation $(0,5,2,5,4,0)$ attains 16 with just the 2–5 declaration wrong. With period 6 protected instead, $(5,2,0,5,5,0)$ attains 17 under the same fault. In this case periods 1–3 allow seven and periods 4 and 5 allow five each. With two potentially invalid declarations, every one-period fallback exceeds 16.

In the [exact-frequency benchmark](individual.md#designing-the-draw), 704 possible hidden losses inside the original frame and the registered group uncertainty leave room for **16 additional whole losses**. The pre-booking mechanism has a disjoint capacity budget. Under the joint model the maximizing losses on both routes can occur together. The adverse target group has 3,250 registered losses among 25,750 registered members after the compatible transfer of 750 loss cases. Putting all hidden losses in that group gives $3970/26470<15\%$ with 16 extra, and $3971/26471>15\%$ with 17. On the favorable record, period 1 therefore allows the exact-frequency certificate. For period 6 there is a compatible unsafe world. These statements compare possible populations after observing the same authorized configuration. Neither fraction estimates actual incidence.

The integer allowance can be used once as an outside loss cap for this cohort, alongside a separately valid registered and in-frame bound. A prefix monitor still incurs its own uncertainty. A limit spanning several batches cannot be charged afresh as evidence of vacancy in each batch. This example does not establish finite-sample power at the 16-loss boundary.

## What if the fallback displaces harm?

Suppose the fallback can itself cause up to $d$ other pre-booking losses per protected period, for example if switching modes temporarily delays a different service. The bounds below assume this route is independently capped, can occur alongside all display losses, and concerns distinct people in the adverse construction. For a schedule of $k$ protected periods add $kd$ to its worst-case display losses. This addition is conservative even with overlap. Sharpness uses the joint attainability assumption. The replay evaluates **every subset of the six periods**, including no fallback. For each cell it finds the smallest number of protected periods admitting any schedule within the 16-loss margin.

| Potentially invalid declarations | $d=0$ | $d=1$ | $d=2$ | $d=3$ |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1 | 1 |
| 1 | 1 | 2 | 4 | Infeasible |
| 2 | 3 | 4 | 5 | Infeasible |
| 3 | 3 | 4 | 5 | Infeasible |

With one potentially invalid limit and $d=1$, protecting periods 1 and 2 allows up to 13 display losses plus two displaced losses. Any single-period schedule allows at least $16+1$. If $d=2$, the best worst-case display totals at one through four periods are 16, 13, 11 and 8. Only at four does a schedule recover the margin, by protecting periods 1, 4, 5 and 6. At $d=3$ neither full substitution nor any partial schedule guarantees the cap under the one-error premise. Credible evidence about the impact of switching can therefore change the minimum intervention or rule out this entire family.

## Where the conclusion fails

If people can be harmed by a sign visible **before entering the booth**, an unconstrained number can see the same instruction without consuming another bounded display. Append any number of such people to either world while preserving the configuration and the entire registration history. They can all decline contact and belong to the same group. A 5% false-pass requirement in the unsafe worlds then limits passage on the original evidence to 5%. An unbounded queue harmed by waiting, a shared screen or persistent downstream effects can break the same premise. A hard independent multiplicity bound would change that calculation. No observed silence supplies one.

To challenge the conditional positive result, try to construct a service history satisfying the operational evidence while more than one previously unregistered person incurs the stated loss per display. Also check that suppressing the advisory mode still provides timely usable service. Evidence of another harm route changes the scope of the welfare claim even if every arithmetic check succeeds.

The [replay](prebooking.py) compares shortest paths and their attaining allocations with direct enumeration for all fault budgets, all 64 benchmark schedules and 1,728 small frames. These are author checks on fictional equipment, capacities and outcomes. Original text CC BY 4.0 and code Apache-2.0.
