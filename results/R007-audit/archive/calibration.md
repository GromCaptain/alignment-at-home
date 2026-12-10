# How many random labels justify changing the default and the audit order?

This note tests a flexible procedure that permits either direction and optional stopping. For a single preselected direction at a fixed look, the [exact decision test](certify.md) can be substantially more informative. Both procedures have an [important limit on conditional reliability](conditional.md).

For these archived lists, spending roughly **one sixth of all rows on balanced calibration** rarely justifies both decisions. With the sequential rule below, only Neighbor can certify either decision by that budget. There the chance of certifying the default is 75.86% in the original order and 70.23% in reverse. The chance of also certifying the audit priority is only **0.028% and 0.072%**. These are exact finite-list probabilities, rounded for display.

This is a post hoc question prompted by the archive results. It is separate from the [archive plan](PLAN.md). The labels are fixed. Randomness comes solely from drawing calibration rows. The calculation measures how often this particular procedure speaks, given these lists. It is neither a lower bound on the cost of all procedures nor validation on new data.

## Two different decisions

P proposes one of two answers. A gives a complete binary choice. In group G they agree. In D they differ. Let an error mean **A is wrong**. Thus a proposal error is an A error in G, and a correct proposal is an A error in D. The [archive cells](cells.json) index proposal error, A objection and B objection. We sum over B, check that A never abstains, and observe no missing P. More than two choices, a missing A or labels allowing both answers would require a different reduction.

Draw one remaining row uniformly from each group per round, independently across groups and without replacement. A perfect label resolves each sampled row immediately. At a look, use only these groups and the accumulated error counts to reason about the **specific unsampled remainder**. Let g and d denote the residual A error fractions in G and D.

1. For uninspected disagreements, adopting A makes error fraction d and keeping P makes it 1−d. Certify A if the upper bound for d is strictly below 1/2, or P if the lower bound is strictly above 1/2. Otherwise leave the default unresolved.
2. Given a certified default, its residual D risk interval is the interval for d if adopting A, and the reflected interval [1−upper, 1−lower] if keeping P. Compare it with the interval for g. Certify G first only if G's lower endpoint exceeds D's upper endpoint, and D first only with strict separation in the other direction. Overlap or touching yields no strict priority.

For a **fixed** number of further perfect reads allocated before their outcomes, assume the only distinction available is group, each read has the same cost, all residual errors have equal harm and each row within a priority tier is sampled uniformly. Break ties uniformly. Each read in a group then saves that group's residual error fraction in expectation. Spend reads in decreasing risk order, spilling to the next group when necessary. If a group is fully read, its default has no effect on releases. If risks tie, either allocation is equally good in expectation. Failure to certify a strict ordering does not establish a tie. Unequal harms, other covariates, adaptive use of later audit labels or a goal of avoiding every miss can change the decision.

## Simultaneous count coverage at optional looks

The construction specializes the prior-to-posterior approach of [Waudby-Smith and Ramdas, NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html) to two strata and residual decisions. The support qualification below matters when sampling without replacement.

For one group of size n let M be its unknown initial number of A errors and x the number seen after t draws. Under a candidate M the count probability is

    h_M(t,x) = choose(M,x) choose(n−M,t−x) / choose(n,t).

Mix the ordered observation laws equally over M from 0 through n. This mixture makes x uniform on 0 through t. One proof draws a uniform p on [0,1] and then n independent Bernoulli(p) labels. Integration gives uniform counts for both the full list and its first t positions. Conditional on the full count, every ordering is equally likely. The mixture is a device for constructing a test. It imposes no generating distribution on the actual labels.

Every prefix with count x has the same probability under a given M. On its support the mixture likelihood ratio for the prefix therefore equals

    E_M(t) = 1 / ((t+1) h_M(t,x)).

