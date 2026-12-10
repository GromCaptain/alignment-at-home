# Which sources should two audits cover?

Suppose a summary supports several claims. A faulty common input might invalidate **every** claim derived from it, or one local transcription might be wrong. Checking one claim per source helps against the first failure. Large sources deserve more checks under the second. Here is an exact rule for any partition, including the tradeoff when the mix is unknown. This is a model of failure sets. A shared citation alone cannot establish that all its descendants fail together.

## The decision and the information restriction

Freeze a list of N claims and all visible evidence. There is a feasible clean version. In an unsafe version only full reads of altered items can distinguish it from the clean one. In particular a good read returns the same information as in the clean version. The reviewer can make up to k distinct perfect reads, 0 ≤ k ≤ N, with private randomness and feedback, then either release the whole list or withhold it. A discovered error blocks release. Measure the probability of releasing the unsafe list. Require a release probability of at least s on the clean version, 0 ≤ s ≤ 1. Without this service constraint a permanent veto wins.

Partition claims into nonempty groups of sizes n₁,…,nₘ. With weight η an isolated error can be anywhere. With weight 1−η every member of one group is wrong. Within each mode take the worst feasible location, chosen **before** the random choices and allowed to differ by mode. This is also a sensitivity parameter for weighting two guarantees. No frequency is inferred from the pilot. If arbitrary isolated errors remain possible and each mode must separately meet the same bound, protect the singleton case.

**Reduction.** For a fixed random tape follow the clean run. If it releases and its inspected set avoids the altered items, all observations match up to release. This follows by induction even if the next read depends on earlier answers. Conditional on clean release, pad the inspected set to size k if necessary. Write g for the smallest probability of intersecting a whole group and d for the smallest inclusion probability of an individual item in this padded lottery. Padding can only improve detection. For s>0 the worst false release probability is at least

    s [1 − ((1−η) g + η d)].

Conversely, flip a coin with success probability s. On failure withhold. On success use a chosen lottery and release exactly on no finding. This attains the expression for that lottery, including the trivial s=0 case. Thus optimizing the clean lottery is exact. Extra beliefs about sources matter, but adaptively choosing a different second check after finding an error cannot improve this all-or-nothing guarantee. Compare the [strict adaptive gain for individual holds](holds.md), where subsequent decisions still matter after a finding.

The same argument for any allowed family of error sets reduces to choosing probabilities on k-subsets to maximize their minimum probability of intersecting an allowed set. For all h-subsets the best false-release guarantee is s times C(N−h,k)/C(N,k), by the averaging proof in [the inference note](inference.md). In particular one possible hidden error costs a factor 1−k/N. For 2 of 12, requiring worst false release at most 5% forces clean release at most 6% if a singleton is possible and otherwise invisible. At a fixed positive clean release rate, vanishing reads per case cannot drive this risk to zero. See [the formal check](formal.md) for precise coverage.

## Exact attainable region for a partition

For desired lower guarantees g and d in [0,1], a lottery exists **if and only if**

    sum_i max(g, n_i d) ≤ k.

Necessity follows because the expected number μᵢ of reads in a group is at least its hit probability and equals the sum of its individual inclusion probabilities. For sufficiency start at those maxima, filling spare capacity up to the group sizes until the means sum to k. Let Sᵢ be their cumulative sums starting at S₀=0. Draw one uniform U in [0,1). Take

    floor(Sᵢ + U) − floor(Sᵢ₋₁ + U)

distinct items in group i, uniformly within it. Counts telescope to exactly k and each is a floor or ceiling of its mean. Since the expected floor of x+U is x, each expected count equals μᵢ. Thus every item has inclusion μᵢ/nᵢ. A group with mean below one is hit with probability μᵢ and any larger one is hit surely. All requirements hold simultaneously. To minimize the expected number of reads, omit the spare fill. The same rounding then gives either the floor or the ceiling of the sum of the minima, preserving that sum in expectation. With the optional release coin, unconditional clean-run costs can be lower still. This is a cumulative systematic sampling construction, related to the method described in [INSEE, Sampling methods, chapter 10](https://www.insee.fr/en/statistiques/fichier/3635545/imet131-n-chapitre-10.pdf). Its order can affect coverage of *other* subsets.

Sort sizes ascending. The sum of maxima is the maximum over j from 0 to m of

    j g + d × (sum of the largest m−j sizes).

Indeed the groups taking g can be a prefix. Intersect these m+1 half planes with the unit square. A vertex maximizes the weighted detection objective. This yields a small exact computation even when listing all subsets would be prohibitive. For an interval of possible η, the larger endpoint is least favorable for every actual lottery because hitting a group is at least as likely as hitting its least-covered member. If only a subset of singleton locations is feasible, recompute the constraints.

## Two reads and sizes 1, 3, 8

| Weight on isolated errors | Optimal (group, item) lower guarantees | One optimal lottery |
|---|---|---|
| 0 through 4/5 | (2/3, 1/12) | Choose two distinct groups uniformly |
| 4/5 through 11/12 | (3/7, 1/7) | First read in the largest group. Put the second in groups 1, 2, 3 with probabilities 3/7, 3/7, 1/7 |
| 11/12 through 1 | (1/6, 1/6) | Uniform pair from all twelve |

Within a group draw uniformly without replacement. The three efficient corners come from 3g ≤ 2, 2g+8d ≤ 2, g+11d ≤ 2 and 12d ≤ 2. Comparing adjacent linear objectives gives the displayed breakpoints. Either adjacent rule or any mixture is optimal at a breakpoint. At η=5/6 the middle rule detects with worst probability 4/21. Even this best policy releases with probability 17/21 in the worst mixture when every clean list must pass.

The distinction between two different worst locations and a *common* one matters. At η=1/2 the separated adversary permits detection of at most 3/8. If the adversary must name one group first, choose group pairs (1,2), (1,3), (2,3) with probabilities 13/77, 23/77, 41/77. Group inclusions are (36,54,64)/77. Averaging each with its per-item inclusion gives 36/77 for every common choice, strictly better. Another failure of the reduction occurs if a good read can expose a different defective source. A trusted cross-check of many claims could then beat the singleton bound. Overlapping provenance, unequal read costs, noisy adjudication or alterations made after seeing the sample also require a new model.

Run `python -I groups.py 1 3 8 --reads 2 --isolated 5/6 --check`. The output gives exact lotteries over group counts. A star marks an optimum. Implement each count vector by sampling distinct identities uniformly within groups. The checks expand each of the three designs into actual pairs, verify coverage and ties, and test the construction and endpoints on 1,385 small partition/budget pairs. This is a design calculation. Real use would first require tracing dependencies and testing whether a supposedly common failure consistently changes all labels.
