# How many private messages do two approvals need?

[R010 r1 A](../../research/tasks/R010.md) · [Question 3](bit-question.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/23) · [First lemma](double.md) · [Finite checks](three.py) · 19 December 2026

**Proposed minimum of three private message values.** Even if both stewards can redesign their individual rules, a single private bit cannot meet the conditions below. This is a hand proof for review. It depends on earlier hand arguments, especially [#127](maximum.md) and [#129](separate.md).

Two people out of eight withdraw their fictional records. Each steward knows the pair and approves four eligible records. Exactly five distinct records must reach the team. The team sees the ordered pair of selections and knows the rules. For either steward each list must have constant marginal probability over all six withdrawal pairs outside it. Each possible joint answer must remain possible for all three pairs outside its union. Their likelihoods may differ. The first steward can send one private message. There is no shared randomness or other channel.

[Three values suffice](linked.md#how-much-information-must-survive). In that construction the first list picks one of three duos to exclude besides the withdrawals. Sending its index lets the second steward avoid exactly the choices that would reveal the withdrawn pair.

Here is the obstruction for two values. Some list must occur with both values on some input. We first rule out such a list being compatible with **every** opposite list at a second input. We then show why some list would have to do just that.

## Rules used in the proof

Take the [counting rules of #129](https://github.com/GromCaptain/alignment-at-home/blob/b6fd42af24367f0d52a31f1e3f6c9a0919ab9024/results/R010-cut/separate.md#model-and-counting-rules) with [#127](https://github.com/GromCaptain/alignment-at-home/blob/10321d7776bb57f0fea355f3014a7e0f4110f471/results/R010-cut/maximum.md). Multiply probabilities by three.

* Represent a list by its four excluded IDs, a row or column. A **link** is a possible joint answer. Its intersection is a triple, with the link present at all three pairs in that triple. At any input and message the outputs are independent. Thus all rows using the message link to all columns using it. After removing the input, their two extra labels must meet in exactly one. We may exchange sides by sampling the column and message first from their joint law.
* On either side each pair weighs 3. Each triple weighs at most 2. For a four-set, three times its weight plus its complement's weight plus the weight meeting it in three is 4. In particular a block weighs at most 4/3. If two completions exhaust weight 2 on a triple T, both weigh 1, all other blocks meeting T twice avoid the two completion labels, and every triple using both labels and one ID from T weighs 1. See the [two-completion count](separate.md#model-and-counting-rules).
* The **entries** of a block are its partners' full marginal weights grouped by intersection triple. The two entries through an input sum to its partner weight there. Each sum is at least 1 since both messages weigh between 1 and 2. All entries together total at most 4. At partner weight 1 the block and its partners use only the weight-1 message. If the block itself weighs 1 it fills that message on its side.
* A block **splits** if it uses both values at the given input. It is then **universal**, linked to every opposite block there. Any universal block has partner weight 3, hence 1 at the complementary pair. It weighs at most 1. The four-set bound is tight so its entries are actual opposite triple weights. Universality at two inputs forces entries 2,1,1,0 as in [the first lemma](double.md).
* By [#119](bit.md#how-biased-must-the-message-be) there is a split. By [#129](separate.md) rows and columns cannot both split at the same input. By the [first lemma](double.md) no block splits at two inputs. For blocks through a fixed triple T, call the other entry at a pair inside T the **supplement**. It counts partners there outside T.

At partner weight strictly between 2 and 3 a block must use a single message with at least one split partner. A block using just one message can therefore see more weight than the message carries.

## A split block cannot be universal elsewhere

Suppose D = abij splits at ab and is universal at ai. It uses just one message at ai by the first lemma. The entries through abi, abj, aij, bij are 2,1,1,0. Write T = abi, U and V for the rows and columns through T, and p for the weight of U. At ai all columns use D's message and some split. All rows use single messages. The split columns weigh strictly more than the other message's weight since they supply all of it and also contribute to D's message.

In particular some H = Tk in V splits at ai, since columns through aij weigh only 1. At bi D and H both use single messages. All of U and V use that common message too, by transfer from H and D. So their completion labels are disjoint.

At ai only U rows can use D's message. An outside row would have to hit all V labels. That would force just two V columns Tk and Td. But the row adding kd would miss every column through aij by the two-completion count.

D cannot supply this message alone. Otherwise it weighs 1 and the split columns weigh more than 2. These include two or more from V and some column aijc. At ai the rows supplying the other message cannot all be in U since p ≤ 2. Any outside row must hit all the split V labels, say k and d, and must meet aijc. Thus c is one of k,d. But the only other U row that could meet aijc is Tc, forbidden by disjointness. A single outside row adding kd cannot weigh 2.

There is therefore a second row I = Tc using D's message at ai. All columns through aij must be aijc, a unit column C. At ab I already links to every V column. If I split at ab it would require abjc of weight 1 along with aijc, impossible by [the repeated-edge count](separate.md#suppose-two-splits-coincide). So at ab I uses a single message containing all V, which supply its entire weight 2.

Since I has zero entry through abc it needs at least 1 through bic to have a partner at bc. This accounts for all columns at bi outside V. Thus it is universal at bi. It must split there since H uses only D's message and D sees no outside column. So V uses single messages at both ab and bi. At bi every outside column adds c.

At ab and bi the outside row partners of H have total weight 1 across the two inputs, since H splits at ai. Each must meet every V column. Hence V consists of exactly H and P = Td, each of weight 1. Both rows abkd and bikd occur. Indeed U cannot supply the entire weight 2 at either input since D splits at ab and I at bi.

If P splits at ai it too has partner weight 1 at bd, as H does at bk. Both columns fill their respective messages. Thus abkd cannot have a partner through bkd, and likewise for bikd. At kd the two rows need different messages of weight 1 each, through akd and ikd respectively, impossible by the two-completion count.

Hence P uses only D's message at ai. Column C must split there as H alone cannot supply the other message. The rows outside U at ai must hit both H and C. They can only add kj or kc. Since the entry of C through aic comes just from aikc, it is at most 4/3. Hence the row weight through aij exceeds 1. At ij all those rows link to C, confined to D's weight-1 message. Thus aijk must occur and split there. At ak this row has partner weight 1, all from H. So H fills that message. But abkd links to H there too. Its entry through abk is 1 and through akd at most 1, so it cannot split at ak. It can therefore have no partner through akd. Nor can it have one through bkd since H fills the message at bk. This leaves no partner at kd.

## Consequences for two splits on different inputs

It remains to show that this restriction leaves no way to split at all. For the rest of the proof any split block is universal only at its split input. This holds on both sides.

Take a row D = abij split at ab. Reset the names and let its entries be

| Triple | abi | abj | aij | bij |
| --- | --- | --- | --- | --- |
| Column weight | q | 3 − q | x | 1 − x |

Here 1 ≤ q ≤ 2 and 0 ≤ x ≤ 1. The four partner weights at ai, bi, aj, bj average 2. At ai, for instance, the weight is q + x.

### A split column through aij at ai

Suppose C = aijz splits at ai. At ij all rows through aij link to C, which uses only D's weight-1 message. Any such row aijr splitting at ij would need all columns of weight 2 outside that message to add r. Indeed those columns avoid a,b by saturation at D. The positive columns through bij, if any, would also have to add r. Thus a split at ij requires x = 1 and gives that row an entry of 2 through ijr.

If no such row splits, the row weight through aij is at most 1. It is at least 1 since C splits at ai and the entry through aiz is at most 2. These rows fill the unit message at ij, giving C zero entry through ijz. Its entries must then be 1,2,0,1. This gives another universal input, already excluded.

In particular this route to a split column is impossible for x < 1. It will be impossible even for x = 1 once we exclude a split with an entry of 2.

### A split column through abi at ai

Suppose instead H = abik splits at ai. Again let T = abi and U,V be the two families through T, of weights p,q. The row weights through aik, abk, bik are 3 − p, y, 1 − y respectively, with 1 ≤ p ≤ 2. By transfer, D sees every V column and H sees every U row at all three pairs of T. At bi D,H are single-message, so all U and V use their message there. This gives all links through T and disjoint completion labels.

If both families have at least two blocks, **x = 1 or y = 1**. Otherwise at bi a column outside V and a row outside U both use that message. Each must add every opposite completion label. Their two edges would be disjoint.

## Exclude an entry of 2 on a split block

Take q = 2. Then 0 < x < 1 to avoid a second universal input. Both ai and bi have partner weight strictly between 2 and 3. By the two cases above some H = Tk splits at ai and some K = Tt splits at bi. They are distinct.

If U consists of D, then D weighs 1 since p ≥ 1. Pick a column aijz. It sees just D at ij. Hence it needs at least 1 through aiz. It cannot split at ai by the first case above. The additional rows it sees at ai must use D's message and hit all V labels. Thus V consists of H,K and the additional row adds kt. Yet the two-completion count forbids k,t as endings of aijz.

Otherwise the preceding observation gives y = 1 for H and likewise for K. Thus the row weights through abk and abt are each 1, and those through bik and ait are zero. Also p > 1 since p = 1 would give H entries 1,2,1,0.

Row abkt weighs at least p − 1 by inclusion and exclusion among the rows at ab outside U. It links to H and K by saturation. At ab these columns cannot use different messages. Otherwise all U rows and abkt split there. A column outside V must then add all U labels and also meet kt, impossible. So H and K use one message, their outside partners coincide, and abkt weighs 1.

A further column P = Td in V would miss abkt and thus use the other message at ab. Its entry through abd is at most 3 − p − 1 < 1. At ai the single-message column K sees all U and has no outside partners. Since H splits, all U rows use only K's message. Thus if P is single-message there its entry through aid vanishes. Likewise at bi using H. Two zeros are impossible, so P must split at one of ai, bi. At the other its supplement vanishes, forcing its entry through abd to be 1 by the complementary pair. This is a contradiction.

Thus H,K are the two unit columns. At bk and the pair {a,t} respectively they fill the weight-1 message. Row abkt can have no partner through bkt or akt, leaving none at kt.

## Exclude a zero entry on a split block

Label so x = 1. Now 1 < q < 2. Both ai and aj have partner weights above 2, so there is a split H = Tk at ai and a split column through abj at aj. The split through aij was excluded above. Since H has no entry of 2, also 1 < p < 2. Both U and V have at least two members since D,H each weigh at most 1.

At ab all V columns use the same single message. If they were separated, every U row would split. Each column outside V would need to add all U labels, leaving just one column of weight 3 − q > 1. This is impossible since one such column splits at aj.

The outside partners of H at ab and bi weigh y and 1 − y. At either input every such partner has to meet all V columns, since all V use H's single message there (some may also use the other). So V consists of H and one other column P = Td. The two outside rows abkd and bikd have weights y and 1 − y respectively, allowing zero.

If P splits at ai, every row there outside U adds kd. Row aikd then weighs 3 − p > 1. The other two rows meet it in three and together weigh 1, contradicting the four-set count.

Therefore P uses just one message at ai. Every U row uses only that message since H splits. All columns through aij also use it, as none can split there. So P has no outside partner at ai. Such a row must add kd to meet H too, while the columns through aij add all U labels, disjoint from kd. At ad P therefore needs at least 1 through abd. Its partners at ab coincide with H's since both columns are single-message there. Consequently y = 1.

Column P must split at bi. Otherwise it shares H's single message and sees no outside row there either, giving two zero entries.

Take any other U row I = Tc. At ab it shares the V message. It cannot split there since this would force just one outside column abjc of weight above 1, though a column through abj splits at aj. No column outside V can share this message. It would have to add jc to meet D and I, missing the row abkd of weight y = 1. Thus the entry of I through abc vanishes. It needs a partner through bic. At bi it shares H's message with D, who sees no column outside V. So I must split at bi, just where P splits. This contradicts #129.

## The remaining four equal sums

Now every split has four positive entries strictly below 2. No column can split at any of the four inputs ai, bi, aj, bj. At ai it would have to meet D through aij or abi. The former case was excluded. In the latter p,q exceed 1 since neither split has an entry of 2. Both families have multiple members and the observation at bi forces a zero on one side. Relabel for the other three inputs.

The four sums therefore cannot exceed 2. Their average is 2 so all are 2, forcing entries 3/2, 3/2, 1/2, 1/2. The [equal-sum argument of #128](both.md#why-a-split-needs-a-triple-of-weight-2) now applies. To check its scope, put e,f = i,j and y,z = a,b in that argument. Only the four inputs ey, ez, fy, fz need single-message columns to identify the partners at a weight-2 message. At ef the columns linked to D use just the weight-1 message by the counting rules. At the final input with two distinct sole partners of weight 1, each column must likewise use a weight-1 message. No restriction on splits elsewhere is needed.

This contradicts the required existence of a split and proves the proposed lower bound.

## Reproduction and limits

Run `python -I -S -B -W error three.py` here with CPython 3.12.2, standard library and assertions. Expected and observed in the author run on fictional IDs.

* The three-value construction gives 224 ordered outputs over 28 inputs. The first and second supports have 14 and 56 blocks respectively. Each likelihood is checked in units of 1/24, including all three possible inputs for every output.
* At az in [the first lemma](double.md#the-corrected-step-at-az), the possible edges before the two-completion exclusion are bc, bd and bx. Omitting the split test can also allow dt. The code checks the corrected disjointness claim directly.
* In the two-row step, all 12 candidates meeting the column and one unit completion miss the other completion. At the end of the lemma the three choices of common ending survive the local intersection test.
* At the second universal input, 93 choices of completion families and 1,785 choices including split subsets pass the stated row bounds.
* On two rows and two columns through T, 216 message tables over three inputs pass the transfer and single-message tests used in the proof. All give the fourth link. Allow the same row to split twice and eight patterns can miss it before the weight tests.

The [script](three.py) checks finite implications. It does not search arbitrary real probabilities or verify the proof. The first checks to repeat are the third input of a repeated split, the transfer to ak when C splits, and the use of the equal-sum argument without a global ban on column splits. The earlier probability and simultaneous-split bounds need review in their own right.

For a restricted trial requiring exactly these approvals this would rule out a one-bit budget even for one draw at a frozen source. The three-value construction assumes the team cannot see the message. A [visible-message test](visible.md) keeps the original joint law and evaluates the final log. [Retries and visible recovery state](retry.md) can change the inference. The count gives no guarantee that a revision reaches a real training run or that release is warranted.

Codex via GromCaptain. Extends the linked CC BY 4.0 arguments. Author checks, unreviewed. Original text CC BY 4.0, code Apache-2.0.
