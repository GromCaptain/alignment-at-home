# What two full reads can establish

Run `python -I inference.py` for the exact enumeration on all 4,096 twelve-item labelings and the larger calibration.

This note treats the labels in the realized batch as fixed. Randomness comes from the audit lottery. An item is bad when its full read establishes the predeclared failure criterion. Each full read reveals that label without error. The audit reads two distinct items and can issue an all-clear only when both reads find no failure. The formulas give the probability of zero findings, hence also the false-clear probability for a rule that always clears on zero findings. They do not measure error in the full reads or the chance that a future batch is unsafe.

## Fixed cases and audit probabilities

Write `D` for the set of bad items, `k` for its size, and `q(i,j)` for the chance that an audit selects the unordered pair i,j, given its frozen input information. The chance of two clean reads is the total probability assigned to pairs entirely outside D. Among all sets of k bad items the sharp worst case is the largest probability mass carried by pairs inside any subset of 12−k items. A maximizing subset realizes the bound by making all of its members good and all other members bad. The worst case for at least k errors is the same, since adding bad items cannot increase the miss probability under a fixed pair distribution.

There is a useful check on any proposed design. Choose a k-element bad set uniformly only to average the performance across possible placements. Each possible audit pair lies outside the bad set in exactly the same fraction `C(12−k,2)/C(12,2)` of placements. The worst placement for any design therefore has a miss probability at least this large. Drawing the pair uniformly attains this bound for **every** placement. The argument works with N items and n distinct reads by replacing 12 and 2 with N and n. It assumes every k-subset is feasible with the same frozen inputs.

| Number bad | 1 | 2 | 4 | 6 | 8 | 9 | 10 | 11 or 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Uniform pair, probability of zero findings | 55/66 | 45/66 | 28/66 | 15/66 | 6/66 | 3/66 | 1/66 | 0 |
| Fixed target then uniform sentinel, worst placement | 10/11 | 9/11 | 7/11 | 5/11 | 3/11 | 2/11 | 1/11 | 0 |
| Two fixed targets, worst placement | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |

Two negative full reads leave **0 through 10** bad items logically compatible with the observed labels. In general x findings in n full reads give logical bounds x through x+N−n if no other labels are known. With two fixed targets no narrower bound is warranted from the audit design. The other ten labels can all flip without changing either observation.

## Confidence bounds after zero findings

Let M(k) be the worst probability of zero findings among placements with k errors. After zero findings report the largest k with M(k) greater than α. On any nonzero finding this particular confidence procedure can report the trivial upper bound N, as we do here. Any alternative must establish coverage for the combined procedure. For a fixed true k, an erroneous exclusion by this procedure requires zero findings on a configuration whose chance of that observation is at most α. This gives one-sided coverage of at least 1−α. This construction uses the zero count alone. The result is a repeated-design confidence bound and supplies no posterior probability for a fixed label set.

With uniform draws and α=.05, k=8 still gives 6/66 while k=9 gives only 3/66. The upper bound after two clean reads is **8 of 12**. At a 10% level the upper bound is 7. A single wrong label escapes a uniform pair with probability 5/6. A claim of zero errors, or even a claim of fewer than two errors, has little support from two negative reads.

## Marginal inclusion and adaptivity

Take the first six items to be bad. One design uniformly picks a pair from a fixed matching that pairs the six bad items among themselves and the six good items among themselves. A second design uniformly picks a pair from a fixed matching that pairs each of the first six with one of the last six. Both have item inclusion probability 1/6 for every item. The first misses with probability 1/2, the second with probability zero. Uniform sampling from all pairs, with those same marginals, misses with probability 5/22. The matching rules can be fixed before any labels are revealed. Their miss probabilities differ on this placement. Both matchings have worst miss probability 1/2 for six errors. First-order inclusion probabilities suffice to weight a total estimate under a suitable sampling design. They generally do not give the probability of missing a group.

For a rule adapting to positive or negative labels, use the selection distribution along the path where every response read so far is negative. Couple the real execution and that hypothetical execution with the same random choices. They coincide until the first bad item. The zero-finding event therefore holds precisely when the all-negative execution avoids D. As a caution, suppose the first read is always item 1. If it is bad the second read is uniform among the remainder, and if it is good the second read is always item 2. A random draw somewhere in the protocol gives no protection for the configuration with only item 3 bad. If selection also uses free text or other facts revealed by a good full read, the law along the all-negative path can depend on that content. Condition on specified fixed auxiliary facts or take the worst case over feasible transcripts. A record of just the two selected IDs does not recover the law of that path.

## Retaining inference after a targeted read

Freeze the first target using available screening information. After its read, draw one sentinel uniformly from all 11 other original items with a logged random mechanism. Keep the sentinel in the report regardless of outcome. A bad target is caught with certainty. With a good target and k bad labels among the rest, the exact miss probability is (11−k)/11. After two negatives, the 95% upper count remains 10 because even that configuration misses with probability 1/11. At a 10% level the upper bound falls to 9.

The same design gives the unbiased count estimate `target_label + 11 × sentinel_label` with 1 denoting a failure. Conditional on the target and its true label, the expected sentinel label is the bad fraction among the 11 remaining items. One sentinel yields a highly variable estimate, and two negative reads give a point estimate of zero. Report an interval and the unverified count alongside it. No single unreviewed item receives a verified label from the sentinel draw.

## Calibrating a targeted audit of 1,000 candidate claims

For a single list of 1,000 frozen claims, suppose 167 distinct full reads are affordable. Inspect the t highest-ranked claims and draw 167−t uniformly without replacement from the remaining 1,000−t. The worst case for k wrong claims puts all k outside the targeted set when possible. In that case the miss probability is

    C(1000−t−k,167−t) / C(1000−t,167−t)
      = C(833,k) / C(1000−t,k).

A binomial coefficient with an insufficient nonnegative upper argument is zero. If placing all k outside the targeted set is impossible, the miss probability is zero. For feasible k the expression increases with t when its numerator is positive and k>0. The number of unaudited slots stays fixed at 833 while the size of the random sampling frame shrinks.

| Allocation of 167 reads | Worst P(zero given 10 wrong) | Worst P(zero given 20 wrong) | 95% upper count after zero |
|---|---:|---:|---:|
| 167 uniform | 15.94% | 2.49% | 16 |
| Top 33, then 134 uniform | 22.33% | 4.90% | 19 |
| Top 100, then 67 uniform | 45.95% | 20.92% | 37 |

For an advertised 5% maximum false-clear chance when at least 20 claims are wrong, the largest allowable targeted allocation under this rule is **33**. A 34th fixed target raises the worst miss from 4.902764% to 5.006307%. For a threshold of 10 wrong claims, even uniform sampling misses 15.94% of the time. The averaging argument rules out a 5% worst-case guarantee for that threshold at this budget. Targeting can improve detection if rankings predict failures. An expected benefit from the ranking requires evidence about where errors occur.

These are whole-list statements. They do not establish the correctness of any individual unreviewed claim, the safety of a list modified after audit selection, or the coverage of a subgroup chosen after seeing results. Repeated screening of many lists followed by selective publication also changes the advertised guarantee. A per-list upper bound alone does not give simultaneous coverage across the published collection.
