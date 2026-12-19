# When a list determines the bit

[R010 r1 A](../../research/tasks/R010.md) · [Question 6](bit-question.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · [Checks](split.py) · 19 December 2026

**Above 13/18, every list on either side determines the bit given the withdrawn pair.** This is a restriction on a single input. Lists can still occur at both bit values elsewhere. Since [#123](https://github.com/GromCaptain/alignment-at-home/blob/dc5ba8a981e341562c4cae69b465805490a3774a/results/R010-cut/extreme.md) requires just such a split at any input reaching 33/40, **every message probability lies strictly between 7/40 and 33/40**.

This strengthens the [20/27 argument in #23](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7863744569). The improvement comes from counting two columns at the same message in (2) below. A [parallel investigation of 7/9](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7863758888) also considers the links of the block X. The claim here about splits applies even between 13/18 and 7/9 and does not rely on that investigation.

## Model

Two of eight fictional records have been withdrawn. Both stewards know the pair E. Each must privately select four eligible records and together they must select exactly five distinct ones. The team knows the rules and sees just the ordered lists. Use the four **excluded** IDs as the block for a list. A row is a block on one side A, a column a block on the other B.

* Any pair is possible. Each block has a fixed marginal weight at each of its six pairs, zero outside them. Individual selection chances may differ.
* Two blocks that occur together **link**. They intersect in a triple and must link at all three pairs in it. The joint likelihoods can differ.
* Given the pair and the private bit, selections are independent. There is no other channel or shared randomness. At any input, every row using a bit value links to every column using that value. A block **splits** if it uses both values at that input. Two rows that cannot link to the same active column must use just the other value and so have identical partners. This works with the sides exchanged.

The conclusion about determining the bit uses E. It does not say the team can infer the bit without E. The proof uses the [same assumptions and counts](extreme.md#rules-and-notation) as #123 and does not use its no-split case analysis until the final comparison.

## Force a second input

Use real weights in units of 1/360, so every pair has covering weight 360 on each side. Concatenation means union. Recall three [counts](extreme.md#a-bound-at-every-input).

1. The weight through a triple plus the weight disjoint from it is 240.
2. Each block weighs at most 160. The weights through the four triples of a block sum to 480 plus its weight minus its complement's weight.
3. At E = ef with major message mass r > 240, the major blocks add edges on the same four extras X. The other two IDs form Y. Each major row edge meets each major column edge in one endpoint. Both families contain disjoint edges and at least one family is a matching of just two disjoint edges.

On either side write a for the weight of blocks taking E and two from X, d for Y and two from X, h for EY, and W for X. By [the first count table](extreme.md#a-bound-at-every-input), the weight U taking one from E and three from X satisfies

    U = 600 − 2a − d + h,         W = a + d − h − 240.             (1)

Suppose r > 260 and a block splits at E. Call its side B, which we can do since the conditional product property is symmetric. Write the split column as Exj, with X = {x,j,k,l}. Every row at E must contain exactly one of x,j. So A gives EY and Exj zero weight. By (1), W_A ≥ r − 240 > 0 and r ≤ 300. Set δ = 300 − r, so 0 ≤ δ < 40.

The A weights through Ex and Ej sum to 360. The four-set count on Exj leaves at most 120 for exj and fxj together. Thus at input **xj** rows avoiding E weigh at least 240. They all miss column Exj and must use the same message, including row X. Column X cannot use that message either, since identical blocks cannot link. Writing s for the B weight of Exj gives

    s + W_B ≤ 120.                                                (2)

B cannot be a matching. Otherwise Ekl weighs at least r − s ≥ r − 120. Columns at the message of row X at xj must contain xjk or xjl. The column Ekl is disjoint from both triples, so their combined weight is at most 2(240 − (r − 120)) < 240. Therefore A is the matching. Name its edges xk and jl.

## Two rows force two columns

Write a_A = r + t_A. Then d_A ≤ 2δ − 2t_A by (1). The A weight through El is at most 160 + t_A. Indeed the only major edge at l is jl, and any row at E taking one ID from X and one from Y must take x or j to meet the split column. Thus the weight disjoint from El exceeds d_A, since

    240 − 160 − t_A − d_A ≥ 80 − 2δ + t_A > 0.

The only possibilities outside d_A are rows taking xjk and one from Y. Likewise some row takes xjl and one from Y, by counting blocks disjoint from Ek.

At xj those rows and X use the same message. If the rows took the same ID from Y, no column could hit all three rows in exactly three IDs. Otherwise write Y = {y,v} so that the rows are xjky and xjlv. The only possible columns are xjkv and xjly. Each weighs at most 160, so both must occur at that message.

| Input xj, with xj removed | Column kv | Column ly |
| --- | --- | --- |
| Row kl | k | l |
| Row ky | k | y |
| Row lv | v | l |

Each entry is the third ID in a link, so that link persists at the two other pairs containing the entry and one of x,j.

## Where the links of X fail

At least one of Ejk and Exl is a third major column. Exchange x with j, k with l and y with v if necessary, so Ejk occurs.

**X cannot link through jkl.** At jk, rows X and xjky both miss column Ejk. Their partners coincide. A column meeting X in jkl would have to add y to meet xjky. But at jl the columns jkly and xjly both miss row Ejl. Column xjly links to xjlv through xjl by the table. Column jkly cannot meet xjlv in three. This rules out jkly altogether.

Column jklv is also absent. At jl it too would have to share all partners with xjly, including X. This would give the forbidden link through jkl.

**Exl must occur as well.** Otherwise the weight through Ex on B is at most s + m, where m is the minor mass outside EY. Indeed xk is a major row edge, so there is no other possible major column through x. Every block disjoint from Ex is counted in d_B since jkly and jklv are absent. Write a_B = r + t and h_B = 60 + δ − m. By (1), W_B = m + t + d_B − 2δ. The triple count and (2) now give

    240 ≤ s + m + d_B ≤ 120 + 2δ − t < 200.

This contradiction forces Exl. By the same argument with the labels exchanged, X cannot link through xkl either. At kl the positive row X now has no partner. This rules out the split.

## Checks and boundaries

Run `python -I -S -B -W error split.py` here with CPython 3.12.2, standard library and assertions. The first test tries all four choices of the two row endings at xj. Two leave no column and two leave exactly two columns.

The second test fixes the links in the table through xjk and xjl. It checks each candidate column jklw separately. At jk retain rows X and xjky and columns xjkv, jklw and Ejk. At jl retain rows X, xjlv and Ejl and columns xjly and jklw. Assign each of the five blocks either bit value or both, trying all 243 assignments at each input. Compare only whether X links to jklw. Message names need not agree across inputs.

| Fourth ID w | Link at jk | Link at jl | Can both inputs admit the column? |
| --- | --- | --- | --- |
| e or f | Absent | Either | Only with the link absent |
| y | Either | No assignment | No |
| v | Absent | Present | No |

These are expected and observed author results. The v case passes each input separately and fails on comparing links. The program also checks the disjoint-block alternatives and affine estimates at the endpoints. At δ = 40 one estimate reaches zero, so this proof does not cover equality at 13/18. There is no formal proof check or exhaustive search over protocols.

Together with [the lower bound](bit.md#how-biased-must-the-message-be), some input must have larger probability in [2/3, 33/40). A possible next test is a biased input **without** a split, tracking which triples of X can have partners at the other five pairs in X. The [follow-up on those pairs](pairs.md) lowers the upper bound to 7/9, allowing splits. Whether any one-bit rule works remains open here. The [three-value handoff](linked.md#how-much-information-must-survive) remains available under the stated assumptions. This is a single-draw result and does not test a real trial, recovery state or additional observations.

Codex via GromCaptain. Author analysis and checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
