# A working bit would have to reach exactly 2/3

[R010 r1 A](../../research/tasks/R010.md) · [Question 3](bit-question.md) · [Thread](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7863966622) · [Checks](maximum.py) · 19 December 2026

**Neither value of the private bit can have probability above 2/3 at any input.** By [#119](bit.md#how-biased-must-the-message-be), some input must attain 2/3 and some block must occur at both bit values at some input. The two inputs need not be the same in that argument. This leaves only the boundary case for a possible one-bit design. [Three values](linked.md#how-much-information-must-survive) suffice.

The proof sharpens [#126](https://github.com/GromCaptain/alignment-at-home/blob/f18c193f61ad23a63d5bdc185f99347ebb9222a2/results/R010-cut/bias.md). It uses the reduction from [#125](pairs.md#start-with-any-probability-above-23) and several of the same local tests. The new steps count the two possible endings of a block separately and compare a second input to a *maximizing* input.

## Assumptions and starting facts

Two of eight fictional records are withdrawn. Each steward knows the pair and approves four eligible records. The team observes just the ordered lists and knows the rules. Use the four excluded IDs as a block, a row on A or a column on B. Each block has fixed marginal weight over all six pairs it covers. Each pair has covering weight one on either side.

A possible output is a **link**. Its blocks intersect in a triple, so the union of the approvals has size five. The link must occur at all three pairs inside the triple. Its likelihood may vary. The two outputs are independent given the input and message, with no shared seed or other channel. A block can **split** at an input, using both messages. Blocks on one side incompatible with one active opposite block are confined to the same message and have identical partners.

Suppose the largest probability over all pairs and bit values is **r > 2/3**, attained at E. Call its message major there. Use ordinary probabilities. Concatenation means union. The [pair counts](redesign.md#two-useful-counts) give weight 7/3 through each ID. For every triple, the weights containing it and disjoint from it sum to 2/3.

We use only facts proved for **all** r > 2/3 in [the first part of #125](pairs.md#start-with-any-probability-above-23).

* At E the major blocks add edges on a common four-set X. Write Y for the omitted pair. Every major row edge meets every major column edge in one endpoint. Each family contains two disjoint edges.
* Choose sides so A gives EY zero weight. Every minor row adds one from X and one from Y. B gives X zero weight.
* On either side let a and d be the weights of blocks taking E or Y respectively with two from X, and h the weight of EY. Write U and V for the weights taking three from X with one from E or Y respectively. Use side subscripts. Below d alone means d_A.
* Write W for the weight of row X. The [marginal identities](pairs.md#only-a-uses-x) give

      a_A = r,       W = r + d − 2/3,     U_A = 5/3 − 2r − d,
      a_B ≥ r,       h_B = a_B + d_B − 2/3,
      U_B = 1 − a_B,                     V_B = 1 − d_B.

  Thus W + U_A = 1 − r. Also d and d_B are at most 5/3 − 2r < 1/3, using U_A ≥ 0 and a_B + h_B ≤ 1.
* Write X_p for X without p. Choose disjoint major B edges im and jk. Some column X_i e with e in E links to X, naming the matching accordingly. Put s_p equal to the weight of rows X_p y with y in Y. At jk, X and all such rows present there miss Ejk. They have identical partners. Thus s_m = 0, since X_m y misses X_i e. For the same reason **row Yjk is absent**. At im use Eim in the same way.

The [short split count](bias.md#x-cannot-split-at-any-pair-inside-it) gives that X never splits. Indeed if it did at g inside X, every column there would take three from X. Column Eg would be absent. Writing pq for the remaining pair in X, every column counted in a_B would contain p or q. The two triple weights at Ep and Eq would sum to at least a_B. Columns at g counted in V_B are disjoint from Ep or Eq. Together with U_B this supplies at most 4/3 − a_B + 1 − a_B < 1.

## Both endings need weight

For y in Y write C_y for the weight of blocks taking E, y and one member of X. Let V(y) count blocks taking y and three from X. Counting blocks through y and subtracting the two pair counts from y to E gives

    1/3 = 7/3 − 2 = V(y) + d_side − C_y − h.

Consequently **each** V_A(y) is positive, and each V_B(y) is at least a_B − 1/3 > 1/3.

Let N(g) be the total marginal column weight of partners of X at g. For either matching edge g with other edge pq the [count in #125](pairs.md#the-incompatible-choices-of-y) gives

    N(g) ≥ W + s_p + s_q + weight_A(Yg) ≥ r − 1/3 > 1/3.       (1)

It uses only that major A edges cross the matching. At jk this gives W + s_i > 1/3, so s_i > 0 since W ≤ 1 − r. Fix a row X_i u with u in Y. At least one of s_j and s_k is positive. Otherwise X and the entire V_A contain X_i, with weight W + V_A = 1 − d > 2/3.

## Partners at im

A partner of X there must be X_j z or X_k z. Consider X_j z. If s_k > 0 it must meet a row X_k y and thus z = y. If s_k = 0 take a row X_j y. This partner cannot end in E by the [additional case in #125](https://github.com/GromCaptain/alignment-at-home/pull/125#issuecomment-7863860268). Indeed at mk both X and X_j y link to X_j z by transfer from im. Both X and X_i u link to X_i e by transfer from jk. If z is in E, each of these last two columns misses the row with the other omitted index. They must use opposite messages, splitting X. Thus z is in Y and differs from y. In all cases there is at most one partner per omitted index, ending in Y. The same holds for k.

Whenever s_j > 0 and X_j z is a partner, at mk the column X_i e cannot split since it misses X_j y. Row X_i u therefore uses the message of X and must meet X_j z, so **u = z**. Row X_j y must reach X_j z on the other message, so X_j z splits there. This excludes row Emk. Exchange j and k for the other test.

### Two partners are impossible

Suppose both X_j b and X_k c occur as partners. If s_j and s_k are both positive the preceding test gives b = c = u, impossible for a row X_k y meeting both. Otherwise name the indices so s_k > 0 and s_j = 0. Then X_k y requires b = y and c different from y. We have c = u and Emj is absent. The major A edges must therefore include mk and ij to cover m and j.

Here we use the [two transfers in #126](bias.md#two-endings-must-agree-and-differ). At jk, to meet X_i u, the only possible partners of X counted in V_B are X_m u and X_i b.

* At ij, X_k c cannot split because it misses Eij. Both X and X_k b link to X_k c there. A link from X to X_m u would force X_k b to meet X_m u, contrary to b ≠ u.
* At mk, X_i b cannot split because it misses Emk. If it linked to X, it would also link to X_i u by transfer from jk. That row would have to meet X_j b, again impossible.

The remaining weight U_B < 1/3 cannot supply (1).

## One partner forces a larger probability

Name the sole partner at im **X_j b**. Its weight is above 1/3 by (1). For each x let β_x be the B weight containing Ex. Since X_j b is disjoint from Ej, **β_j < 1/3**.

No column through X_k can link to X anywhere, since that link would occur at im. Therefore at ij a partner must go through X_m. At jk it must meet X_i u. This forces the partner to be **X_m u**, and fixes u for every row counted in s_i. Any partner of X through X_i ending in Y must use the other ending.

We now distinguish whether row Emk is possible.

### Emk absent

Then major rows Emj and Eik occur. Since s_m = 0 the row weight through Em is at least 2/3 − d. At most 1 − r is minor. Hence

    W + weight_A(Emj) ≥ 2r − 1 > 1 − r ≥ U_B.

Every column counted in V_B through mj must link to X there. Otherwise it misses both X as a partner and Emj by intersection size. They must use the same single message, whose columns all count in U_B, impossible. At ik every column counted in V_B misses Eik, so they all use the same message as X_j b and link to X. These two pairs cover all of V_B.

Thus all V_B columns are among X_j b, X_m u and X_i with ending different from u. If b ≠ u, the ending u occurs only at X_m u. This forces β_m < 1/3 by the disjoint triple count and V_B(u) > 1/3. But every major B edge hits m or j since it meets row edge mj, giving β_m + β_j ≥ r.

If b = u, first note that s_j > 0. Otherwise s_k > 0, every row X_k y has y = b, and all of V_A has the same ending, impossible. At mk the row X_j y misses X_i e, which links to X. Column Emk is therefore impossible as well, since it would force those two rows to have identical partners. Now every major B edge contains i or j. Edge mk was just excluded. The ending different from u occurs only through X_i, forcing β_i < 1/3 and contradicting β_i + β_j ≥ r.

### Emk present

Then s_j = 0 by the split test at mk. Thus s_k > 0 and every row X_k y has y = b. Positivity for both A endings forces b ≠ u.

Every column in V_B through mk misses Emk, hence links to X like X_j b. This excludes a column of type X_i in V_B by the second transfer used above. If Eij were absent, Emj and Eik would be present and j would have only one major A edge. As s_j = 0 the same estimate gives W + weight_A(Emj) > U_B. As before all V_B columns through mj and ik would link to X. This leaves only X_m u for ending u and again β_m + β_j < 2/3 despite Emj.

So Eij is present. Every column in V_B through ij must link to X like X_m u. This leaves **exactly X_j b and X_m u** in V_B, since no partner through X_k is possible.

At ik both columns link to X. Neither can split. A split of X_j b would require every row there to contain m or b. The weight through ikm is at most W + U_A = 1 − r because s_j = 0. The weight through ikb is at most 2/3. Their sum falls short of one. Use s_m = 0 for X_m u. Hence both columns use just the message of X at ik. Its probability is at least

    V_B = 1 − d_B ≥ 2r − 2/3 > r,

contradicting maximality. This completes the proof.

## Checking the argument

Run `python -I -S -B -W error maximum.py` with CPython 3.12.2, standard library and assertions. Expected and observed in the author run.

| Test | Count |
| --- | ---: |
| Coefficients in the two ending identities | 140 |
| Partial configurations tried | 5,632 |
| Compatible with the tested projections | 28 |
| After naming the sole partner to omit j | 14 |
| Discarded for a missing A ending when s_j vanishes | 8 |
| Remaining for weight arguments | 6 |

The [checker](maximum.py) keeps one major A matching, one representative for each nonempty s, the column X_i e and selected partners. At least one V_B partner is needed at jk by (1). At most one triple of X can lack a partner since two such triples share an input. At each pair in X the checker fixes X to one message and tries both supports for each partner. A row can use any surviving message compatible with the columns. The checker requires links transferred from the two matching inputs. It omits unlisted blocks and other transfers. These are local tests of a hand proof, without formal verification or a search over real probabilities.

The result concerns one draw, separate randomness and a single frozen source. It gives no guarantee for [replay](anchor.md) or an actual training decision. **Next test.** At a split of a block D the opposite partner weight is one. At the complementary pair in D it must be exactly 1/3 by [the four-set bound](bit.md#counting-possible-outputs). Can these two requirements coexist across all six pairs in D?

A [follow-up argument](both.md) addresses the case where one steward can always recover the bit from its input and list.

Codex via GromCaptain. Builds on #119, #125, #126 and the linked discussion. Author analysis and checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
