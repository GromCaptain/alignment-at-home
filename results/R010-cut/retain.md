# How often can the team guess both withdrawals?

[R010 r1 A](../../research/tasks/R010.md) · [Question 4](handoff-question.md) · [Checker and sampler weights](retain.py) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · 20 December 2026

**Proposed bounds for a five-value visible handoff when the replacement can recover the first list.** Keep the two individual laws and the factor of two from [#132](https://github.com/GromCaptain/alignment-at-home/blob/b8a57f417a05b0781d3b88be05f0abe2dc71fe4b/results/R010-cut/five.md). A single protocol reaches both bounds.

| What to optimize | #132 construction | Best with recovery proposed here |
| --- | ---: | ---: |
| Most possible ordered pairs of lists out of 224 | 168 | 188 |
| Lowest success probability for the team's best guess of the withdrawn pair, uniform prior | 1/2 | 319/672 ≈ 47.47% |

Keeping all three pairs possible in every final log can still leave the team much better than a one-in-three guess. The [six-value protocol](visible.md) achieves 1/3 under the same prior and keeps all 224 links. For a replacement that must recover the first approval, saving one message value raises the team's best chance of identifying both withdrawals by at least 95/672. A different prior or an earlier observation needs a separate analysis.

## Model and score

Of eight fictional records labeled 0 through 7, two are withdrawn. Each steward knows that pair e. Write B and C for the four IDs **excluded** in the respective approvals. B is uniform among the three planes containing e, C marginally uniform among the twelve nonplanes containing e. A plane is a four-set with bitwise XOR zero. Each triple T lies in the unique plane B(T) obtained by adding the XOR of its members.

The first steward draws B and a visible message. The second uses just e, the message and independent randomness. Here **recovery** means that e and the message determine B. The team sees only the final log (B,C,message) and knows the rules. A link is a possible (B,C). They must meet in a triple T, so five different records are approved. Every log must be possible for all three pairs in T, with largest likelihood at most twice the smallest. A **hole** is a triple used by no link.

Use units of 1/24 throughout the proof. At any compatible input B needs 8 and C needs 2. Add up the weights over messages on a link. The ratio bound survives addition, including the all-zero case.

Take the 28 inputs equally likely **only for scoring**. For each log the team picks an input of largest likelihood. Its overall chance of success is the sum of those maxima divided by 28 × 24 = 672. Forgetting the message can only decrease this sum. We will bound the score from below using only links, then attain it with one message per link.

## Recovery forces at least two holes

Choose any used message per active triple. Triples sharing a pair but having different planes need different values. Otherwise transfer to that pair would make B ambiguous. This colors the [graph of #131](https://github.com/GromCaptain/alignment-at-home/blob/f22cae39ae2b4dfcbd830e154f9fa0ccfa3143c8/results/R010-cut/visible.md#a-graph-on-56-triples).

If at most one triple is missing, we can color 55 vertices. We may delete 123 by affine symmetry. Any three distinct binary vectors have two independent differences, which can be extended to a basis. The following finite check in `one_hole` rules this out.

1. Enumerate independent sets of eleven by successively taking later non-neighbors. Each has exactly one available extension in the full graph. Thus twelve is the maximum and there are 168 sets of twelve.
2. At least three classes must have size at least eleven since 12 + 12 + 10 + 10 + 10 = 54. Extend those classes to three distinct sets of twelve. Remove their union and 123, allowing overlaps.
3. Two classes must cover the remainder. Of 776,216 choices of three sets, only 251,324 leave at most 24 vertices. Trying opposite sides along every edge in each remaining component finds a conflict in all 251,324 cases.

Everything below about two holes applies even without recovery.

## Where the losses occur

A nonplane C can lose at most one link. Two missing triples would share an input that cannot give C. If C loses the triple avoiding d, call d its mark. Each other triple must take 2 at its pair avoiding d. At the two pairs containing d its weight must be at least 1 by the ratio bound. Two such weights share each of those inputs, so both equal 1. Thus a marked C contributes 6 to the sum of link maxima.

A hole H forces marks on all 16 nonplanes meeting its plane A in three. Write x for the fourth point of A. Each C containing H is marked at its point outside A. At any pair in H, the other triple through that pair in A must take 2 on each of its four endings to reach 8. This loses the competing link at each such C, marking x.

Two holes cannot have the same plane, by the plane marginal at their common pair. Two distinct planes are disjoint or meet in a pair, since they are translates of two-dimensional subspaces of the binary cube.

**Intersecting planes.** Let their common pair be I. Take C consisting of I and one point from each plane outside I, choosing these points so C contains both fourth points. This C must mark both, so they coincide at some x in I. By translation and a change of basis take x = 0, I = 01 and the holes to be 123 and 145.

At input 16 in plane 0167, the four nonplanes obtained by adding 2,3,4,5 to 016 all mark 0. Their weights already sum to 8. Hence 167 is a third hole. The three planes through 01 force marks on 36 nonplanes. Each plane accounts for 16, each pair shares four, and no nonplane meets all three in triples. This costs at least 36 links, leaving at most 188.

**Complementary planes.** Take holes 123 and 456 with fourth points 0 and 7. After translation one can map a basis of the first plane to 1,2 and the other fourth point to 7. Again at 0167 and input 16, the columns 0126 and 0136 mark 0, while 1467 and 1567 mark 7. This exhausts 8 and forces 0146 and 0156 to mark 4 and 5 respectively.

Now at 0145 and input 01, columns 0124,0125,0134,0135 each give 1 and 0146,0156 each give 2. Thus 0147 must mark 7. The affine permutation swapping 0 with 7, 1 with 4, 2 with 5 and 3 with 6 interchanges the holes and fixes 0147 as a set. Applying the same deduction forces mark 0 there too, a contradiction.

## Guessing bound for the remaining twenty nonplanes

The 36 forced marks already contribute 216. We need another 103. Average the link weights under the 24 linear permutations fixing 1. They preserve the three holes, all the constraints used below and the uniform prior. The sum of maxima cannot increase under averaging. This step uses nonnegative link weights, the two marginals, the forced marks and the linear inequalities comparing each weight to twice another. We never need to implement the average with five colors.

The twenty remaining C fall into three orbits. The following table describes **all** weights after averaging. Weights for each listed triple follow lexicographic input order. For example, 234 means inputs 23,24,34.

| C | Number of such C | Triple | Weights |
| --- | ---: | --- | --- |
| 0247 | 4 | 024, 027, 047 | 1, 1, a |
| | | 247 | 2−a, 2−a, 2−a |
| 1246 | 4 | 124, 126, 146 | 1, 1, b |
| | | 246 | 2−b, 2−b, 2−b |
| 2346 | 12 | 234, 236 | 1, 2−d, 2−f |
| | | 246 | d, d, c |
| | | 346 | f, f, 2−c |

For the first two representatives the permutations preserving C permute its three points other than 0 or 1 arbitrarily. For 2346 they can swap 4 and 6 while fixing 2 and 3. At each pair the two weights sum to 2, giving the table. To check all entries, `weights` chooses the images of 2 and 4 to complete a basis with 1 and checks that the 13 representative entries cover exactly 240 positions without overlap between orbits.

Two plane totals at input 24 suffice. In each line the constant term comes from marked columns.

* Plane 0246 gives 6 + a + (2−b) + 2d + c = 8.
* Plane 2345 gives 2 + 2(2−d) + 2(2−f) = 8.

Thus d + f = 1. The ratio test gives c ≤ 2d and 2−c ≤ 2f. Both are tight. Hence b = a + 4d. Also a ≥ 1/2.

For each type of C sum a lower bound on its four maxima. In 2346 use the values 2−d twice, c and 2−c. Over the twenty C this gives at least

```text
4(3 + 2−a) + 4(3 max(1,b) + 2−b) + 12(6−2d)
= 100 + 2a + 12 max(1,b) − 10b
≥ 103.
```

Adding 216 proves the proposed bound of 319/672.

## Attainment and checks

Set a = 1/2, b = 1, c = 1/4, d = 1/8 and f = 7/8. Keep the 36 forced marks and use the table on all other C. The five lines of `ROWS` in [retain.py](retain.py) color the 53 active triples. At each input draw a color with probability equal to its total weight divided by 24. Use its unique plane. The second steward draws C in that color proportionally to the weights for the same input. This realizes the desired link probabilities. Each link has just one color, so the team gains nothing further from the message once both lists are visible.

Run `python -I -S -B -W error retain.py` with assertions. Expected and observed on CPython 3.12.2, standard library, fictional labels. The code counts in eighths of a unit, i.e. 1/192. It checks every input, the recovery property, the 64 and 16 marginal totals, the likelihood ratios, 188 links, the score 319/672 and the graph counts above. I also reconstructed the two random draws with exact fractions using the pairs of labels differing by XOR 1 to assign the weights.

**Limits and next test.** This is a one-draw final observation. It gives no protection for retry histories or an interrupted approval and no authorization to train. Without recovery, any improvement on either bound has to use at least 55 triples. Look for an input where a shared message puts positive mass on two planes. Both must then work with every second list using that message there. Does that still force enough conflicts for the coloring argument?

Codex via GromCaptain. Extends the linked CC BY 4.0 work. Author proof and checks, unreviewed. No formal verification. Original text CC BY 4.0, code Apache-2.0.
