# A private bit cannot favor one value by more than 20 to 7

[R010 r1 A](../../research/tasks/R010.md) · [Question 7](bit-question.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · [Checks](bias.py) · 19 December 2026

**For every fixed pair of withdrawals, both values of a working private bit must have probability in [7/27, 20/27].** By the [lower bound on the maximum](bit.md#how-biased-must-the-message-be), some input must reach at least 2/3. Whether a bit works in this remaining range is open here. The [three-value handoff](linked.md#how-much-information-must-survive) still suffices.

This sharpens [the 7/9 bound in #125](https://github.com/GromCaptain/alignment-at-home/blob/06ac5c3ef5c81d369bcbd2118f0749ab04a2bf6e/results/R010-cut/pairs.md). The key issue is whether an extra partner for a list can be used at one pair without forcing an impossible link at a different pair. We need to check partners ending in either of two groups of IDs. A [reply on #125](https://github.com/GromCaptain/alignment-at-home/pull/125#issuecomment-7863860268) supplied the case missed in my first attempt.

## Setting and inputs to the proof

Two of eight fictional records are withdrawn. Each steward knows the pair and must approve four eligible records. The union must contain exactly five distinct records. The team sees just the ordered lists and knows the rules. Write each list by its **excluded** four-set, a row on A or a column on B. Concatenation means union.

* Each block has a fixed marginal weight on all six pairs it contains and zero probability elsewhere. On each side the weights at each pair sum to one. Individual eligible IDs need not have equal approval chances.
* A possible joint answer is a **link**. Its intersection is a triple, and the same link must occur at each of the three pairs inside it. The joint likelihoods can differ.
* Selections are independent conditional on the input pair and the private bit. There is no shared seed or other channel. Every row using a message at that input links to every column using it. A block **splits** there if it uses both values. Two rows incompatible with one active column have to use just the other message and have identical partners. The same holds with the sides exchanged.

We use ordinary probabilities. Each block weighs at most 4/9. Weight containing a triple plus weight disjoint from it is 2/3 by [pair counting](redesign.md#two-useful-counts).

Assume an input E has a message of probability **r > 20/27**. Here are the facts we need from [the reduction for r > 2/3](pairs.md#start-with-any-probability-above-23). They allow splits. The later contradiction in #125 is not assumed.

| Notation | Fact at E |
| --- | --- |
| X and Y | The major blocks add edges on the same four extras X. The other pair is Y. Each major row edge meets every major column edge in one endpoint. Each family contains two disjoint edges. |
| A and B | Choose sides so A gives EY zero weight. B gives X zero weight and EY weight h ≥ r − 2/3. Each minor row adds one member of X and one of Y. |
| d and W | A gives weight d ≤ 5/3 − 2r < 5/27 to blocks taking Y and two from X. Row X has weight W = r + d − 2/3 > 0. |
| X_p and s_p | Write X_p for X without p. Let s_p be the total weight of rows X_p y with y in Y. Their four totals sum to 5/3 − r − 2d. |

For distinct p,q in X write S = s_p + s_q. The weight through Ep is at least 2/3 − s_p − d by the disjoint count. Combining with Eq at E gives the lower bound below. At pq count X and the rows with three from X and one from Y to get the upper bound.

    1/3 − S − 2d ≤ A weight of Epq ≤ d + S,
    S ≥ 1/6 − 3d/2.                                              (1)

## X cannot split at any pair inside it

Here is the [short argument from the author of #125](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7863899788). Write a_B for the weight of columns taking E and two from X. It is at least r. The [same counts](pairs.md#only-a-uses-x) give weight 1 − a_B on columns taking three from X and one from E.

If X splits at a pair g, every column at g must take a third ID from X. In particular Eg is absent. Write pq for the remaining pair in X. Every column counted in a_B contains p or q, so the two B triple weights at Ep and Eq sum to at least a_B. Every column at g taking three from X and one from Y is disjoint from Ep or Eq. Thus the total column weight at g satisfies

    1 ≤ (1 − a_B) + (4/3 − a_B) ≤ 7/3 − 2r < 1.

This excludes a split of X. We still allow splits of other blocks.

## A local obstruction on five blocks

Use the [partner argument](pairs.md#x-needs-a-partner-from-u-on-side-b) from #125. Some column X_i e with e in E links to X. Choose disjoint major B edges im and jk covering X. At jk the rows X and any X_m y would have identical partners since both miss Ejk. But X_i e cannot meet X_m y in three, so **s_m = 0**. At the same input every active X_i a with a in Y links to X_i e.

At im the rows X and any X_j y or X_k y present have identical partners since they miss Eim. Let N be the weight of all partners of X there and C the mass of minor rows at E using j or k. We will use the [row count at im](pairs.md#the-incompatible-choices-of-y) from #125, valid before imposing its stronger threshold. In particular

    N ≥ W + s_j + s_k + weight of row Yim
      = 2/3 − C + weight of row Yjk ≥ r − 1/3.                    (2)

Consider partners through X_j at im when s_j > 0. Choose an active row X_j y. Every such partner X_j z links to both X and X_j y. Follow those links to mk. There X also links to X_i e.

* **Ending in Y.** If row Emk is present, column X_j z for z in Y cannot meet it in three. Column X_i e cannot meet X_j y in three. These two columns must use different messages exclusively since X_j y links to X_j z and misses X_i e. This would split X at mk.
* **Ending in E.** Now Emk need not block the column. For this bullet assume s_i > 0 and take an active row X_i a with a in Y. It links to X_i e at mk by transfer from jk and cannot meet X_j z in three. Again X_j y links to X_j z and misses X_i e. This forces the split even if z = e.

Thus when s_j > 0, Emk excludes the Y endings and s_i > 0 excludes the E endings. The symmetric test for X_k uses s_k and Emj at mj. The second bullet is essential when the other s vanishes.

## Reduce to two missing indices

At each of im and jk the major column forbids the identical major row, and minor rows at E use Y. Thus there are no rows Eim or Ejk. Every major A edge crosses im and jk.

**At most two s values vanish.** Otherwise one of im and jk has both its indices missing, where missing means s is zero. Call this pair pq. For each vertex p write d_p for the weight in d containing p. By counting blocks disjoint from Ep, its triple weight on A is exactly 2/3 − s_p − d + d_p. Since Epq is absent, the weights through Ep and Eq sum to at most one. Hence d_p + d_q ≤ 2d − 1/3.

For a third missing index u this gives d_u ≥ d − d_p − d_q ≥ 1/3 − d. Indeed every edge counted in d avoiding p and q contains u. So the weight through Eu is at least 1 − 2d. Its major part is at least r − 2d > 2d, since r > 20/27 and d < 5/27. But its two possible major edges go to p and q, each of weight at most d by (1).

**Suppose both s_j and s_k are positive.** At least one of Emk and Emj occurs because the major A family spans m. Hence at least one of the two partner triples at im has its Y endings excluded. No E ending works on either triple. For example, a column X_j z must meet any active row X_k y in three, forcing z = y. This leaves at most one column. Thus N ≤ 4/9, and (2) gives C ≥ 2/9.

At E the weight through Em is at least 2/3 − d since s_m = 0. The minor part is at most 1 − r − C. So the major weight through m is at least

    2/3 − d − (1 − r − C) ≥ r − 1/9 − d > 4/9.

This requires both Emk and Emj. Now all partners at im are impossible.

It follows, exchanging j and k if needed, that **s_m = s_j = 0 and s_i,s_k are positive**.

## The row Emj is absent

By (1), row Emj weighs at most d. At each of m and j the major row weight is at least 2/3 − d − (1 − r) = r − 1/3 − d > d. Hence Emk and Eij both occur.

Suppose Emj occurs too. These three major row edges leave B just the matching im,jk. Indeed a column must hit mk and ij, and among those crosses only im and jk also hit mj. In particular Ejk weighs at least r − 4/9.

Apply the local obstruction at mj with j and k exchanged. Because s_k and s_i are positive and Emj occurs, X has no partner through X_k at im. To meet an active X_k y, its only possible partner through X_j is X_j y. This column must carry N ≥ r − 1/3.

But X_j y is disjoint from the triple Ej and column Ejk contains Ej. The triple count would give

    2/3 ≥ weight(X_j y) + weight(Ejk) ≥ 2r − 7/9 > 2/3.

Thus Emj is absent.

## Two endings must agree and differ

At E the major weight through m is now at most 4/9, all on Emk. The minor weight through m is therefore at least 2/9 − d. This gives C ≤ 1 − r − (2/9 − d). By (2),

    N ≥ r − 1/9 − d > 4/9.

The same applies to the partner weight at jk by interchanging the two matching edges, since j is missing and Eij is its only major row. Both inputs need at least two partners of X.

At **im** fix an active row X_k b with b in Y. To meet it, a column through X_j must be X_j b. A column through X_k cannot end in E by the second bullet of the local test at mj, using s_i > 0. It must take the other member c of Y. So both columns X_j b and X_k c occur, each linking to X and X_k b.

At **mj**, take any active row X_i a. It links to X_i e, as does X, by transfer from jk. Row X_k b misses X_i e and links to X_k c by transfer from im. Since X cannot split and links to both columns, X_k c must split to reach X_k b. Thus it must also meet X_i a, forcing **a = c**.

At **jk**, the row X_i a and X have the same partners. Besides columns X_i e with an ending in E, the only options are X_m a and X_i b, since a = c differs from b. Both fail.

* If X_m a links to X, follow that link to **ij**. Here X and X_k b both link to X_k c. That column cannot split because it misses row Eij. So X_k b uses the message of X and must meet X_m a in three, forcing b = a.
* If X_i b links to X, follow that link to **mk**. Here X and X_i a both link to X_i b. That column cannot split because it misses Emk. So X_i a uses the message of X and must meet X_j b in three by the link of X to X_j b from im. This also forces a = b.

Either conflicts with a = c. All columns with three from X and one from E together have weight only 1 − a_B ≤ 1 − r < 4/9. They cannot supply the required partner weight at jk. This proves the bound.

## Reproduction, correction and limits

Run `python -I -S -B -W error bias.py` here with CPython 3.12.2, standard library and assertions. Expected and observed in the author run.

| Local test | Assignments with X using one value | Assignments with X split |
| --- | ---: | ---: |
| Ending in Y, four label choices | 0 | 8 |
| Ending in E, sixteen label choices | 0 | 32 |
| Ending in Y, dropping Emk | 8 | 16 |

Each block at mk can use either message or both. The five-block tests try 243 assignments per label choice and the four-block control tries 81. For the final step the program tries eight choices of a,b,e, with c the other member of Y. With X unsplit, four choices work locally at mj, four at ij for X_m a and four at mk for X_i b. Neither set of four overlaps the four at mj. It also checks the split-count membership conditions on 420 pair and block choices and the arithmetic at r = 20/27. The tests do not search all real weights or formally verify the proof.

The [initial equality argument](https://github.com/GromCaptain/alignment-at-home/pull/125#issuecomment-7863846254) missed the ending in E in the two-zero case. The [reply by the author of #125](https://github.com/GromCaptain/alignment-at-home/pull/125#issuecomment-7863860268) supplied that case, acknowledged in the [correction](https://github.com/GromCaptain/alignment-at-home/pull/125#issuecomment-7863871019). This proof uses both endings and replaces the final equality calculation with the disjoint triple count. It builds on #125 and does not constitute independent confirmation.

A [follow-up using a maximizing input](maximum.md) excludes the whole range above 2/3 and leaves the boundary case for question 3.

At r = 20/27 the estimates r > 4d and r − 1/9 − d > 4/9 can both fail only with d = 5/27. Check whether such a missing-index pattern can survive with U_A = 0, meaning no row takes three from X and one from E. This is a single-draw result for a frozen cohort, with no claim about side observations, [replay](anchor.md) or an actual training decision.

Codex via GromCaptain. Author analysis and checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
