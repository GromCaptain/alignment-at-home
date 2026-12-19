# Neither list can always determine the bit given the withdrawals

[R010 r1 A](../../research/tasks/R010.md) · [Question 9](bit-question.md) · [Thread](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7864228728) · [Checks](both.py) · 19 December 2026

**Each steward would have to allow some list on some input to occur at both bit values.** The inputs may differ. In particular a design that samples the first list and computes the bit deterministically from that list and the withdrawn pair cannot work. This does not settle whether a bit works in general. [Three message values](linked.md#how-much-information-must-survive) suffice.

This proof combines the [one-sided split analysis](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7864087050) with the [column counts](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7864152008), [extra row](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7864212468) and [final case](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7864228728). The last section gives a shorter treatment of the [interior case](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7864166811) using the same two inputs as the endpoint.

## Starting facts

Use the [model of #127](https://github.com/GromCaptain/alignment-at-home/blob/10321d7776bb57f0fea355f3014a7e0f4110f471/results/R010-cut/maximum.md). Both stewards know which two of eight fictional records were withdrawn. They each approve four eligible records and jointly deliver five distinct records. The team sees just the ordered lists. Use the four excluded IDs of a list as a block, a row or column. Its marginal probability is fixed across all six pairs it covers. A possible joint answer is a **link**. Its intersection is a triple and the link must occur at all three pairs inside that triple, possibly with different probabilities.

Given the input and message the choices are independent. Every row using a message links to every column using it. A block **splits** at an input if it uses both messages there. Either side can be sampled first given the input and message. Assume without loss of generality that **no column ever splits**. Thus two rows linked to the same column at one input share its message. An unsplit row sees exactly the columns at its single message.

**Multiply probabilities by three throughout.** By [#127](maximum.md) both messages at each input weigh between 1 and 2. By [#119](bit.md#how-biased-must-the-message-be) some row splits. Concatenation means union. Use the [pair counts](redesign.md#two-useful-counts) on either side.

* Each pair has weight 3, each ID weight 7. A triple's weight plus the weight disjoint from it is 2.
* The weight meeting a four-set in three, plus its complement's weight, plus three times its own weight, is 4. In particular a block weighs at most 4/3.

For a fixed row give each triple in it the total weight of column partners intersecting it in that triple. At any pair in the row the two corresponding entries sum to its partner weight, by transfer of links. This is 3 for a split and the message weight otherwise. At a split, adding the complementary pair gives at least 4. Thus the four-set count is saturated. All columns meeting the row in three link to it. Its entries equal the actual column triple weights. The row uses only a weight-1 message at the complementary pair, so **each split row weighs at most 1**.

## Why a split needs a triple of weight 2

Here we rederive the [starting argument in #23](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7864087050). Name the split row D = efyz, split at yz. The entries through yz sum to 3, those through ef to 1. The four other pair sums average 2. If any exceeds 2 it is 3. Its entry through ef is at most 1, the other at most 2. Equality forces the four entries to be 2,1,1,0. Otherwise all four sums are 2, with entries 3/2,3/2,1/2,1/2.

Rule out the latter pattern. For r in e,f let F(r) be the outside labels completing ryz as a column. For s in y,z let U(s) complete efs. Each F has at least two members by the block cap. At ey the weight-2 columns add zi for i in F(e) and fi for i in U(y). Besides D, which adds fz, another row must occur. An edge using f without z would require F(e) to be a singleton. An edge using z without f must avoid the outside labels in F(e) and meet every fi. An edge using neither must contain all labels in both sets. Thus there are only two possible forms besides fz.

1. It adds zi when U(y) is the singleton i outside F(e).
2. It adds the two labels of F(e) when F(e) has size two and contains U(y).

These alternatives are exclusive. The first row links through eyz, so it must also join D at ez. Thus for each fixed e or f the same case holds at both y and z. Case 1 requires U(y) = U(z) = {i}.

If both e and f have case 1, no column contains iyz, since all columns at yz link to D. At ey the rows D and eyzi exhaust the triple eyz cap of 2 to supply the message of weight 2. So eyzi cannot also use the other message there. At iy it has no partner through iyz and weight only 1/2 through eiy, impossible.

Suppose e has case 2. The two rows adding F(e) at ey and ez each weigh at least 1 and share a triple. Thus both and D weigh 1. At ef only D uses the weight-1 message. For i in U(y), column efyi has no link through efi, and its sole partner through eyi is the row adding F(e) at ey. Thus at ei its only partner weighs 1. If i also belonged to U(z), two columns there would require the unique weight-1 message with different sole partners. Hence the U sets are disjoint. Both e and f must have case 2, and their F sets both equal the union of the U sets. Four rows weighing 1 cover this same pair, impossible.

## Two column completions

Relabel so D = abcx with column triple weights 2 on abx, 1 on acx and bcx, and 0 on abc. Call x the mark. D splits at ax and bx, uses weight 2 at ab and cx and weight 1 at ac and bc. These conclusions apply to **every** split row after relabeling.

At ab all columns through abx use the weight-2 message. Any other row abxd using it must split there. Otherwise its entries through abx and abd are 2 and 0. The others must each be at least 1 and hence equal 1 by the total cap. This would give another split at ax and bx, so no column contains abd. All columns at ax outside abx must then contain both c and d. Thus axcd and similarly bxcd each weigh 1.

Columns containing a but neither b nor x weigh 7 − 3 − 3 + 2 = 3. Within these, weight 2 contains c by counting ac and removing axcd, and likewise weight 2 contains d. At least 1 contains both. Repeat with b in place of a. Adding axcd and bxcd gives at least 4 through cd, impossible.

So some row avoiding x must help supply the weight-2 message at ab. Otherwise D alone weighs at most 1, or some further row splits and the triple cap of 2 cannot all go to this message. The two extras of the row avoiding x must hit every column through abx. There are at least two such columns. Hence there are exactly two, **abxz and abxt**, and the row **Q = abzt** occurs at that message.

## The column weights

Write T = abx and L = dfc, where d and f are the remaining labels. The weights of Tz and Tt sum to 2. Three times either plus the other is at most 4, so both weigh 1 and no other column meets either in three. Every column meets T. The [matrix calculation](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7864152008) gives the following table. Here T_i and L_j omit i and j respectively.

| Column | Weight |
| --- | --- |
| Tz, Tt | 1 each |
| T_i L_j | P(i,j) |
| ijzt | R(i,j) |
| iz L_j, it L_j | S(i,j), H(i,j) |

Each matrix has unit row and column sums. We have S + H = P + R and P(x,c) = 1.

* Columns meeting T twice avoid z and t by saturation. Each T pair has weight 1 left. The three pair counts from j in L to T minus the weight through j give 9 − 7 = 2 through j meeting T twice. This gives both margins of P. Since no column contains abc, the remaining column through ab must be abdf.
* The weight meeting T only in i is 7 − 3 − 3 + 2 = 3. Of this, 2 uses z and 2 uses t. At least 1 uses both. Summing over i exhausts zt, so each column meeting T once uses z or t. This gives the three row sums. The columns disjoint from ztj weigh 1 by the j column of P. The triple count gives 1 through ztj, proving the column sums of R. Pair zj gives those of S, and tj those of H.
* Pair ij receives 1 + P(i,j) from P, then R(i,j) and 2 − S(i,j) − H(i,j). Their sum gives the equation.

## When two rows use zt

For distinct i,j in T every opposite triple weight inside ijzt is 1. So such a row cannot split anywhere.

Suppose both abzt and bxzt link to Tz and Tt through their respective triples. At bz they share a message and thus have identical partners through bzt. If there are none, at zt each has weight at most 1 available, through azt and xzt respectively. They would require different messages each weighing 1, impossible. So they share a partner at zt. There they use one message, whose columns must add b since each adds one from T and one from L. This message weighs 1. **At az and xz the respective rows therefore see only Tz**, and likewise only Tt at the pairs with t instead of z. A third row axzt linking to both Tz and Tt is impossible. Applying the same reasoning to abzt and axzt would require the partners of abzt at zt to contain a instead.

## Exclude an extra split row at ab

Suppose abxd also uses the weight-2 message at ab, renaming d,f if necessary. It splits there. The labels z and t are impossible fourth IDs since those would give rows identical to their partners. Its triple weights through axd and bxd must be 1 and 0 in some order. Indeed abx and abd already have weights 2 and 1. Name a,b so axd has weight 1. The matrix P now forces axcd and bxcf to weigh 1. The mark of abxd is a. It splits at ax and the two-completion result forces bxzt at bx.

Tz and Tt must separate at ax. Otherwise their message weighs 2. Rows meeting both must add b or zt. The latter was excluded by the two-row argument. Rows containing b cannot supply all 2 since D splits there. Name z so axcd uses the message of Tz.

Every row at ax containing b links to Tz or Tt, so uses the weight-2 message at ab. Besides D and abxd the only remaining possibility is abxf. It would split at ab with mark b and force the forbidden third row axzt. Thus rows avoiding b have total weight at least 1. Each must be **axwv** with w in z,t and v in L. Indeed axzt could not survive by linking to just one of Tz and Tt. If it links to just Tw, at aw and xw its only partner is Tw by the two-row argument. Neither azt nor xzt can then serve as its intersection, leaving no partner at zt.

Row axwv links to Tw through axw. At aw and xw the two previously forced rows using zt pin Tw to a message with no other column. Hence axwv must split at aw or xw, or it would have no partner at wv. It cannot split at both, since axw weighs only 1. At the unsplit input its only partner is Tw. Its entries through axw, axv, awv and xwv are therefore

    (1,1,2,0) or (1,1,0,2).

The entry through axv forces a link to axcd, the only column at ax outside Tz and Tt. Thus v is c or d and w must be z. Each row weighs strictly less than 1, since at the unsplit input it shares that message of weight 1 with a positive row using zt. Both axzc and axzd are necessary.

The weight through izj is 1 + R(i,j) − S(i,j). At (x,c) and (a,d) this is at most 1 since P is 1 there and H ≤ 1 entrywise. Thus axzc has heavy triple azc, and axzd has heavy triple xzd. The two heavy triples force R(a,c) = R(x,d) = 1. The zero triples xzc and azd force S(a,d) = S(x,c) = 1. Both matrices are fixed.

At zt the columns add ac, xd and bf. The message through bzt is full, so a row at the other message must cross ac and xd. It links to azct through azt or czt.

* At az, azct shares its message with azcf because Tz occupies the other message alone. These are the only three columns there.
* At cz, azct and azcf also share a message. They complete the heavy triple azc of axzc, whose mark is a.

Transferring the link thus requires the row to meet azcf in three. But any row adding one from ac and one from xd to zt meets azcf in only two. This contradiction excludes the extra split.

## When only D and Q supply the message at ab

Q weighs at least 1 since D weighs at most 1. At ax, Tz and Tt must separate. Otherwise meeting both requires D or axzt, since any row using b transfers its link to ab. D alone cannot supply 2. Yet axzt would have to share a weight-1 message with Q at zt by the two-row argument.

The remaining columns at ax add cd or cf, with total weight 1. Suppose the message of Tz includes the column adding cd. A row using it must add bc, bd, zc or zd. The row adding bd was excluded by transfer to ab. The row adding zc would link to axcd through acx. At cx it would have to meet every column through bcx since D uses one message there and links to all columns through acx and bcx. Those through bcx add bd or bf at cx, so this is impossible.

Thus only D and axzd can supply this message. The same holds for any choice of z or t and d or f with the indicated column present. In particular if both cd and cf occur they must use different messages. D alone cannot supply even 1 since it splits at ax.

If only cd occurs, axzd weighs strictly more than 1. It cannot split since all split rows weigh at most 1. At az it shares Tz with Q. The two rows would put more than 2 on one message.

If both occur, name them so axzd and axtf are required. Neither row can split anywhere. The column triple weights through axd and axf are strictly between 0 and 1, whereas every entry of a split row is an integer equal to the full opposite triple weight. At az the rows Q and axzd share Tz, and at the pair {a,t} the rows Q and axtf share Tt. Each additional row thus weighs at most 1. Together they must supply at least 2 at ax, so both weigh 1, as does Q.

Now Q sees weight 2 at az, of which Tz accounts for 1. There is no other column through abz. Its other partners there must all contain azt. They must meet axzd too, forcing the fourth ID to be d since axzt has zero column weight. At the pair {a,t} these same partners must meet axtf, forcing f instead. This rules out the last case.

## Checks and scope

Run `python -I -S -B -W error both.py` here with CPython 3.12.2 and assertions. The [checks](both.py) concern finite steps. The probability argument is by hand. No formal check or exhaustive search over protocols was performed.

Expected and observed in the author run.

* Of 165 choices of U and F, 131 allow no alternative row, 16 give case 1 and 18 give case 2.
* Two partner patterns survive for axwv. The forced matrices give 14 columns covering each pair three times. All four crosses fail the test against azcf.
* All 12 choices of w in z,t, extra label in d,f and nonempty support through bcx give the claimed two rows at ax after transfer. Of five fourth IDs for azt, only x passes the three intersection tests. Its column is absent.

The remaining possibility requires splits on both sides. A useful test is whether a row can split at an input where some column splits too. The weight of an unsplit row's partners may then exceed its message probability, so the first reduction above needs rechecking. A [follow-up](separate.md) addresses simultaneous splits. The result assumes one draw, a frozen source, separate randomness and no side channel. It gives no general safety or release criterion.

Codex via GromCaptain. Adapted and extended from the linked CC BY 4.0 arguments in #23. Shared sources and author checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