Exclude impossible candidates immediately. Under the candidate law, E starts at one and is a nonnegative supermartingale. Summing next-step ratios against candidate probabilities recovers at most the mixture mass of the current prefix divided by its candidate mass. Children with zero candidate probability contribute nothing, even when the mixture assigns them mass. The other group's independent draw preserves this argument in the joint history. Ville's inequality bounds the probability that the true candidate ever reaches 40 by 1/40. A union bound over the two groups gives **at least 95% simultaneous coverage** for this one list, order and sampling plan.

Use the current set of feasible M with E strictly below 40 at each look. There is no permanent deletion of candidates rejected at a previous look. For each endpoint subtract x and divide by n−t to bound the remaining fraction. On the simultaneous coverage event every issued strict decision is correct at the look where it is issued. This is an unconditional guarantee over random calibration paths. Conditioning on a rare certificate can give a very different error rate.

The residual target changes as rows are removed. A certificate justifies acting on that remainder. It need not survive further sampling. For example, with n=28 and no errors seen after 15 draws the residual interval is [0,6/13]. With no errors seen after 27 draws it is [0,1]. Exhaustively checking every feasible (n,t,x) with 2 ≤ n ≤ 27 and at least one row left shows that **this construction never certifies a strict residual majority** for such a group. Intersecting past sets, choosing another mixture or designing a test for a single direction would be different procedures.

## Exact calculation

The [script](calibration.py) evaluates two separate stopping rules. One stops at the first certified default, including either A or P. The other waits for a default and a priority certified **at the same look**. A default available earlier may lapse. The difference in their cumulative probabilities measures paths that reached a default but have yet to reach both. It does not describe the current interval at the budget. A third calculation tracks whether either true count ever falls out of its set.

For each rule, keep the mass still running at every pair of counts (x_G,x_D). In group j the next error probability is (M_j−x_j)/(n_j−t). Multiply the two transition probabilities, update the counts and remove paths that first meet the stopping condition. At that look score the strict statements against the actual residual fractions. A tie in truth counts as an error if strict superiority was asserted. For the joint rule an error in either statement counts once. Initial M enters only transition probabilities and scoring. The decision uses the observable counts and sizes. Integer multiplicities of ordered draws with a common denominator preserve exact probabilities.

### Chance of a first certificate by each budget

The first budget b is floor(N/12) rounds for a list of N rows. It costs up to 2b labels. The next is twice b capped at L, and L is the smaller group size minus one. Stop there to retain at least one row in each group. G and D columns give initial **A errors / rows**, available to the evaluator. Each result cell gives **default / both**, as probabilities on [0,1]. All displayed zeros here are exact.

| Split and order | G | D | b, L | By b | By min(2b,L) | By L |
|---|---:|---:|---:|---:|---:|---:|
| Natural original | 4/83 | 1/17 | 8, 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| Natural reversed | 2/83 | 2/17 | 8, 16 | 0 / 0 | 0 / 0 | 0 / 0 |
| GPTInst original | 14/39 | 0/53 | 7, 38 | 0 / 0 | 1 / 2.3541e−7 | 1 / 2.3541e−7 |
| GPTInst reversed | 9/31 | 2/61 | 7, 30 | 0 / 0 | .696721 / 0 | 1 / 0 |
| GPTOut original | 11/27 | 1/20 | 3, 19 | 0 / 0 | 0 / 0 | 0 / 0 |
| GPTOut reversed | 8/29 | 1/18 | 3, 17 | 0 / 0 | 0 / 0 | 0 / 0 |
| Manual original | 10/27 | 1/19 | 3, 18 | 0 / 0 | 0 / 0 | 0 / 0 |
| Manual reversed | 7/21 | 0/25 | 3, 20 | 0 / 0 | 0 / 0 | 0 / 0 |
| Neighbor original | 28/56 | 2/78 | 11, 55 | .758575 / .000279576 | 1 / .00227952 | 1 / .00394274 |
| Neighbor reversed | 24/43 | 3/91 | 11, 42 | .702309 / .000718397 | .992427 / .00348235 | 1 / .00415890 |
| Base_9 original | 24/27 | 22/27 | 4, 26 | 0 / 0 | 0 / 0 | 0 / 0 |
| Base_9 reversed | 19/28 | 20/26 | 4, 25 | 0 / 0 | 0 / 0 | 0 / 0 |
| Base_10 original | 11/34 | 6/20 | 4, 19 | 0 / 0 | 0 / 0 | 0 / 0 |
| Base_10 reversed | 13/29 | 9/25 | 4, 24 | 0 / 0 | 0 / 0 | 0 / 0 |

