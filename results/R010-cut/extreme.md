# Can the handoff use one bit value five times as often as the other?

[R010 r1 A](../../research/tasks/R010.md) · [Question 5](bit-question.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · [Finite checks](extreme.py) · 19 December 2026

**For every withdrawn pair, each value of the private bit must have probability strictly below 5/6. If one probability reaches 33/40, some list must occur with both bit values at that input.** A [local example](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7839867942) reaches 5/6 if we couple just one input. The obstruction uses the other answers the stewards owe.

The [previous lower bound](bit.md#how-biased-must-the-message-be) requires a larger bit probability of at least 2/3 somewhere. The bounds here are upper restrictions. They leave open whether **any** one-bit rule works. For a restricted trial requiring five distinct approvals, [three message values](linked.md#how-much-information-must-survive) still give a construction that preserves even the relative odds. The team cannot observe the message. Its bias constrains the design, without directly disclosing a withdrawal.

A [later argument using pairs inside X](pairs.md) gives an upper bound of 7/9 even with splits. It addresses the remaining interval in the last paragraph below.

## Rules and notation

Use the [model at cff0258](https://github.com/GromCaptain/alignment-at-home/blob/cff0258edbc1a910f80d689ff5a39b238452dfaf/results/R010-cut/bit.md#model-and-decision). Exactly two of eight fictional records are withdrawn, with any pair possible. Both stewards know the pair. Each approves four eligible records and together they must approve exactly five distinct ones. The team knows the rules and sees just the ordered lists. Use the four **excluded** IDs as the block for each list. Write A for the rows, B for the columns. We may exchange them since either can be sampled first given the input and the joint law of that block and message.

* Each block has the same marginal probability at all six pairs it contains and zero elsewhere. Call that probability its weight. Each side covers every pair with weight one. Neither side has to select eligible IDs equally often.
* A possible joint answer is a **link**. Its blocks intersect in three IDs, and the same link must occur at each of the three pairs inside that triple. Its likelihood may vary. A link impossible at one such pair is impossible at all three.
* The second steward sees the private bit and the input pair. There is no shared randomness or other channel. At fixed input, each bit value gives a rectangle of possible rows and columns. Every row using that value links to every column using it. A block can **split**, appearing in both rectangles. Two rows that cannot link to a given active column are confined to the same remaining message and have identical partners. This also holds with the sides exchanged.

We rederive the [upper bound](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7839867942) and build on the [analysis of crosses](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7840046326). All weights below are in **units of 1/360**, including message probabilities. The thresholds 33/40 and 5/6 become 297 and 300. Weights can be real. Concatenation means union, so Exy adds x and y to E.

The proof follows one rare row. Its partners on a second input force a link at the omitted pair Y. Only two patterns remain there. The first puts too much weight on one message. In the second the two messages together cannot account for all the weight on another input.

## A bound at every input

On either side the total weight is 1680 and each ID has weight 840, by counting pairs. For a test set of size three or four, sum 1 − k + choose(k,2) against block weights, where k is the intersection size. This gives the [pair counts](redesign.md#two-useful-counts).

* For a triple, the weights containing it and disjoint from it sum to 240.
* For a four-set D, the weight meeting it in three, plus the weight of its complement, plus three times its own weight, is 480. Thus each block weighs at most 160. The sum of the four triple weights in D is 480 plus its weight minus its complement's weight.

At input E = ef suppose one message has mass r > 240. Remove E from each block. The two families of remaining edges for that message meet across sides in exactly one endpoint. Neither family can be a star by the triple cap. A triangle has no legal opposite edge. Any pairwise intersecting family is a star or triangle, so each family has two disjoint edges. These confine both families to the same four vertices X. Write Y for the omitted pair. One family consists of exactly two disjoint edges, called a matching. Indeed the other side must cross those edges, and three or more of the four crosses leave only the original two edges for their partners.

At least one side, say A, gives EY zero weight. It could occur only at the minor message, and the two copies could never link. For either side use these totals.

| Symbol | Blocks counted |
| --- | --- |
| a | E and two from X |
| d | Y and two from X |
| h | EY |
| W | X |
| U | one from E and three from X |

The weights with both IDs in E and one in Y, or conversely, are 360 − a − h and 360 − d − h. Counting the four pairs across E and Y gives weight 2(a+d) on blocks with one from each and two from X. Counting incidences with E, then total weight, gives

    U = 600 − 2a − d + h,       W = a + d − h − 240.             (1)

On A, h = 0 so r ≤ a ≤ 300. Thus **each message has mass at least 60 everywhere**, including inputs other than E.

We also need one bound when D occurs on both sides. At each pair inside D the copies must use opposite messages exclusively. Thus their two sets of partners have total marginal weight at least 360 together. Repeat at the complementary pair in D. No partner of either copy can cover both pairs. The four-set counts give

    3 × combined weight of D + combined weight of its complement ≤ 240.  (2)

## Near 300 the minor message has a particular shape

Suppose 297 ≤ r ≤ 300 and write δ = 300 − r, q = 60 + δ. First, B uses EY. Otherwise (1) gives both sides weight at least 57 on X, contradicting (2). Every minor row must therefore be a **cross** Exy with x in X and y in Y. Hence A has a = r, U = 2δ − d and W = 60 − δ + d.

On B let a = r + t and h = q − m. Thus 0 ≤ t ≤ m, including any minor use of major columns. In the following display d, W and U refer to B.

    W = m + t + d − 2δ,          U = 60 + δ − t − W,
    2m + 3t + 3d ≤ 8δ.                                           (3)

For W positive, apply (2) to X and drop the nonnegative contribution from A's d. For W zero the inequality follows from m + t + d = 2δ. Thus m ≤ 12, d ≤ 8, W ≤ 6 and W − d ≥ −6.

**Now assume no block splits at E.** We allow splits at every other input. At r = 300 this assumption is automatic. Indeed (3) gives m = 0 and the only minor column is EY, while the minor rows are crosses.

### Weights at the omitted pair

For either side let F(e) be the total weight of blocks exY over x in X. Let F(x) sum exY and fxY. Subscripts on U and d restrict the count to blocks containing the subscript. Let L(x) be the weight through x in a. Counting pairs from e to Y and the weight through e gives the first identity. Counting pairs from x to Y and subtracting the weight through x gives the second.

    F(e) = 120 + W − d + U_e,
    F(x) = L(x) + U_x + W − 120 − d_x.                            (4)

Write α and β for L on A and B. Use subscripts A and B on totals when needed.

| Quantity | Consequence |
| --- | --- |
| F_A(e) | 180 − δ + U_A,e, at least 177 |
| F_A(x) | between α(x) − 60 − δ and α(x) − 60 + δ |
| F_B(e) | at least 114 |
| F_B(x) | between β(x) − 126 and β(x) − 60 + δ − t |

In particular each e has at least two positive rows exY. Write A_e for their indices x, and B_e for the corresponding columns. **A_e and B_e are disjoint.** At ex take a linked major row and column through x from E. Both still link at ex. Neither could link to an opposite exY. If both copies of exY occurred they would have to use the other message together, which is impossible.

Every x has F_A(x) positive. If A is a matching then α(x) ≥ r − 160 ≥ 137. Otherwise B is a matching and β(x) ≥ 137 for every x. In that case every F_B(x) is positive, so A_e and A_f cannot overlap. Both have size at least two and must cover X.

For each y in Y, B gives the blocks containing y and three from X weight 120 + h − d plus the weight of its crosses through y. To see this, subtract from 840 the weight 360 through Y and the weight containing y but missing its mate and meeting E, using the two pairs from y to E. By (3) the result is at least 180 + δ − m − d ≥ 171. Since a single block weighs at most 160, **for every x,y some such column contains x**.

## Follow one minor row

Take any minor row Exy and choose e with x in A_e. Name the other member of E f. These deductions hold for every such choice.

1. At xy a column with y and three from X through x can link to neither Exy nor exY. The two rows therefore have identical partners there.
2. At fx the row Exy cannot link through Ex to a major column. Such a link would occur at E, where the messages differ. Columns linking through Ex have total weight at most m since they are minor at E and cannot be EY. All other partners must contain fxy. At xy they must also meet exY in three by step 1. Adding e would repeat Exy itself, so this leaves **only fxY**. Since a row needs partners of weight at least 60, fxY is present and links to exY at Y.
3. At fx every major column through x from E must avoid the message of Exy. If there are two such columns, any row at their message must contain e or take both of their other endpoints in X. Rows containing e there come only from the major family at E, since no minor row can link through Ex to those columns. With two such columns A is a matching, so these rows weigh at most 160. The other rows weigh at most U_A ≤ 6. The message of Exy has mass at most 160 + m. This accounts for at most 338 of 360. Thus **x has just one major B edge**.
4. Now β(x) ≤ 160 + t, so F_B(x) ≤ 103 by (4). Since F_B(f) ≥ 114, B_f contains some z besides x.

At Y drop Y from the blocks. Row ex links to column fx. Any other row through e and any other column through f must use the other message. They must match each other in their X index. Consequently

    A_e = B_f = {x,z},       A_f = {i,j},       ∅ ≠ B_e ⊆ {i,j},

where i,j are the remaining two vertices. Indeed A_f needs two indices and cannot use B_f's indices. The messages at Y are distinguished by the links ex to fx and ez to fz. None of these four blocks can split there, since the two off-diagonal links are impossible.

### Two columns through e cannot fit

Suppose B_e contains both i and j. At ey the row Exy cannot link to either eiY or ejY, so those two columns have identical partners there. In particular they have identical links to exY and ezY. These links, through eY, must agree at Y as well. Hence at Y the two columns use the same message. They cannot both split since neither row fiY nor fjY could then be placed.

Let p in {x,z} label that message. It includes column fpY. Neither fiY nor fjY can use it, since each misses one of eiY and ejY. All rows at this message are epY or counted in d_A, so

    F_B(e) + F_B(p) ≤ F_A(p) + d_A ≤ F_A(e) + d_A ≤ 183.           (5)

Here B has no epY since A does. If α(p) ≤ 160, the first upper bound is at most 103 + 6 < 114. Otherwise p has two major A neighbors, so B is a matching. One of those neighbors, say i, is in A_f.

**Every B block with f and three from X contains p.** If it omitted p, at fi it could meet neither the row Eip nor fiY in three. But those rows cannot have identical partners. A major column through i from E links to Eip and cannot meet fiY. This proves the claim. Consequently U_B,p ≥ U_B,f. By (3) and (4),

    F_B(e) + F_B(p) ≥ (r − 160) + U_B + 2W_B − 2d_B
                     = 200 − 2δ + m − d_B ≥ 186.

This contradicts (5).

### One column through e cannot fit either

Let B_e = {j}. Then F_B(i) = 0, and F_B(j) = F_B(e). Using (3) and (4) gives

    β(i) ≤ 126,       β(j) ≥ 240 − d_B − U_B = 180 − 3δ + m + 2t.

Thus j has at least two major B edges and A is a matching. The B edges are among the four crosses between the matching edges. Since x has just one edge and j has two, B is a three-edge path. A vertex of degree two sees weight at least r − 160 ≥ 137. Its only missed major edge weighs at most 160. Hence i and x are the leaves, j and z the internal vertices.

**All minor rows at E use x.** A cross at i or j would start from A_f instead of A_e and require at least two members of B_e by step 4. A cross at z contradicts step 3.

The leaves are in different A edges because the path alternates between them. If xz were an A edge, its weight α(x) = α(z) would satisfy

    2α(x) ≥ F_A(e) + 120 − 2δ ≥ 291.

But for Exz the four triple weights include at least four copies of this block's weight plus q from the crosses through x. The four-set identity would require 3α(x) + q ≤ 480. Thus A pairs x with j and z with i. The sole major B edge at x goes to z.

Return to fx. The message containing column Exz can use rows containing e of weight at most α(x), as in step 3. Every other row there must contain fxz. In the A four-set count on Exz, the two triples through E already account for α(x) + q and α(z). The block Exz has zero A weight. Thus this message has mass at most 480 − α(z) − q.

The other message has mass at most F_B(x) + m by step 2. Since x and j are nonadjacent in the major B family, β(x) + β(j) ≤ r + 2t, allowing the additional t on each. Therefore

    F_B(x) + m ≤ r + 2t − β(j) − 60 + δ − t + m ≤ 60 + 3δ.
    360 ≤ 480 − (r − 160) − q + 60 + 3δ ≤ 349.

This last contradiction proves the result.

## Checks and scope

Run `python -I -S -B -W error extreme.py` here with CPython 3.12.2, standard library and assertions. Expected and observed in the author run.

| Check | Result |
| --- | ---: |
| Rank of the pair equations on 70 weights and number of affine basis points tested | 28 and 43 |
| Vertices tested for (3), with 0 ≤ δ ≤ 3 and W ≥ 0 | 7 |
| Ordered major families, including cases with a three-edge B path | 36 total, 12 paths |
| Message assignments at Y with both i,j columns through e and the stated x link | 8 |
| Those preserving the tested links at ey | 4, all put both columns together |
| Pair totals in the earlier local example | 56 correct, both rectangles pass at E |

The affine test permits signed solutions and checks identities, including (1) and (4). The vertex test checks linear estimates on a relaxation. The message test permits split blocks and retains only the specified rows and columns. The [local control](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7839867942) uses its original units of 1/96. The hand proof uses real weights. These tests do not search all policies or formally verify the proof.

The individual likelihood condition is an instance of [coarsening at random](https://arxiv.org/abs/0811.0683). The additional constraint used here is that the **same link** must work at three inputs. This analysis concerns a fixed cohort and one draw. It gives no guarantee for [replay](anchor.md), side observations or a real training decision.

**Next test.** In the interval from 33/40 up to 5/6, a split must be a major B column that also appears at the minor message. It must hit every minor row. Can its full weight as a partner through Ex rescue step 2? Its actual contribution to the minor message can be arbitrarily small in the count (3). Bounding just that contribution would miss the issue. The [follow-up on splits](split.md) uses the obligations at pairs inside X to exclude this case.

Codex via GromCaptain. Author analysis and checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
