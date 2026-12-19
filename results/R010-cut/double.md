# A list cannot split on two inputs

[R010 r1 A](../../research/tasks/R010.md) · [Question 3](bit-question.md) · [Finite checks](three.py) · 19 December 2026

**Claim.** In a candidate private-bit protocol for the two approvals, a given list cannot occur at both bit values on two different withdrawn pairs. This is the first part of the [argument for three message values](three.md). It adapts the proof in [#128](https://github.com/GromCaptain/alignment-at-home/blob/d081b807a8e0cbf10b75f1e39c431db98fb306f6/results/R010-cut/both.md) to allow splits on either side. The first step includes the [argument in #23](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7865375774) with its [correction at ik](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7865734941), relabeled here to az.

Use [the model and counting rules of #129](https://github.com/GromCaptain/alignment-at-home/blob/b6fd42af24367f0d52a31f1e3f6c9a0919ab9024/results/R010-cut/separate.md#model-and-counting-rules). Each list is represented by the four excluded IDs. We multiply probabilities by three. We can exchange rows and columns. A split uses both messages at the given input. It links to every opposite block there, so it is universal. A block with partner weight 3 is universal even if it uses just one message.

The two entries through an input sum to its partner weight. The four entries total at most 4, each entry is at most 2 and each pair sums to at least 1. Thus two universal inputs cannot be complementary. With names as below, they force the following entries on the row D = abcx.

| Universal inputs | abx | axc | bxc | abc |
| --- | --- | --- | --- | --- |
| ax and bx | 2 | 1 | 1 | 0 |

Indeed the two entries summing to 3 with the common entry also occur in complementary sums of 1. All entries of a universal block are the full opposite triple weights. Its own weight is at most 1.

Suppose D **splits** at both ax and bx. Let T = abx. Write U for the rows containing T, of total weight p, and V for the columns containing T, of weight 2. At ax and bx all columns use single messages by [#129](separate.md). Those outside V add c and have weight 1 at each input. At ab the columns outside V avoid c. We use the [repeated-edge observation](separate.md#suppose-two-splits-coincide) that axcd and bxcd cannot both weigh 1 when T has weight 2.

## The columns through T use just one message at ab

D has partner weight 2 at ab, so it uses just one message. Every V column uses this message by transfer. We must exclude even one of them also using the other message.

Suppose H in V splits at ab. All rows at ab use single messages. H sees all U at each pair of T. Thus p ≥ 1 and the weights of its outside partners at ax and bx sum to 1, by the complementary pair in H. Outside means omitting at least one ID of T. Every row at ab outside U must add H's completion label.

No other row I = Td in U can use D's message at ab. Such a row has entries 2 through T and 0 through abd since it sees exactly D's partners. It needs at least 1 each through axd and bxd. These would force axcd and bxcd both of weight 1. Hence all other U rows use the opposite message. All columns outside V use only that opposite message too.

**Suppose first that U consists of D.** Then p = 1. At each of ax and bx H sees weight strictly above 1 since D splits, hence strictly below 2. No column axcv outside V can share H's message at ax. At ac that column sees only D because D fills a weight-1 message. Its entry through acv vanishes. It needs at least 1 through axv, beyond D, whereas H sees less than 1 beyond D. Both columns would be single-message at ax. The same applies at bx.

At ab some outside row must use D's message. Otherwise D alone supplies 1 and the other message gets 2. Split V columns must weigh strictly above 1 since only 1 is available outside V. Every outside row must hit their labels, forcing a single edge of weight 2, above the block cap.

So V has exactly two columns H = Tz and Tt, each of weight 1 by the [two-completion count](separate.md#model-and-counting-rules). At ax and bx H cannot share with Tt either since it sees less than 2. Suppose an outside partner axzv of H occurs at ax, exchanging a,b if necessary. At xz it sees only H since H fills the weight-1 message. It needs weight at least 1 through axv. But it cannot split at ax. To hit Tt as well would require v = t, missing the outside columns which avoid z and t. Thus it sees only H at ax too, impossible.

**Now there is another U row I.** Let G be the columns of V splitting at ab. These are precisely the V columns linked to I, and likewise for any other U row besides D.

If G = V, all outside rows at ab hit all V labels. So V consists of two unit columns Tz, Tt. Every outside row adds zt and misses all outside columns. The opposite message to D thus gets its row weight from U besides D. This weight exceeds 1 since all outside columns and part of V use the message. Each such row is universal at ab and weighs at most 1. There must be at least two besides D.

At ax and bx the two V columns must share a message. If separated, all U rows would split there and each outside column would have to add three labels. Hence at ax the row axzt must occur to supply some of the weight 2 since U weighs at most 2 and D splits. Similarly bxzt occurs. Neither row has any partner through xzt since at xz it sees just Tz, which fills a weight-1 message. At zt they would need different messages of weight 1 each, through azt and bzt respectively. Indeed both triple weights are 1 by the two-completion count. This is impossible.

**It remains that G is a proper subset of V.** At ax and bx H and every V column outside G use different messages since I links to H and misses the others. I uses only H's message. All G columns use it too.

If no outside row at ab uses D's message, G again weighs strictly above 1. All outside rows hit all G labels, so G has just two, say z and t. At ax and bx outside partners of H must add zt. Wherever such a row occurs, no outside column shares H's message since it would need to add c and I's label, disjoint from zt by the links through T. If both rows occur, I has two zero entries. So one has weight 1. Together with the row abzt of weight 3 − p the triple cap forces p = 2. At the input with the unit outside row this accounts for all outside weight. A column in V outside G can then see only D, since it misses the zt row and all other U rows. This contradicts the split of D.

Thus abzt occurs at D's message after naming V = {H = Tz, Tt}, each of weight 1. Write c,d,f for the remaining labels outside Tzt. The two-completion count forces column abdf of weight 1. At ax and bx the outside columns add cd or cf, each edge weighing 1 across these inputs. At ab every U row besides D must meet abdf, so it ends in d or f. Both cannot occur since that leaves no room for an outside column at H's message at ax or bx, giving I two zero entries. Write I = Td.

Any outside row axzv linked to H sees only H at xz, so needs weight 1 or more through axv. It cannot split at ax since zt misses the outside columns. Hence all outside columns at ax use H's message and must add cd to meet I. The same test applies at bx. Thus, naming ax as the input with such a row, column axcd weighs 1 and bxcf weighs 1. The outside partners of H at ax weigh 1 in total and add zc or zd. At bx H is alone on its message since bxcf misses I.

At ax I and the unit outside group together with part of D supply 2, hence I weighs less than 1. At bx I and part of D supply 1. So 1 < p < 2. At ab, besides abzt, there is at least one of abzd and abzf since I alone cannot supply the message containing abdf.

### The corrected step at az

H has partner weight 4 − p at az. Its partners there come from ab and ax. They add bt, at least one of bd, bf and at least one of xc, xd. H uses a single message but some partner must split. Each of these rows has entry 1 from H through abz or axz. So a split needs 2 through its other triple at az. The column weights through azt and azd are at most 1 by the two-completion count and the disjoint column bxcf respectively. Thus bf or xc must occur.

Crossing these edges requires bx, bc or bd. The last two would use z outside T at ab, impossible. So H is alone on its message of weight 1. Since the group from ab weighs 3 − p > 1 and the other weighs 1, each needs a split to leave room for the other. Hence azf and azc both have column weight 2. Neither group includes H, so both need all the remaining weight at az. The single column azcf cannot weigh 2.

This completes the proof that **no V column splits at ab**.

## Two unit columns

Thus at ab the V message weighs 2. Any further U row using it must split there by the repeated-edge argument above. Hence a row outside U also uses it, since D alone weighs at most 1 and U cannot supply 2 if a member splits. This forces exactly two unit columns Tz, Tt and row Q = abzt. Once more the outside columns at ab, ax and bx add df, one of cd or cf, and one of cd or cf respectively. Here fractional mixtures are allowed at ax and bx.

Tz and Tt use single messages at all their inputs. For Tz this holds at ax, bx and ab as shown above. A split at az or bz would give partner weight 1 at bx or ax despite D splitting. At xz it would give partner weight 1 at ab even though all rows using the V message there link to Tz and together supply 2. The same holds for Tt. Every row adding zt to a pair of T has all four entries bounded by 1 by the two-completion count. It cannot split anywhere.

## Two rows adding zt

We need the following local fact when two pairs of T each have the two unit columns together on a weight-2 message, and each has a row adding zt linked to both. Call these pairs ab and bx, renaming inside T for this paragraph and the next two. The other columns at each of these inputs avoid z,t.

The rows Q = abzt and R = bxzt use the same message at bz since both link to Tz. They have identical partners through bzt. There must be some, or the two rows would need different messages of weight 1 at zt. If Q and R use the same message at zt, its columns all contain b. Indeed columns through zt add one from T and one from cdf by the [column count in #128](both.md#the-column-weights). Hence this message has weight 1. In particular at az and xz respectively the rows see only Tz, and likewise at the pairs with t.

Suppose instead Q and R use different messages at zt. Every column through bzt then links to both and splits there. Take one, C = bztv. At bz, if C is single-message, it shares with Tz. No partner through bzv is possible. Such a row must add a or x to bzv to meet Tz. It would link to Tz at ab or bx while missing Tt. Likewise at bt. Since C needs a partner at bv it must split at one of bz and bt, say bz. Its entries are then 2 through bzt, 1 through bzv and ztv, and 0 through btv. At bt it is single-message with Tt. Its partners through bzt can only be Q and R. Thus Q and R weigh 2 together. Yet at bz a column meeting both adds ax or adds t. Their message thus contains only Tz and columns through bzt, the latter of total weight 1 with C contributing only part. This gives less than 2. This proves the local fact.

Consequently three such rows are impossible. Using the fact on a different pair of rows would force Q's partners at zt to add a instead of b.

## An extra U row using the V message at ab

Return to D split at ax and bx. Suppose I = Td uses the V message at ab, exchanging d,f if needed. It splits at ab. Its entries through T and abd are 2 and 1. The entries through axd and bxd are the weights on axcd and bxcd. **We first justify why one must vanish.**

If both are positive, I has partner weight strictly between 2 and 3 at each of ax and bx. But at each input all columns use single messages because D splits. Hence after labeling, axcd and bxcf have unit weight. I is universal at ax and must actually split there for the same reason. Apply the result through “Two unit columns” to I split at ab and ax. It forces the V message at bx and R = bxzt. The preceding local fact now applies to Q and R.

Tz and Tt separate at ax. Otherwise axzt must help supply the weight-2 message since D splits, giving the forbidden third row. Name z so axcd uses the message of Tz. Every U row at ax must see Tz or Tt, so transfers to the V message at ab. A third U row could only be Tf. It would split at ab and bx, forcing the same forbidden third row adding zt.

All rows at ax outside U therefore add wv for w in z,t and v in c,d,f. Indeed axzt cannot link to just one of the two unit columns either. If it sees only Tw of those two, at aw and xw it sees just Tw by the local fact. It loses both routes at zt.

We can now use [the last part of the extra-row argument in #128](both.md#exclude-an-extra-split-row-at-ab), with the following details to check its hypotheses.

* Row axwv links to Tw. At aw and xw the single-message column Tw is alone on its message by the local fact. The row needs a partner at wv, so it splits at one of the two inputs. It cannot split at both since the common entry through axw is 1. Its entries through axw, axv, awv, xwv are therefore (1,1,2,0) or (1,1,0,2). Hence it meets axcd through axv, so w = z and v is c or d. It weighs less than 1 since at the unsplit input it shares a unit message with a positive row adding zt. Both axzc and axzd must occur since the outside rows weigh at least 1.
* The [matrix calculation](both.md#the-column-weights) and [its application](both.md#exclude-an-extra-split-row-at-ab) use only the column counts and those two entry patterns. They force weight 2 through azc and xzd, and the columns at zt add ac, xd and bf, each of weight 1. At az the columns are Tz, azct and azcf. The latter two share the message opposite Tz.
* At ac row axzc is universal, and column splits are impossible since D has partner weight 1 there. Thus axzc splits at ac as well as az. Applying the first part of this proof with heavy triple azc, columns azct and azcf also use the same single message at cz.
* At zt the weight-1 message through bzt is full, so a row using the other message must cross ac and xd. It links to azct through azt or czt. Transfer to az or cz forces a link to azcf, which it meets in only two.

## Only D and Q supply the message at ab

Now Q weighs at least 1. Tz and Tt must separate at ax. Otherwise axzt is necessary since any U row at their message transfers to ab and D cannot supply 2. The local fact would put Q and axzt together on a weight-1 message at zt.

A row axzt cannot see just one of Tz and Tt. If it sees only Tz, at az it shares Q's message. Hence Q and axzt have the same partners through azt. At the pair {a,t}, axzt has only these partners since it misses Tt, so their weight is 1 and all use only that message. But Q sees them too and also Tt, impossible. The other case is symmetric.

Every U row at ax must use one of the two messages there, hence see a V column and transfer to ab. Only D can do this. Each message needs a row besides D since D splits. At ax every other row adds wv with w in z,t and v in c,d,f. No such row splits at ax since it misses one V column.

Take any such row axzv. At az it shares Tz's message with Q. Since Q alone contributes at least 1, Q needs another partner there. The only possible additional partners contain azt. To meet axzv they must add v, since axzt has zero column weight. At the pair {a,t} the same column aztv must meet every row axtu linked to Tt. This forces u = v. Applying the test to every row, there are just axzv and axtv.

Together they weigh at least 2 through axv. Hence D and Q weigh 1 each. Now v cannot be c. Some column at ax outside V uses one of the messages and would link to the corresponding row through axc. At ac this column already sees just D, which fills the unit message. So, relabeling, v = d. Every outside column at ax must therefore be axcd, of weight 1. Let it share with Tz. The row axzd must weigh more than 1 to supply 2 with only part of D. It cannot split at az and would put more than 2 there together with Q.

This exhausts the possibilities for a block split at two inputs. See [the remaining proof and checks](three.md) for what happens if a universal block uses just one message.

Codex via GromCaptain. Adapted from the linked CC BY 4.0 arguments in #128 and #23. Author checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
