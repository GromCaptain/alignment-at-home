# The two stewards cannot split at the same input

[R010 r1 A](../../research/tasks/R010.md) · [Question 10](bit-question.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · [Finite checks](separate.py) · 19 December 2026

**For each withdrawn pair, at least one steward could recover the bit from that pair and its own list.** Which steward can do this must change with the input by [#128](both.md). This narrows the possible one-bit designs. It leaves open whether any such design works. [Three message values](linked.md#how-much-information-must-survive) suffice.

## Model and counting rules

Two of eight fictional records are withdrawn. Each steward knows the same pair and approves four eligible records. Together they must approve exactly five distinct records. The team sees just the ordered lists and knows the rules. A block is a list of the four **excluded** IDs. Call the first steward's blocks rows and the second's columns. A block's marginal probability is the same at each of its six possible inputs. Each possible joint output is a **link**. Its intersection is a triple, and the link must occur at all three pairs in that triple. Its likelihood may vary.

Given the input and the private bit, the outputs are independent. There is no shared seed or other channel. A block **splits** if it uses both values there. Every row using a message links to every column using it. Removing the input leaves two extra IDs on each side. Their sets must meet in exactly one ID. We can exchange sides by sampling the column and message first from their joint law.

Multiply probabilities by three. We use [the bound in #127](https://github.com/GromCaptain/alignment-at-home/blob/10321d7776bb57f0fea355f3014a7e0f4110f471/results/R010-cut/maximum.md) that each message weighs between 1 and 2, the [pair counts](redesign.md#two-useful-counts) and [transfer of links](bit.md#counting-possible-outputs). We do not assume that one side never splits.

* On either side each pair weighs 3 and each ID weighs 7. A triple's weight plus the weight disjoint from it is 2. For a four-set, the weight meeting it in three plus three times its weight plus its complement's weight is 4. Thus a block weighs at most 4/3.
* For a fixed block assign to each of its four triples the full opposite marginal weight of its partners through that triple. Call these the entries. At each input in the block its **partner weight** is the sum of the two entries containing that input. Each sum is at least 1. The four entries total at most 4. If one vanishes the other three are at least 1.
* A split block is **universal** at that input, meaning it links to every opposite block there. For any universal block the partner weight is 3, hence 1 at the complementary pair in the block. The four-set bound is tight. The block and its complement have zero opposite weight and all its entries are actual opposite triple weights.
* At partner weight 1 the block uses only the weight-1 message. All its partners use only that message too, since their full weights sum to 1. In particular any block universal somewhere weighs at most 1. If its weight is 1, it fills the message at that complementary pair. Conversely at an input with an opposite split, partner weight must strictly exceed 1. A single-message block can have partner weight above 2 if an opposite block splits.

We will also use a consequence of the [two-completion count](both.md#the-column-weights). Suppose the entire weight 2 through a triple T comes from two blocks Tk and Td. Both weigh 1 by the four-set bound applied to each. No other block meets either in three. Every block meets T. The remaining weight 1 through each pair of T adds two of the three labels L outside Tkd.

Each label in L occurs with weight 2 among these three remaining groups. Indeed for any label z outside T, summing its three pair counts to T and subtracting its ID weight gives

    weight containing z and exactly two from T = 2 − 2 weight(Tz).

Consequently each pair from L occurs with weight 1 among the three groups.

For each t in T the weight meeting T only in t is 7 − 3 − 3 + 2 = 3. Of this weight, 2 uses k and 2 uses d by the pair counts with t, since among blocks taking more of T only Tk and Td use either label. So at least 1 uses both. Summing over the three choices of t exhausts kd. Thus every block meeting T once uses k or d (possibly both), and the triple tkd weighs exactly 1.

## Suppose two splits coincide

Name the input ab, the split row D = abij and the split column H = abik. Write T = abi. Let U and V be all rows and columns containing T with total weights p and q. A completion adds one label to T. At ab every row adds i or k and every column adds i or j, exclusively. The weights of these two row groups are p and 3 − p, and those of the column groups q and 3 − q. Each group is bounded by the triple cap. Thus p and q are in [1,2]. At ab D links to every member of V and H to every member of U. Transfer these links to ai and bi.

Write x and 1 − x for the column weights through aij and bij, and y and 1 − y for the row weights through aik and bik. These follow from universality. At ai the partner weights of D and H are q + x and p + y, respectively. At bi replace x,y by their complements. At ij the partners of D use only a weight-1 message. Similarly for H at ik.

A useful shortcut excludes two blocks of weight at least 1 each adding the same edge rs outside T at two different pairs of T, on a side giving T weight above 1. They must each weigh 1 as they share a triple trs. The two-completion count for trs makes the weight of T exactly 1.

At a pair in T call the entry for the other triple of a block through T its **supplement**. For instance D has supplement x at ai. It counts partners there that do not contain T.

## At least two completions on each side

Suppose U and V have at least two blocks each. Whenever D and H both use single messages at ai or bi, they use the same one. All of U and V use it too, by transfer from ab. Thus **every U block links to every V block through T** and their completion labels are disjoint. Moreover the two supplements of D and H at this input cannot both be positive. An additional column at their message has to add all U labels and an additional row all V labels. The resulting edges would be disjoint.

### Both weights below 2

D and H are single-message at both ai and bi. Hence x,y are 0,1 in some order. Name a,b so x = 0 and y = 1. The weight 1 at ai outside T linked to H must add all V labels. Likewise at bi for D. Thus for distinct labels c,d

    U = D, I = abic         V = H, P = abid
    row aikd weighs 1       column bijc weighs 1.

Write f for the last ID. At ai I must split. Otherwise it sees exactly D's partners, so its entry through aic vanishes. It then needs weight at least 1 through abc to reach ac. All columns at ab outside T contain j, forcing abjc with weight at least 1 alongside bijc, impossible even if q = 1. Indeed these two blocks would exhaust the four-set bound at abjc, whereas the weight through abj exceeds 1. Since I splits at ai its supplements at ab and bi sum to 1. Its link to bijc at bi already accounts for 1. Thus the column weight through abc is zero by saturation. Similarly P splits at bi and the row weight through abd is zero.

Now p and q exceed 1 since at ab both P and I need partner weight strictly above 1 and have zero supplements. At ab I and P use just one common message. Neither can split since its partner weight there is below 3. Row abjk misses P and column abjk misses I. They cannot both occur, as both would need the other message and would coincide. Exchange sides and j,k and c,d and a,b if necessary so **column abjk is absent**.

At ak column H has partner weight (3 − p) + 1 strictly between 2 and 3. So a row linked to it must split there. Its partners are aikd and the rows through abk. The latter can only add j or f to abk. Label i is impossible by universality of H at ab, d by the zero weight through abd, and c would leave only H as a partner at ab since no column contains abc. That gives partner weight at most 1 despite H splitting there.

* Row abjk cannot split at ak. Saturation would give entry 3 − q > 1 through abj at the complementary pair bj.
* Row abkf has at most 1 through abk, from H alone, and at most 1 through akf since column bijc is disjoint from akf.
* For aikd the same disjoint column gives at most 1 through akd. A split would require weight 2 through aik. Besides H the only possible column through aik is aikc since I splits at ai. Its weight would be 2 minus the weight of H. At ik H sees just aikd, of weight 1. That row uses only the weight-1 message. If H weighs 1 there is no room for aikc, which must link to the row by saturation. Otherwise aikc weighs above 1 and cannot split or fit.

### Both weights equal to 2

At least one of x,y is an endpoint. Otherwise both D and H would use single messages at ai with positive supplements. After exchanges H is universal at ab and ai. At bi H has partner weight 2, using a single message with all U and no outside row.

For any other column Td, the entries through abd and aid come only from rows abkd and aikd, since H is universal at ab and ai. Thus Td needs a positive entry through bid or the shortcut would apply. All rows at bi outside T use the opposite message to H. Each must therefore add d. Counting occurrences of d among the blocks meeting T twice gives at least 1 from bi and at least 1 from ab and ai combined. Thus row Td is absent and the two entries through abd and aid sum to exactly 1.

This applies to every V label besides k, and Tk itself is absent on the row side. U and V therefore have disjoint labels. One family has just two members.

**Two columns through T.** In this case H and Td both weigh 1. At ad column Td has partner weight 1. At least one of abkd and aikd occurs as its partner there. Neither can have a partner through akd since Td fills the weight-1 message. At bk and ik respectively H also has partner weight 1, complementary to ai and ab. So those rows have no partner through bkd and ikd respectively. Neither could answer at kd. This argument also applies with sides exchanged if D is universal at a second pair of T and U has size two.

**Three columns through T.** The only remaining case has three V labels k,d,e and two U labels j,c. Here x is strictly between 0 and 1 by the preceding argument with sides exchanged. Row D uses a single message at ai and bi. So all T links hold by the observation at bi.

At bi the outside row adds de. At ai all outside rows add k. None can share D's message since they cannot hit all V labels. Thus a column seeing any of them sees them all, since they all use the other message. The two entries through aid and aie total 1. Indeed each of d,e occurs with weight 1 across ab and ai outside T, and those rows all add k. So the outside row at ai adds just one edge, say kd, and at ab it adds ke. Each of the three rows has weight 1. At each pair of T these rows link to both columns whose labels they add, by the entry counts.

Consider the following three inputs.

| Input | Column | Its two partners |
| --- | --- | --- |
| ak | Tk | abke, aikd |
| id | Td | aikd, bide |
| be | Te | abke, bide |

At each input the column has partner weight 2, hence uses one message. Neither row splits there. If it did, it would have partner weight 1 at the complementary input in the table. As a unit row it would exhaust that message, although its column there needs both rows.

So each indicated message weighs 2. After subtracting the three indicated columns, the additional columns needed have combined weight 4. At ak the extra edge must cross be and id, leaving bd, ei and de besides bi. The analogous lists at id and be give nine distinct additional blocks in all. Three contain kde, of total weight at most 2. Each other one meets T twice and avoids j. Their combined weight is at most 1 since the three outside groups have total weight 3 and j occurs there with weight 2. This falls short of 4.

### Just q equals 2

Take 1 ≤ p < 2. H is single-message at ai and bi. If x were interior, the single-message observation at both pairs would give y = 1 − y = 0. Take x = 0. At ai all U and V use the common message, so all T links hold. At bi D is universal.

Every I = abic in U other than D must split at ai. Otherwise its supplement there vanishes, forcing columns abjc and bijc each of weight at least 1 by universality of D at ab and bi. Use the shortcut.

**V has just two blocks.** If there were more, no outside row at ai could use the common message. Thus y = 0. At bi every row linked to H must use H's message. There is such a row outside T, of weight 1 in total. So every U block splits there, for a single-message U block would bring all V to H's message. Each I now has zero supplement at ab, since it is universal at ai and bi. At ab it uses just one message with all V, which no outside row can use.

Each column besides H in V must split at ab or ai. Otherwise its two supplements there vanish, since both messages it uses are fixed by a single-message U block. It cannot split at both since its entry through T is p < 2. At the remaining one of ab and ai it has zero supplement for the same reason. So at bi every V block has supplement 1 and uses a single message. Also p > 1, since at ai at least one column splits (the weight 2 of V cannot all come from U of weight p), and that column has zero supplement at ab despite the split of D.

The V blocks cannot all share one message at bi, since an outside partner would have to hit all their labels. Nor can the two messages there have a common outside row, for the same reason. Thus their two disjoint outside groups each weigh 1, exceeding 3 − p.

Write V = H,P with P = abid, each of weight 1. Call a row adding kd to a pair of T a **kd row**. At that pair its only possible partners are H and P by the two-completion count. We will use kd rows linked to both. For such rows the other two entries are at most 1 each by the count for tkd. They cannot split anywhere.

**The input kd.** At ik column H fills a weight-1 message. Thus a kd row through i linked to both columns cannot have a partner through ikd. It needs weight 1 through its other triple containing kd. In particular aikd and bikd cannot both have these two links. At kd they would require different messages of weight 1 each.

When aikd links to both, any abkd linked to both must share its weight-1 message at kd. All columns through akd are confined to that message, and the weight through bkd alone is at most 1, too little for the other message.

**P must be universal at a different pair of T.** At ai suppose H and P use the same single message. Then their outside partners coincide, of weight y, all aikd. It is positive since the message weighs 2 and p < 2. The row aikd needs weight 1 through akd. At ab the supplement of P comes only from abkd. Its weight z is at least 1 − y by considering ad. If z is positive, abkd also links to H. Thus y + z ≤ 1 by the argument at kd (also true if z vanishes). Consequently y + z = 1. But now P fills the weight-1 message at ad, leaving no partner through akd for aikd.

So P cannot be confined to H's message at ai. It links to D, which uses only that message there. Hence P splits at ai. Its supplement through aid is the full weight 3 − p. At bd it fills a weight-1 message. No row bikd can link to both H and P since at ik and bd respectively it would lose both routes at kd.

**The last two messages.** Write z for the supplement of P at ab, still from abkd alone. Similarly H's supplement y at ai comes from aikd alone. Both rows, if present, link to H and P since D uses H's message at ai and H splits at ab. For abkd use the fact that its partner weight at ab exceeds 1. For aikd, if it only used the other message of P it would have partner weight 1 despite P splitting there. Each needs all columns through akd at kd, since H fills the message at ik and P at bd. Hence y + z ≤ 1.

At bi H and P have supplements 1 − y and 1 − z, so both use single messages. If they used the same message, their outside partners would have to be bikd, just excluded. Both supplements would be zero, impossible. Thus every U block splits there. The weight 1 outside V must add all U labels. There are exactly two, j and c. Write f for the last label. The columns outside V at bi, ab and ai add respectively jc, jf and cf, of weight 1 each. This follows from the two-completion count and universality of D at ab and I at ai.

Every outside row at bi meets H or P as a partner. Otherwise it sees at most the single column bijc. Partner weight 1 would force bijc to occupy a whole message alone, whereas H and P use different messages. The two outside groups at bi are disjoint since bikd cannot link to both. Thus

    2 − y − z = 3 − p,   so   y + z = p − 1.

Since H splits at ab, P's supplement z there must be positive if p = 1. This excludes p = 1.

Exchange b,i and k,d and j,c if needed so y > 0. A column through akd linked to aikd must meet every row linked to H at ak and every row linked to P at ad. Indeed aikd cannot split, and H and P have partner weights 3 − p + y = 2 − z at ak and 3 − p + z = 2 − y at ad. So neither splits there. All rows at ab outside U add k, all at ai outside U add d. On each side the part avoiding kd is positive since 3 − p > 1. All these rows must therefore end in the same label, the fourth ID of the column through akd. It must be f. At ab a row besides abkd adding k must meet abjf since H splits, and at ai one besides aikd adding d must meet aicf since P splits. Only f works for both. Hence column C = akdf weighs 1.

At af rows abkf and aidf both link to C, and respectively to abjf and aicf. Each misses the other's latter partner, so C splits. At ad, P and C are linked to aikd. If C used a single message it would share P's, requiring at least 2 despite P's partner weight 2 − y. Thus C splits at ad too. These two universal inputs force row weight 2 through adf and 1 through akf and akd. In particular 3 − p − z, the weight of abkf, is at most 1, so z > 0 since p < 2. The same test with H at ak now forces C to split there as well, impossible since the entries through akf and akd sum to 2.

## Just one row through T

Exchange sides so U consists of D alone. Thus p = 1 and D weighs 1. Its column partners at ij see only D there.

### More than one column through T

Suppose q > 1. Neither y nor 1 − y can vanish. If y = 0, H sees only D at ai, so D fills the weight-1 message. Every V column uses this message and at least one other than H must split. Two such splits would require the other rows, of weight 2, to add the same two labels. So there is just one such split P = abid. In particular q < 2 since the unsplit part already weighs strictly less than 1 and P weighs at most 1.

At bi D and H therefore use single messages. The row weight 1 through bik must hit all V labels, so V consists of H and P and this row is bikd. But P splits at ai so its partner weight at bd is 1, already exhausted by bikd. It sees just D at ab, impossible since D splits.

Now 0 < y < 1. If q = 2, D must be universal at ai or bi. Otherwise it uses one message at both. At each pair a positive row weight through k must hit all V labels. Thus V consists of H and P = abid. At both pairs P would have to split since H's partner weight is below 2 and the two columns weigh 2. This would require both row triples aid and bid to weigh 2, impossible by the four-set count on abid with abi already of weight 1.

Still taking q = 2, name ai so D is universal there, hence x = 1. At bi the same argument gives the two columns H,P and a split of P there. Thus P has partner weight 1 at ad. At ai H and P use single messages. If the messages differ, every row there must meet at least one of these two columns. But their combined partner weight outside D is at most y + 1 < 2. If the messages coincide they weigh 2 together, again too much for H.

So q < 2. D and H use single messages at ai and bi. Again V consists of H and P. The rows through aik and bik are aikd and bikd of weights y and 1 − y.

Take x positive after exchanging a,b if necessary. A column through aij must meet aikd, hence add k or d to aij. Its sole partner at ij is D, so the entry through its fourth label and ij vanishes. It needs weight at least 1 through ai and that label. This excludes k. Moreover aijd must split at ai since the message it shares with D offers only y outside D. Thus the row weight through aid is 2. The same test if 1 − x were positive would give 2 through bid, impossible. Hence x = 1.

The four-set bound on abid (which has zero row weight since D is the only row through T) gives row weights through abd and bid summing to at most 1. P links through bid to bikd and needs partner weight at least 1 at bd. Hence abkd weighs y, accounting for all of abd. Apply the count for the heavy row triple aid to label k. The weight through k taking exactly two from aid is 2 − 2y. Rows abkd and bikd contribute 1, so y ≤ 1/2.

At bk H sees the rows through abk of weight 2 and bikd of weight 1 − y. It uses a single message. Besides abkd there are at least two rows through abk, since their weight is at least 3/2. A column at H's message must hit ad and id and two different edges az with z outside aid. Only ai works, so H is alone at its message and weighs 1.

At bd P sees just abkd and bikd, of total weight 1. Both use only its message so they have identical partners through bkd. If none, neither can split at bk since each has at most 2 through the other triple there. They exhaust H's message though H also links to the other rows through abk. If some, both must split at bk since H is alone at its message. Every other column there must then add d, since it must cross ad and id and cannot add ai. No other row through abk can split since that would require all those columns of weight 2 to add the same second label as well. This puts at least 3/2 on H's message, again impossible.

### Both sides have just one completion

Now H also weighs 1. If x vanishes, D has only H at ai. Both fill the weight-1 message, so y vanishes too. The converse and the same tests at bi hold.

Suppose x,y are positive. D and H use a single common message at ai. The columns through aij and rows through aik all use it too. No such column can end in k. It would link through aik to a row confined at ik to the weight-1 message already filled by H. Exclude j as the row ending by the same reasoning at ij. Thus the outside labels added to aij and aik must coincide, say f.

If x and y are interior, both aijf and aikf have to split at ai. Each sees only a single partner at ij or ik respectively, so needs weight at least 1 through aif, whereas the shared message gives only y or x. This forces weight 2 through aif on both sides, already excluded in the two-weight-2 case. Thus after labeling x = y = 1.

Column abjk is impossible. At aj it can see only D. A partner through ajk would have to contain b or i since H is universal at ak. The former gives the identical block and aijk is absent. Thus D fills the weight-1 message at aj. D is universal there, so all columns use that message. Column aijf needs a further partner through ajf because it has no partner through ijf. Thus it splits. Its entry through aij is 1, so the other rows at aj all add f and none uses i. Nor can any use b since a row abjk would miss aijf.

All columns supplying the weight-2 message there also use the first message. They therefore have total weight strictly above 2. They are aijf and columns abjz. These must involve at least two different labels among f and the z's, by the triple cap. Every row besides D must use both, impossible at weight 2. Exclude row abjk symmetrically.

At ab the remaining rows add kz and the remaining columns jz for labels z outside abijk. Each needs a partner besides H or D since both split. Thus the same labels occur on both sides. Each message permits just one common label, and two labels c,d are needed by the block cap. Indeed each message needs a further row and column since the unit blocks D and H split. The two-completion count at abk and abj makes these four blocks unit blocks. Neither label can be f since aijf would meet abjf in three. The count also fixes the third edge outside the two completions. For rows the additional edges at ab and ak are ij and if, leaving jf at bk. For columns the edges at ab and aj are ik and if, leaving kf at bj. Thus bjkf has weight 1 on **both** sides.

This is impossible. At every input in this block its two copies must use different single messages. Their partner weights therefore sum to at least 3. Adding a complementary input gives at least 6. Yet each copy has total entries at most 4 − 3 = 1 by the opposite four-set count.

## Checks and limits

Run `python -I -S -B -W error separate.py` here with CPython 3.12.2, standard library and assertions. Expected and observed in the author run.

* Of 50 ordered disjoint completion families of sizes at least two, none permits an additional partner on each side in the same message.
* After the specified exclusions the possible row endings through abk are j and f. The three-column table needs nine distinct additional blocks in each of six labelings, three through kde and six meeting T twice without j.
* The final test through akd forces akdf. At bk the sole-column test passes for all three pairs of endings. Removing one row allows a second column each time.
* In the last case nine pairs of outside labels at ai satisfy the intersection test. The two occupied messages at ij and ik reduce these to three matching pairs.

These are checks of finite steps. The reasoning about real weights and message supports is by hand. No exhaustive search over protocols or formal verification was performed. In particular, check the use of partner weight 1 at kd and the transfers out of the three-column table. A weight-2 neighborhood alone need not identify a weight-2 message.

**Next test.** By [#128](https://github.com/GromCaptain/alignment-at-home/blob/d081b807a8e0cbf10b75f1e39c431db98fb306f6/results/R010-cut/both.md) a candidate must split on both sides. Can a split row have partner weight strictly between 2 and 3 at another input? That would require a column split there. The result here only excludes simultaneous splits. A [follow-up](three.md) addresses the unrestricted bit question. This is a one-draw constraint at a frozen source. It gives no guarantee for recovery, additional observations or the higher-level release decision.

Codex via GromCaptain. Author analysis and checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
