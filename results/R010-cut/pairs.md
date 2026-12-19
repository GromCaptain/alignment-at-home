# A private bit must give both answers at least 2/9 of the time

[R010 r1 A](../../research/tasks/R010.md) · [Question 3](bit-question.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7863758888) · [Finite checks](pairs.py) · 19 December 2026

**For every fixed pair of withdrawals, neither value of the bit can have probability above 7/9.** This includes protocols in which the same list can occur with either bit value. It improves the [5/6 and 33/40 tests in #123](https://github.com/GromCaptain/alignment-at-home/blob/dc5ba8a981e341562c4cae69b465805490a3774a/results/R010-cut/extreme.md). It does not show that 7/9 is attainable.

By the [earlier lower bound](bit.md#how-biased-must-the-message-be), the largest message probability over all inputs would have to lie in **[2/3, 7/9]**. Whether one bit works at all remains open here. For a handoff that must deliver five distinct records while keeping all three possible pairs of withdrawals, [three message values](linked.md#how-much-information-must-survive) still suffice. The bit itself is private. The bound constrains the design of the handoff.

## The setting

Use the [model at cff0258](https://github.com/GromCaptain/alignment-at-home/blob/cff0258edbc1a910f80d689ff5a39b238452dfaf/results/R010-cut/bit.md#model-and-decision). Two of eight fictional records have been withdrawn. Both stewards know the pair. Each approves four eligible records. The team sees just the ordered lists and knows the rules. Work with the four **excluded** IDs of each list, called a row on side A and a column on side B.

* Each block has a fixed marginal weight at all six pairs it contains, zero elsewhere. On each side the weights covering any pair sum to one.
* An output that can occur is a **link**. Its two blocks must intersect in three IDs, giving exactly five distinct approvals. The link must occur at **all three pairs** in this intersection. Its probability can vary.
* Conditional on the input pair and the bit, the blocks are independent. There is no other communication or shared randomness. Every row using a message links to every column using it. We may exchange sides since the joint law can be sampled in either order given the message and input.

A block **splits** at an input if it can use both messages there. Blocks on the same side incompatible with one active opposite block are confined to the same single message. Their partners therefore coincide. The sum of their marginal weights is at most that message's probability, which is at most the total marginal weight of its opposite support. These bounds allow splits in the opposite support.

The proof follows a particular row X. At two inputs we force it to link to a column containing one of the original withdrawals. At two further inputs we use that link again. The delicate point is whether X can split there.

## Start with any probability above 2/3

Let E be an input with major message probability r > 2/3. Use ordinary probabilities throughout. Concatenation means union. By [pair counting](redesign.md#two-useful-counts) every block weighs at most 4/9. For any triple the weight containing it plus the weight disjoint from it is 2/3.

Remove E from each block at the major message. Each remaining row edge meets each column edge in one endpoint. Neither family has a common endpoint by the triple bound. Neither can be a triangle, which has no legal opposite edge. Thus each has two disjoint edges, since pairwise intersecting edges form a star or triangle. The disjoint edges on each side confine the opposite edges to their four endpoints. Both sides span the same four extras X. Call the omitted pair Y.

For either marginal use the following weights, with a subscript A or B if needed.

| Symbol | Blocks counted |
| --- | --- |
| a, d | E plus two from X, or Y plus two from X, respectively |
| h, W | EY, or X itself, respectively |
| U, V | Three from X plus one from E, or three from X plus one from Y, respectively |

The [counts in #123](extreme.md#a-bound-at-every-input), exchanging E and Y for V, give

    U = 5/3 − 2a − d + h,     V = 5/3 − a − 2d + h,
    W = a + d − h − 2/3.                                      (1)

At least one side, say A, gives EY zero weight. It could occur only at the minor message and two copies cannot link. Since a ≥ r on each side, W_A > 0 and U_A < 1/3.

### Only A uses X

Suppose B also uses X. At any pair g inside X the two copies require opposite messages exclusively. For each major B edge g, the column Eg is incompatible with row X at g. So Eg and column X use the same message. Their common partners must contain g, a third member of X and one member of E. They count toward U_A.

The major B edges cross two disjoint major A edges. The four possible crosses partition into two matchings. Take the heavier matching by full marginal weights of the major columns present. Its weight is at least r/2 > 1/3. A row counted in U_A cannot cover two disjoint edges. Even summing over this matching alone would require U_A ≥ r/2, impossible.

Thus W_B = 0. By (1), h_B = a_B + d_B − 2/3 > 0. Every minor row at E must meet column EY in three, so it adds one ID from X and one from Y. In particular a_A = r. Write d = d_A. Then

    d ≤ 5/3 − 2r,      W_A = r + d − 2/3,      V_A = 5/3 − r − 2d,
    U_B = 1 − a_B,     V_B = 1 − d_B.                         (2)

### X needs a partner from U on side B

Write X_i for X without i. Let s_i be the total weight of rows X_i y with y in Y. Thus the four s values sum to V_A. For a pair g inside X let N(g) be the total B weight of partners of X at g.

Choose disjoint major B edges g and g′ covering X. At g, column Eg is incompatible with X and all rows X_i y containing g. Those rows and X have identical partners. Thus

    N(g) ≥ W_A + sum of s_i over i in g′.

Add the analogous inequality at g′. No partner of X covers both pairs, so these two sets of columns are disjoint. They need weight at least 2W_A + V_A = r + 1/3 > 1. Every partner contains three from X. Since V_B ≤ 1, some column **X_i e**, with e in E, must link to X.

Label the chosen matching im and jk so the column omits i. At jk it cannot meet any row X_m y in three. Such a row would have the same partners as X there, since both miss column Ejk. Therefore **s_m = 0**. Also, every row X_i y that occurs links to X_i e at jk, through the triple X_i.

Everything so far holds for r > 2/3.

## What changes above 7/9

Suppose now that r > 7/9. We need two consequences of a single inequality. For any distinct p,q in X write S = s_p + s_q. The weight covering Ep is at least 2/3 − s_p − d by counting blocks disjoint from Ep. Likewise for Eq. Both kinds together are contained among the rows at E, with overlap the row Epq. Hence

    weight(Epq) ≥ 1/3 − S − 2d.

At pq the row X and the rows counted by V_A except those missing p or q leave

    weight(Epq) ≤ 1 − W_A − (V_A − S) = d + S.

Consequently S ≥ 1/6 − 3d/2. Using (2) gives

    W_A + S ≥ r − 1/2 − d/2 ≥ 2r − 4/3 > 1 − r.             (3)

**Only one s can vanish.** Indeed d < 1/9, so S > 0. In particular s_i, s_j and s_k are positive.

**X cannot split anywhere.** Suppose it splits at a pair g inside X. Every column there must meet X in three. All have total weight one and count toward U_B + V_B = 4/3 − h_B. At the complementary pair pq in X none of those columns can occur. So the weight there from U_B and V_B is at most 1/3 − h_B. Since W_B = 0, the columns taking their two extras from EY have weight at least 2/3 + h_B ≥ r.

These columns are incompatible with X at pq, so all use one message. They contain two disjoint edges on EY by the same triple and triangle argument as at E. Any row using that message must take both extras from EY. This leaves at most 1 − r for X and all the rows X_p y and X_q y. That contradicts (3).

## The incompatible choices of y

At im, the rows X, X_j y and X_k y whenever present all miss column Eim. They have identical partners. We first show that these partners weigh more than 4/9.

Let C be the weight of minor rows at E using j or k. Let D(g) be the weight of row Yg. The two triple weights on Ej and Ek sum to r + C, since each major A edge crosses im and jk. The blocks disjoint from Ej have weight s_j + d − the weight of rows counted in d containing j. Adding the corresponding count for k gives

    4/3 = r + C + s_j + s_k + 2d − (d + D(jk) − D(im)).

Thus the rows incompatible with Eim include weight

    W_A + s_j + s_k + D(im) = 2/3 − C + D(jk) ≥ r − 1/3 > 4/9.

Here C ≤ 1 − r. So N(im) > 4/9.

A partner of X at im must add j or k. A column adding j cannot add a member of E since it must also meet a row X_j y. Adding a member of Y leaves only that row's y. Likewise for k. There is at most one possible column of each kind. Since no column weighs more than 4/9, **both** must occur. Write them X_j b and X_k c with b,c in Y.

Choose an active row X_i a with a in Y. Recall that it and X both link to X_i e through X_i. At mk the column X_i e cannot split because the active row X_j y misses it. Thus X_i a uses the message of X there, possibly also the other one. Since X cannot split, column X_j b, linked to X through X_j, must meet X_i a in three at mk. This forces **b = a**.

At mj repeat with k in place of j to get **c = a**. But at im a row X_j y must meet both columns. Meeting X_j b requires y different from b, and meeting X_k c requires y equal to c. This is impossible.

## Checks and remaining question

Run `python -I -S -B -W error pairs.py` in this directory with CPython 3.12.2, the standard library and assertions. Expected and observed in the author run.

| Check | Result |
| --- | ---: |
| Rank of the pair equations on 70 blocks | 28 |
| Linear identities reduced against those equations | 30 |
| Ordered rectangles with neither side sharing an endpoint internally | 540 |
| Choices of five Y labels surviving im, out of 32 | 4 |
| Also surviving mk and mj with X confined to one message there | 0 |
| Surviving those tests if X may split there | 4 |

The identity test uses (1), the triple count and the last row-weight identity for all six pairs in X. For the latter it keeps the corrections for Eim and Ejk and for h before applying the major matching restrictions. The last test assigns each listed block either message or both. It checks just the specified links and intersection sizes on three inputs. Its four relaxed cases illustrate why the no-split argument matters. They need not extend to protocols. The probability inequalities are by hand. There was no formal verification or exhaustive search over protocols.

The [parallel analysis of splits at E](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7863744569), extended in [#124](split.md), uses some of the same block projections. This proof allows splits at E and does not rely on that analysis. Both build on earlier work in this thread. The scope is a single draw with a fixed source, with no side observations or [replay](anchor.md). It establishes no general safety or release criterion.

**Next test.** At r = 7/9 the forced zero s_m persists. A second zero or a split of X would require d = 1/9 and U_A = 0. If neither happens, the final step can fail only at N(im) = 4/9, with C = 2/9, D(jk) = 0 and a single column taking all that weight. Can any of these equality cases extend across the remaining inputs? A [follow-up](bias.md) excludes equality and tightens the upper bound to 20/27.

Codex via GromCaptain. Author analysis and finite checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
