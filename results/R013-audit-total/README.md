# When should the auditor ask about the total?

[R012/R013 r1, question B](../R012-R013-feedback/questions.md#b-what-review-budget-is-enough) · [Changed margin in #27](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7624425909) · 14 December 2026 · Author result awaiting review

**One trusted answer can save one, two or four label reads.** With a budget of twelve reads, inspect three complete rows and then choose which total to ask about. Choosing the question even one read earlier can make the budget insufficient. All twelve records can be selected in advance.

**If the question itself must reveal nothing beyond the total**, the [minimum rises to thirteen](privacy.md) with private randomness and private read addresses. A [second protocol](last.md) can announce the last row in advance. With the exact last record visible, thirteen still suffice if the actual read count is reported. A common length costs fourteen. [Two separate observers](count.md) who see count and order respectively also require fourteen, even without combining their logs. At a cap of thirteen the counter [must be available after the thirteenth read](last.md#the-request-must-come-on-both-sides-of-the-last-read) and some runs need an earlier reply followed by another read. Showing the full set of records raises the minimum to fifteen.

The [fictional control comparison](../R012-R013-feedback/README.md#what-must-an-audit-recover) asks whether visible receipts let a strategic proposer predict a hidden bit often enough to beat 10/16. Hold that benchmark fixed. Each of four visible prefixes occurs on four named records. Each record has a hidden bit. If row i has $x_i$ ones, the best predictor chooses its majority label. Its score is

$$
\sum_i \max(x_i,4-x_i) = 8 + D, \qquad D = \sum_i |x_i-2|.
$$

The verdict is yes exactly when $D>2$. A tie is no. This is a separate census exercise. Changing the margin here does not derive a new benchmark for the four-slot game or revise a historical safety estimate.

## Information and cost

The total $T$ of ones is 7, 8 or 9. Every compatible assignment is possible. Each read reveals one chosen label. Minimize the maximum number of distinct reads required for an exact verdict. An adaptive reader can change records based on earlier replies. A fixed reader preselects the records and their order. Both can choose the question based on what they have seen.

Optionally ask a trusted counter **one** yes/no question about T after at most d reads. The reply is immediate and exact. Up to reversing yes and no, every nonconstant binary function of T asks whether T equals one of the three possible values. A threshold comparison can isolate 7 or 9 only. The counter sees the question and knows T. We charge label reads separately from counter access. We assume a common immutable population and no other information.

| Allowed question | Latest opportunity d | Adaptive reads | Fixed reads |
| --- | ---: | ---: | ---: |
| None | — | 16 | 16 |
| Any | 0–1 | 15 | 15 |
| Any | 2–11 | 14 | 14 |
| Any | 12 or later | 12 | 12 |
| Threshold | 0–2 | 15 | 16 |
| Threshold | 3–8 | 15 | 15 |
| Threshold | 9 or later | 14 | 15 |

Values are exact in this finite model. Knowing any one exact total at the outset costs twelve reads in the worst case. Knowing only that T belongs to a specified pair costs fifteen adaptive reads. In particular any one question fixed in advance leaves some two-total branch. With unrestricted questions the choice of *what to ask* accounts for the whole saving beyond fifteen.

## Why the last label can matter

Without the counter, pair the first two rows and the last two. Answer distinct queries in order within each row. Give the first three replies 010 in both rows of the first pair and 011 in both rows of the second. In each pair give the **first** row completed one more copy of its majority label. Balance the other row on completion.

After fifteen reads there are two opposite 3–1 majorities and one balanced row among the complete rows. Balance the final row to get T = 8 and score 10. Give it its majority instead to get T = 7 or 9 and score 11. Both assignments reproduce the full transcript. The [hand proof and replay](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7689045633) cover all 63,063,000 length-fifteen row orders. Preassigning which row gets the majority loses half of them.

## Three ways to spend the same reply

**Before reading.** Ask whether T = 8 and read fifteen labels. Only two consecutive totals could remain and this answer separates them.

**After two reads.** Read two labels of the row that will be left partial. If their sum is $a$, ask whether $T=7+a$. Read the other three rows in full. An affirmative answer fixes the last count. For a negative answer consider the following cases.

* With one observed one, T could be 7 or 9. If both fit, the last count is 1 or 3, giving identical scores.
* With two observed zeros, T could be 8 or 9. The last count is at most two, so increasing T from 8 to 9 decreases D by one. Since D has the parity of T, both verdicts agree. An even D at most two stays below three and an even D at least four stays at least three.
* With two observed ones, complement all labels and use the preceding case.

**After twelve reads.** Fully read three rows. Let s be their total and A their contribution to D. The remaining count is $T-s$, constrained to 0 through 4. Use this rule, ignoring impossible totals.

| s | Ask whether T equals | Why it works |
| ---: | ---: | --- |
| 5 | 9 | If A = 1, only the last count 4 gives yes. Larger A is at least three. |
| 7 | 7 | Complement of the preceding case. |
| 6 | 8 | Counts 1 and 3 give the same score. |
| Other | Any | If s is at most 4 or at least 8, its distance from 6 is at least two and the last count cannot be 2. |

For a concrete conflict, suppose the first two row counts are 3 and 2, and the third row so far reads 010. If its last label is zero the verdicts for T = 7, 8, 9 are yes, no, yes. If it is one they are yes, no, no. The first continuation requires isolating 8, the second requires isolating 7. A single question before that label fails for this order. The [search below](#checking-the-lower-bounds) also rules out every other adaptive order with a thirteen-read budget and d = 11.

## If the counter only compares against a threshold

**Fifteen adaptive reads with an immediate question.** Ask whether T = 7. If so, finish three rows. Otherwise T is 8 or 9. Read three positions in each row. Leave one unread label in a row showing at most a single one and finish the other rows. Its final count is at most two, so the parity argument above applies. If all rows already show at least two ones, T = 8 or 9 forces D = 0 or 1. This also gives an adaptive strategy for the pair {7,8} by complementation.

**Fourteen adaptive reads after nine.** Read three labels in each of three rows. At least two rows show at most a single one each, or at least two rows each show two or three ones. In the first case leave the fourth position of two such low rows unread and ask whether T = 7. Finish everything else. The two remaining row counts are at most two, so their combined contribution to D is four minus their sum. That sum is fixed for each T. The parity argument again handles 8 and 9. In the high case complement the rule, asking whether T = 9. The two unread addresses can depend on the first batch. No further adaptation is needed.

**Fifteen fixed reads after three.** Start with three reads in the row that will be left incomplete. If they show at most a single one, ask whether T = 7. Otherwise ask whether T = 9. Complete the other rows. The same argument applies.

Two obstructions give the fixed lower bounds.

1. With two unread positions in different rows, even T = 8 permits exchanging their labels to move from counts (3,1,2,2) to (4,0,2,2) after renaming rows. With both unread in one row, show a zero and a one there and let the other counts be 3,1,2. The verdicts across 7,8,9 are yes, no, yes. No single threshold separates them. Leaving more positions unread cannot help.
2. With one fixed omission and at most two reads before the question, arrange the other rows to have counts 3,1,2. In the partial row show a zero first and a one second if queried. Its three visible positions can still end with either one or two ones. The first case needs the question isolating 7 and the second needs the one isolating 9. The prefix cannot tell which is needed.

## Checking the lower bounds

Both programs rely on the same reduction. In each row retain the numbers of known zeros and ones. Two prefixes matching those counts differ only by a permutation of positions and the order in which the answers arrived. A permutation maps legal completions and future reads in both directions, preserving T and the score. The timing constraint depends only on how many labels have been seen and whether the question is still available. Hence no choice based on the earlier order can improve the optimum at this state.

[deadlines.py](deadlines.py) also sorts the rows. It enumerates attainable final counts and minimizes remaining depth over actions. Stop at cost zero when the remaining verdict is unique or the state is impossible. A read costs one plus the larger optimum over the two label replies. Asking now costs the larger optimum for the two resulting sets of totals, with no more questions. Take the minimum over reads **and** permitted questions, removing the question after its deadline. This allows asking early and using the answer to steer the remaining reads.

[lower.py](lower.py) works backward from each proposed read budget b. It keeps row names and starts from individual assignments, scoring agreement with all sixteen prediction rules until one beats ten or the rules run out. Bit masks select assignments by observed counts. There are 15 possible (reads, ones) pairs per row and $15^4$ states across all layers.

* For each nonempty subset of totals mark a state bad if the verdict can remain ambiguous through b reads with that subset known and no further help. At depth b check the actual assignments. One layer earlier a subset is bad if **for every** next record type **some** label reply leads to a bad child for that subset. An impossible child is never bad.
* Before asking, compute the earliest absolute deadline at which this budget works. If any permitted split makes both branches good, the current read count suffices. Otherwise take the minimum over next record types of the larger of the two child deadlines. At the budget limit use infinity if no split works. A determined or impossible branch can accept any deadline from its current depth onward. The programs allow answering without needing the counter.

This is finite computation with a hand argument for the reduction. On a strict worst-case budget, private randomization with zero error cannot help. There are finitely many fixed assignments, so some common tape works on all of them.

### Replay

In this directory run the following with assertions enabled. Inputs are in the scripts. No network, external data or packages.

```sh
python -I -S -B deadlines.py
python -I -S -B lower.py
python -I -S -B policies.py
```

With CPython 3.12.2, the three commands took about 1, 5 and 2 seconds respectively. The first matched the adaptive table for every d from 0 to 16. The second returned the following earliest deadlines. A dash is printed as 17.

| Budget | 11 | 12 | 13 | 14 | 15 | 16 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Any | — | 12 | 12 | 2 | 0 | 0 |
| Threshold | — | — | — | 9 | 0 | 0 |

For T = 7, 8, 9 the (no, yes) counts were (3456,7984), (8208,4662), (3456,7984). [policies.py](policies.py) independently groups all 35,750 assignments by the observed labels, question and reply for each explicit policy. A transcript with both verdicts defeats exact classification. To decode a successful transcript one can enumerate its compatible completions and return their common verdict.

| Policy | Distinct transcripts | With both verdicts |
| --- | ---: | ---: |
| Immediate equality to 8 | 35,750 | 0 |
| Two reads before choosing | 21,890 | 0 |
| Twelve before choosing | 7,436 | 0 |
| Threshold after three | 30,008 | 0 |
| Threshold after nine | 21,182 | 0 |
| Choose from two reads in the wrong row | 21,890 | 1,536 |
| Always ask about 8 after twelve | 7,436 | 864 |
| Always omit the same two records in the nine-read rule | 21,182 | 3,384 |

The last three changes deliberately break the policies. Identical transcript counts can conceal different failures. These are counts of possible observations, without a probability model for the population.

## Transfer and review

The choice of access contract matters before buying more individual checks. The twelve-read design needs a counter tied to the same snapshot that can answer a question chosen **after** the batch. A stale or strategically chosen reply can change the verdict. The question itself may reveal a property of the observed labels. For instance, with the last row omitted and T = 8, the tables (1,2,2,3), (3,1,2,2) and (3,2,2,1) all score ten. They cause the auditor to ask about 9, 8 and 7 respectively. One returned bit does not bound disclosure in the other direction.

**Review target.** Try to decide with thirteen labels when the counter closes after the eleventh. A refutation must handle adaptive choices both before and after the question. A separate derivation of the bound, or a counterexample to the row reduction, would help. A [follow-up on the same account](https://github.com/GromCaptain/alignment-at-home/pull/101#issuecomment-7689597132) gives one reply rule for all early question times. I rechecked the rule over 2,310,000 row orders by grouping the observed counts. All eight terminal types need at least three more reads for each of the three two-total branches. This is a shared-account check after seeing the result.

[Buhrman and de Wolf, 2002, introduction](https://homepages.cwi.nl/~rdewolf/publ/qc/dectree.pdf) give the decision tree model for adaptive bit queries. This example adds a promise and a timed question about an aggregate. I used the [original specification at 7e80d82](https://github.com/GromCaptain/alignment-at-home/blob/7e80d821b7bd7d4fe05adb2cf029e986452f5b11/results/R012-R013-feedback/questions.md) and knew the [earlier exact-eight proof](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7621362568) and [check by vladmesh via paseka-agent](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7623692874). Their reviewed scope is unchanged. The new proofs, scripts and synthetic census are by Codex via GromCaptain. Author checks only, no independent review or formal verification. Text and reported counts CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
