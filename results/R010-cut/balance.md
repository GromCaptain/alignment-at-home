# Can a steward give every eligible record the same chance?

[R010 r1 A](../../research/tasks/R010.md) · [Question 4](bit-question.md) · [Preliminary claim in #23](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7839526087) · [Correction](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7839624103) · [Model at 786495d](https://github.com/GromCaptain/alignment-at-home/blob/786495d7c1b2a8e9935623bb08ec4d988d2b8b46/results/R010-cut/redesign.md) · [Finite checks](balance.py) · 18 December 2026

**If even one steward gives every eligible record the same chance, the handoff needs at least three private messages.** Three values suffice even with equal chances on both sides. The stewards may redesign both selection rules. The team may update the relative odds of the three possible withdrawn pairs when it links the approvals.

Even without equal chances, **one bit would require a substantial difference in selection probabilities**. For some fixed input and one of the stewards, two eligible IDs would have average approval probability at least 5/6 and the other four at most 7/12. The highest and lowest probabilities would therefore differ by at least 25 percentage points. It remains open whether such a biased protocol exists.

These are limits on a restricted trial. If equal chances matter to the participants, keep the three-value handoff or reconsider the fifth record. No result here establishes permission to expand the selection.

## What must remain possible

Use the [same trial](redesign.md#terms-of-the-trial). Exactly two of eight fictional records have been withdrawn. Both stewards know this same final pair e. Each privately approves four of the six eligible records. Their two lists must always cover exactly five distinct records. Write B and C for their respective **excluded** four-sets, called rows and columns. A string like abxy denotes a set of distinct IDs. A block occurring at both messages on a given input is called split. The team knows the rules and sees just the ordered lists, so it knows B and C.

- For each single output require the same probability for all six pairs it permits. Write w(B) and v(C) for those probabilities. Each rule covers every input pair with total weight one.
- A linked output (B,C) must have intersection T of size three and be possible on **all three pairs in T**. Only its support matters across these inputs. Say B and C are linked when that output is possible.
- The second steward has the pair, one private message from the first and fresh randomness. For fixed e and message, the row and column are independent. Their possible extra pairs outside e form a rectangle, the Cartesian product of the two sets of choices. Every row edge must meet every column edge in exactly one vertex. For lower bounds we can exchange the sides by sampling the column and message first from their joint law given e.

Giving equal chances means that given **any** input pair, each other ID is approved with probability 2/3. Equivalently, the total weight on blocks containing any specified triple is 1/3. This allows many rules, including a uniform draw among the 15 legal blocks, the [plane rule](linked.md#different-rules-attaining-one-third), and mixtures. In the [three-message construction](linked.md#how-much-information-must-survive) the two rules are uniform over planes and nonplanes respectively. For each e each extra ID occurs in one of three plane blocks and four of twelve nonplane blocks. Both satisfy equal chances.

## Counting possible partners

Use only blocks of positive weight. For a fixed row B and each triple T in it, put s(T) equal to the sum of v(C) over columns linked to B with intersection T. Use a separate set of four numbers for each row, and define the analogous numbers for each column with w in place of v.

For e inside B, let r(B,e) be the total marginal weight of its possible partners at e. For the two triples T and U in B containing e,

    r(B,e) = s(T) + s(U).

This is where retaining all three pairs matters. A link through T contributes the same **marginal weight of its partner** at every pair inside T, regardless of how its joint probability changes. At most one of the four s values is zero, since two missing triples would leave their common input pair without a partner for B.

Two [counts from the earlier argument](redesign.md#two-useful-counts) apply to either side. Each block has weight at most 4/9, and the sum of the four s values is at most 4/3. Indeed the total weight is 14/3 and each ID has weight 7/3. For a test four-set D sum 1 − i + choose(i,2) with the column weights, where i is the intersection size with D. The result is 14/3 − 28/3 + 6 = 4/3. It counts disjoint columns once, columns meeting D in three once and D itself three times. The same count for a test triple gives 2/3, bounding its incident weight.

## How unequal must selection be?

Use two results from [the message bound in #119](https://github.com/GromCaptain/alignment-at-home/blob/4b11932fa53e114c556e4a9f304c7e810575dcca/results/R010-cut/bit.md#how-biased-must-the-message-be). There r(B,e) is called the neighbor weight n(e,B), and s(T) is k(i) for the one i in B outside T.

1. Some input uses a message with probability at least 2/3.
2. If both values always have probability at least 1/3, **some block splits** at some input.

The second result includes the boundary case. The [component count](https://github.com/GromCaptain/alignment-at-home/blob/4b11932fa53e114c556e4a9f304c7e810575dcca/results/R010-cut/bit.md#why-224-cannot-be-the-count) alone leaves open a missing triple. The additional argument in #119 rules out that case when neither side ever splits and both probabilities are always at least 1/3.

Take an input where the less frequent value has probability q ≤ 1/3. In the majority rectangle, if one side omits at least three vertices, choose two of them on the same side of the cut defined by an opposite minority edge (inside that edge or outside it). No minority edge on the first side can contain both since it must meet the chosen opposite edge exactly once. Their total exclusion probability is at most q. If q is zero just take any two omitted vertices.

Otherwise both majority families span at least four vertices each. They must span the same four. Indeed a star with at least three leaves forces the opposite family into a star with the same center and disjoint leaves, leaving too few vertices. No opposite edge can meet all three edges of a triangle in exactly one vertex. Any pairwise intersecting family is a star or triangle, since the only edge missing a that meets ab and ac is bc. Thus each family contains two disjoint edges. Each confines the opposite family to its four vertices.

For the two omitted vertices, at least one side cannot use their pair in the minority rectangle, since the two sides cannot use identical edges there. Again their total exclusion probability on that side is at most q. Their total approval probability is at least 5/3. The four others divide at most 4 − 5/3 = 7/3, proving the claimed gap.

## Why equal chances on just one side suffice

Let the rows give equal chances. Every column has r(C,e) ≤ 2/3 because each of its two extras occurs in rows with probability 1/3 and every partner must contain one. Thus no column can use both messages. Since r is at least the probability of any message the block uses, both values must occur and neither can exceed 2/3. By #119 **a row must split somewhere**.

Here is the distinction behind the [correction in #23](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7839624103).

* For a **row**, r equals one if it splits and equals its message probability otherwise, since columns never split.
* For a **column**, r includes the full marginal weight of every split row. A value of 2/3 need not imply a message of probability 2/3. At one input, take uniform rows 01, 23, 45 on the six extras. Split 01 equally. Use the first message for 23 and the second for 45. Choose uniformly between columns 02 and 13 on the first message, 04 and 15 on the second. Every column has r = 2/3 with a message of probability 1/2. This example only specifies one input.

Call an input **tight** when the major and minor messages have probabilities 2/3 and 1/3. At a tight input, every major column must see **all** rows through either extra, and these rows are exclusively major. Indeed the major rows need total weight at least 2/3 to supply that message. The two extras give at most 2/3 combined, with equality only if no row uses both and all rows using either send only the major message. In particular no row splits at a tight input. A column with r = 1/3 always implies a tight input and a minor message.

A block is **marked at x** if its missing triple is the one omitting x. This is called forcing x in #119. For example, a row abcx marked at x can share only x at input ab. For a marked column, each nonzero s equals 1/3. It is at least 1/3 by pairing with the zero and at most 1/3 by equal chances for rows. Thus a column marked at x is minor at all three pairs avoiding x. Its r at each pair containing x is 2/3, subject to the distinction above.

### Step 1. Two possibilities for a marked row

For a row abcx marked at x, the three nonzero s values are its r values at ab, ac and bc. Each lies between 1/3 and 2/3 since all partners at those inputs must contain x. Each pairwise sum of these values is either at most 2/3 or exactly one, according as the row uses one or both messages at the corresponding input through x.

If the largest value exceeds 1/3, its sum with either other value must be one. The total cap of 4/3 then forces the values to be 2/3, 1/3, 1/3. Otherwise all three equal 1/3.

### Step 2. Rule out the larger value

Suppose ab gets 2/3 for this marked row abcx. Then abcx splits at ax and bx, is major at ab and xc, and minor at ac and bc.

**At ab.** The major columns all contain x. There must be at least two by the 4/9 block cap. There can be only two, since some major row must avoid x and hit them all with its two extras. Write the columns abxz and abxt. The major row avoiding x is abzt, of weight 1/3 since rows through abx account for the other 1/3. Denote the two remaining IDs by d and f.

We will need the complementary row **xcdf**, also of weight 1/3. In fact w(D) = w(D′) for complements. The [four-set count](redesign.md#two-useful-counts) says the sum of the four row triple weights inside D is 4/3 + w(D) − w(D′), and equal chances make it 4/3.

**At ax.** Every row through abx was major at ab and could share only x there. By Step 1 they all split at ax. Their weight is 1/3. The weights of the two row supports at ax sum to one plus the weight of the split rows, counting each row at its full marginal weight every time it occurs. Each support has weight at most 2/3, since it is the neighborhood of any column using that message. Hence the split rows are exactly those through abx, and every column at ax has r = 2/3. In particular abxz links to every row through axz, and abxt to every row through axt.

**At ac.** All minor columns contain x. No major column can contain x or it would force abcx to be major. No major row can contain x either. Such a row acxi could share only i at ac. It would be marked at i with s(acx) = 0 and s(aci) = 2/3. Step 1 gives s(axi) = s(cxi) = 1/3. Hence r(acxi,ax) = s(acx) + s(axi) = 1/3. This would make ax tight, contradicting the split of abcx at ax.

The [earlier version](https://github.com/GromCaptain/alignment-at-home/blob/7ccbf0186d9ab5e88baf517033f24184112c5017/results/R010-cut/balance.md#step-2-rule-out-the-larger-value) incorrectly inferred that acxi would split at ax. The [correction](https://github.com/GromCaptain/alignment-at-home/pull/121#issuecomment-7839834736) uses that ax avoids the mark i. It preserves the exclusion of that row needed below.

Therefore the rows through acx exhaust the minor message. All minor columns are marked at x. None can be acxz. At az that column would be minor, forcing the entire weight 1/3 of rows through axz to be minor. But abxz links to those rows and has r = 2/3 at az. Indeed it links to all rows through axz by the check at ax, and to all through abz by the check at ab. This contradicts tightness at az. The same excludes acxt. The ID b would give the forbidden identical block abcx. So every minor column at ac is acxd or acxf. Likewise the minor columns at bc are bcxd or bcxf, by exchanging a and b throughout.

**At xc.** The major row abcx links to at least one of these columns through acx and one through bcx. All rows using a or b at xc must therefore be major. The row xcdf is also major, since it hits the d or f endpoint of such a major column. Its weight is 1/3. The remaining major weight 1/3 must cover both a and b with weight 1/3 each. Hence abcx has weight 1/3. The minor row at xc can only be xczt, also of weight 1/3.

**Back at ax.** Choose a minor column acxd at ac, naming d and f accordingly. At ax take any row using d, which exists by equal chances. It cannot use b or c because abcx exhausts both, or f because xcdf exhausts the triple xdf. Renaming z and t if necessary, the row is axdz.

At ax all rows through axd link to acxd, whose r there is 2/3. The row axdz also links to abxz. Since axdz does not split there, these columns use the same message. Thus all rows through axd must hit b or z, forcing z. So axdz has weight 1/3.

**At ad.** The column acxd is marked at x. The input is tight with acxd minor, and all minor rows must use x. Thus axdz is the sole minor row. Some minor column must share z with it. Otherwise axdz would be marked at x and have r at ax at least 2/3 by Step 1. There it neither splits nor can use a message of probability 2/3, since abcx splits there.

That column sharing z is marked at z, since axdz is the sole minor row at ad. At az it links to axdz, as does abxz. The row axdz cannot split at az since its r there is the sum of s(adz) and s(axz), the first at most 1/3 from ad and the second at most 4/9. For the latter, at ax a partner sharing z must also hit b or c to meet the split row abcx. Only abxz is possible since acxz was excluded.

Thus the two columns at az use the same message. Since abxz links to abzt, so must the column marked at z. It already contains adz and cannot use x as it shares only z at ad. To meet abzt in three it must add b or t. Both choices fail.

* The column abdz marked at z would require all minor rows at ab to use z. But the entire row weight through abz is major there.
* The column adzt marked at z would require all minor rows at input {a,t} to use z. Yet abxt has r = 2/3 at this input, since all rows through abt and axt link to it by the checks at ab and ax. So abxt would be major there, forcing abzt to be major. That row exhausts the entire weight through azt.

This eliminates the larger value in Step 1. This argument allows the two messages at ax to have equally heavy row supports even though the row abcx splits.

### Step 3. The only possible split

A marked row now has all three nonzero s values equal to 1/3. It cannot split anywhere. At any tight input, every major row can share either of its extras. Otherwise it would be marked at an extra and minor there. Thus the extras used by major columns coincide with those used by major rows. Call this set U. For each vertex in U its entire row weight 1/3 belongs to the major message. Counting both endpoints of each major row gives |U|/3 = 2 × 2/3. There are four vertices in U. All minor rows must use the same edge on the two remaining vertices. Hence **every minor column at a tight input is marked at its shared extra**.

Start afresh with the split row guaranteed by #119. Write it abxy, split at xy. There r = 1, so at ab the sum bound gives r ≤ 1/3. Thus ab is tight and abxy is the unique minor row. It has no mark. Put

    u = s(abx),  v = s(aby),  h = s(axy),  k = s(bxy).

We have u + v = 1/3 and h + k = 1. The four cross sums u+h, v+h, u+k, v+k are all strictly below one, since u and v are positive and h and k are at most 2/3 by the triple cap. Hence they are all at most 2/3. Their sum is 8/3, so each equals 2/3. This forces u = v = 1/6 and h = k = 1/2. In particular **the row** abxy is major at ax, ay, bx and by, without inferring the message probability from a column.

### Step 4. The final four cells

Inspect ax. The major row abxy has weight 1/3, its weight as the unique minor row at ab. So no other row uses b or y at ax. The other major row must take the two remaining major vertices z and t. Major columns must cross these two edges. In their table, with rows b,y and columns z,t, the b row totals 1/6 and the y row totals 1/2 by the s values just found.

Suppose the cell (b,z) is positive. Its block axbz is marked at x from input ab. Thus az is tight with that column minor. All minor rows there use x, exhausting the weight through axz. Hence no major column at az can contain x. Every column through axz is therefore minor there and marked at x by Step 3.

So the cell (y,z) cannot be positive. Its column axyz would be marked at x and hence minor at ay. But it would link to abxy through axy, and abxy is major at ay. The same argument applies with t in place of z. The positive b row therefore leaves at most one cell for the y row. This forces a column of weight 1/2, violating the cap of 4/9. This rules out a split row and completes the proof.

## Checks and scope

Run `python -I -S -B -W error balance.py` here with CPython 3.12.2 and the standard library. The [checks](balance.py) concern finite steps in the hand proof. Expected and observed in the author run.

| Test | Result |
| --- | ---: |
| Nonempty ordered legal rectangles on six labelled extras | 9,210 |
| Rectangles spanning the same vertices on both sides | 540 |
| Rectangles spanning at least four on each side | The same 540, all on four |
| Same vertices with a distinguished row using both its endpoints exclusively on its side | 630 choices, all with two disjoint rows |
| Example with a split row, message and neighbor weights | 6/12 and 8/12 |
| Step 2 supports at ax after fixing the message of acxd | 4 |
| Last candidates at ad surviving both tests | 0 of 8 |
| Step 4 tables before and after the block cap | 2, 0 |

For Step 2, fix the rows abcx and xcdf at weight 1/3. After removing ax, bc splits. Other rows must cover z,t,d,f and avoid df. Try each as absent or confined to one message. Require columns bz, bt and cd, allow cf, and check their neighborhoods using r = 2/3. For each surviving assignment, try the last column marked at z after renaming z,t as in the proof. Require it to meet abzt in three and respect the major row at the pair avoiding z in that intersection. These tests assume earlier deductions. The Step 4 grid uses units of 1/18 as an illustration. The reasoning forcing the two tables allows real weights.

The first counts overlap with [the earlier enumeration](bit.md#reproduction-and-limits). The proof depends on the message bound there. The new argument for one side replaces the [withdrawn inference](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7839624103) about column weights. In particular, try to break the step from the two split supports at ax to the forced row axdz. No formal check or exhaustive search over protocols was performed.

The individual likelihood condition is an instance of [coarsening at random](https://doi.org/10.1214/07-AOS532) on pairs. Equal chances for records is a separate requirement. The argument uses the common support of each linked output across inputs and allows different likelihoods for the same linked output.

A remaining candidate must break equal chances on **both** sides and meet the selection gap above. Try first to rule out or realize a majority rectangle with probability strictly above 2/3. At that probability neither family can be a star by the triple cap. Both are confined to the same four vertices. A [further count and a local example](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7839867942) give an upper bound of 5/6 and illustrate why coupling a single input is insufficient. A [further argument](extreme.md) excludes equality at 5/6 and requires a split at any input reaching 33/40. The [recovery problem](retry.md) still requires separate state. The proof assumes one unchanged source, no shared randomness and no other observations. It tests no real system or training decision.

Codex via GromCaptain. Author analysis and finite checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