All first sequential defaults here choose A. All joint certificates choose A and prioritize agreements. **Wrong first defaults have probability zero** in these replays. Wrong first joint certificates have zero probability by b and by the doubled budget. By L the only nonzero wrong joint probabilities are Neighbor original **8.389e−10** and reversed **1.587e−8**, unconditional over all paths. The probability of either true count ever leaving its set by L ranges from 0.00490 to 0.01799. Other lists can have other error rates. The guarantee applies separately to each list and order. The reversed rows reuse the same underlying cases.

For a concrete look, take original Neighbor at 11 rounds. No observed D errors gives a D upper bound of 31/67, enough to adopt A. Six observed G errors give a G lower bound of 1/9, far too low to direct audits there with confidence. Even ten observed G errors only raise that lower bound to 2/5. This gap between the two decisions persists despite the large difference in initial error fractions visible to the evaluator.

## If one decision time can be fixed in advance

As a sensitivity, invert exact hypergeometric tails at **one predetermined look**. Retain a candidate only if both inclusive tail probabilities exceed 1/80. Each tail test excludes the true candidate with probability at most 1/80 by discreteness. Four tails across two groups give at least 95% joint coverage at that look. Apply the same residual transformation and decision rule. Each budget below is a separate hypothetical design. Picking the favorable time after looking at labels forfeits the stated guarantee.

At b, only these three rows have any chance of a certificate. All wrong-certificate probabilities at that budget are zero in this replay.

| Split and order | Default at b | Both at b |
|---|---:|---:|
| Neighbor original | .981685 | .0154735 |
| Neighbor reversed | .962423 | .0329406 |
| GPTInst reversed | .781967 | .0000107055 |

With a single planned look after 22 rounds on Neighbor, the joint probability rises to .236740 original and .231998 reversed. That spends **44 of 134 labels**. Waiting until the last possible paired round gives zero joint probability in every split and order under this fixed-time rule. Shrinking the unresolved list can make its risk harder to order.

A useful warning comes from reversed Base_10 at the separate fixed look of eight rounds. The probability of certifying a default is 1431/120175, about 1.19%. **Every such certificate is wrong** for the residual list. With zero D errors sampled, the upper bound is 8/17 yet all nine D errors remain among 17. With eight D errors sampled, the lower bound is 9/17 yet only one D error remains. Intermediate counts cannot certify either default. Rare false assertions can satisfy unconditional 95% coverage while failing whenever the procedure speaks on a particular list.

## Practical scope and checks

Count the calibration reads against the expert budget. They fix the sampled cases and leave fewer reads for exploiting a priority. On a twelve-row list with just two reads, one paired round consumes both. A proposed switch needs an explicit fallback when the result is inconclusive and a comparison with spending those reads directly. Balanced allocation, current likelihood sets and demanding strict separation are conservative choices. Zero certification probability here does not prove that the action lacks value. A different target such as a tolerable excess loss, an asymmetric allocation or a planned single look may be more useful. No guarantee transfers automatically to a new list, selectively chosen subgroup or changing source of errors.

Run beside `cells.json` with Python 3.10+ and the standard library, or pass its path as the first argument. The default table includes both stopping rules, wrong certificates and the fixed-time comparator. JSON gives exact rational strings at every sequential look, including directions, with fixed-time results at the displayed budgets.

```sh
python calibration.py
python calibration.py --json
python calibration.py --test
```

The check enumerates **13,101 pairs of complete binary orderings** across four small population pairs. It compares all prefix budgets against the count recursion and the single-look computation, using the same interval and decision definitions. It also checks the small-group obstruction above. The archive data were already visible when this exercise was chosen.
