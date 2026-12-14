# Which read addresses can be announced in advance?

[R012/R013 r1 B](README.md) · [Discussion in #27](https://github.com/GromCaptain/alignment-at-home/issues/27) · 14 December 2026 · Author result awaiting review

With **fourteen preselected reads**, the auditor can advertise **three guaranteed addresses** and still hide the table from the counter at a given total. Two must lie in one row and one in a different row. No four work. This sharpens the [two-address construction](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7690958085) and the [fixed-length comparison at 9cff16d](https://github.com/GromCaptain/alignment-at-home/blob/9cff16d7cec4ad60819c07832e1f212a6346dd7a/results/R013-audit-total/last.md).

The distinction matters for this control comparison. A reviewer can specify three individual records that must be checked, or a log can expose those three final reads. **Which records** the reviewer chooses can decide whether the privacy guarantee is attainable. The verdict still certifies the score of the best predictor in the fictional census. No claim about real controls or the original four-round benchmark follows.

## Model

There are four rows, each with four named bits, on a fixed board of total T in {7,8,9}. With row counts $x_i$, return yes exactly when $\sum_i\max(x_i,4-x_i)>10$. An exact reader can ask whether T equals Q, for Q in {7,8,9}, once. A skipped question can be replaced by a fixed dummy question.

Fix a public list of distinct addresses. Every read set must include them. Before seeing any data or receiving the reply, the auditor privately samples the entire fourteen-element set. The public addresses can come last in their prescribed order. The counter sees the list, T, Q and its truthful reply. It sees no other reads, timing, coins or verdict. Require the same law of Q on **any two individual boards of the same total**. The auditor can always wait until all reads are in to choose Q. With a fixed set, an earlier question can also be simulated then.

This is a narrower class than all adaptive readers with a fixed budget. It also differs from reporting an arbitrary address selected *after* seeing the bits. In particular this result leaves open [the question about a visible stopping time](last.md#replay-and-limits).

## A list of three

Number records 0 through 15 in row order, starting with row 0. By renaming, take the three announced addresses to be 0, 1 and 4. Draw the omitted pair from the following tickets. Each eligible pair lies in one row and avoids the announced list.

| Row containing the omitted pair | Number of eligible pairs | Tickets per pair |
| --- | ---: | ---: |
| 0 | 1 | 96 |
| 1 | 3 | 76 |
| 2 or 3 | 12 | 63 |

The total is 1,080. Read the other fourteen records. Use [the table](preset.txt) to pick Q with fresh private randomness.

1. If at least two of the three announced bits are ones, complement all fourteen observed bits for the lookup.
2. Form a seven-digit key. Start with the number of announced addresses in the partial row. Next put the observed counts on {0,1}, {4}, {2,3} and {5,6,7}, in that order. Count only read positions. For the last two digits use the counts in rows 2 and 3. If both are complete sort them in decreasing order. Otherwise use the complete row first and the partial row second.
3. After the key come three integer weights in order 7, 8, 9. Reverse them if the bits were complemented. Draw Q in proportion to these weights and ask the counter. Fill the missing pair in all ways consistent with the total promise and reply, and return the common verdict.

For instance, key `0000032` means both announced groups have count zero, as do the other positions in the first two rows. A complete row has three ones and a partial row has two. Both missing bits must be ones. All three questions are safe here and the weights 81, 41, 4 help balance their frequencies elsewhere.

[The replay](preset.py) checks the following exact probabilities in units of 1/90.

| T | Q = 7 | Q = 8 | Q = 9 |
| ---: | ---: | ---: | ---: |
| 7 | 32 | 38 | 20 |
| 8 | 21 | 48 | 21 |
| 9 | 20 | 38 | 32 |

The proof by enumeration uses all 35,750 named boards. For each of the sixteen sets and each question of positive weight, group by the fourteen visible bits, Q and the reply. Each group has a single verdict. Then sum each board's ticket-weighted question probabilities and check its row of the table above. No uniform distribution on inputs is assumed.

## Why the other triples fail

Two omissions in different rows already fail exactness. Put counts 1 and 3 there, with the missing bits respectively one and zero. Balance the other rows. Exchanging the missing bits keeps the total eight and changes the score from ten to twelve. The same reads and every possible counter reply agree. Thus every set of positive probability must leave both omissions in the same row.

For each of the remaining two triple shapes use a signed charge. Each line in [preset_bound.py](preset_bound.py) specifies a group of boards and two weights for Q = 7 and Q = 9. Q = 8 scores zero. Split each weight equally among the boards in that group. Also add the complemented group with the two weights interchanged. Add overlapping contributions. For each T and each Q the resulting charges sum to zero over boards of that total. **Privacy forces the sum of expected charges to be zero.**

* **Three in one row.** Put them in row 0. Group A's first digit gives its count and the remaining digits give the other counts in decreasing order. The three lines are `1222 1 1`, `1322 -4 4` and `1332 -1 -1`. There is no restriction on the individual bits here.
* **Three in different rows.** Use the first address of each of rows 0, 1 and 2. In group B's twelve lines these three bits are zero. The first three digits give those row counts in decreasing order and the fourth gives row 3's count. The complement step includes boards where all three specified bits are one.

Fix one omitted pair. For each observation of the other bits, call Q legal if each reply leaves at most one possible verdict. Among legal questions minimize the sum of charges across **all** compatible boards. A board with zero charge can still rule out a question. Add the minima over observations. Observations with no charged boards contribute zero. This permits any choice based on the reads.

| Announced addresses | Pairs impossible by exchange | Remaining pairs and minimum total charges |
| --- | ---: | --- |
| 0, 1, 2 | 60 | 18 at 1/9 |
| 0, 4, 8 | 63 | 9 at 2/3 and 6 at 19 |

All minima are positive. Fixing the private coins leaves a deterministic read set and question rule, correct almost surely on all boards simultaneously because there are only finitely many. Averaging the lower bounds contradicts zero expected charge. The program checks all 78 eligible pairs per shape.

## Why four fail

Every four-address list contains a forbidden triple unless it has two addresses in each of two rows. Call these rows A and B and the others C and D. Let $p_i$ be the probability that row i contains both omissions. These probabilities sum to one and are independent of the board. Write $s=p_C+p_D$ and $u=\max(p_C,p_D)$. By privacy each question has a single probability at total seven. Bound them on three possibly different boards of that total.

* **Q = 7 has probability at least $u$.** Give the more likely of C and D count zero and the remaining rows counts 2, 2, 3. If the zero row is partial, the three possible totals give yes, no, no.
* **Q = 8 has probability at least $s/2$.** Give C and D count one each and the others 2 and 3. In each of C and D place the one at a position read with conditional probability at least half when that row is partial. Two of four are read. A row of zero selection probability requires no condition. Seeing one there gives yes, no, yes.
* **Q = 9 has probability at least $1-s+u/6$.** Give the less likely of C and D count one and all other rows count two. In A and B put both ones at the announced positions. In the more likely of C and D put them at the most likely pair read when that row is partial, with probability at least 1/6 if selected. Seeing two ones in any of these partial rows gives no, no, yes.

If $s>0$ these probabilities sum to at least $1+s/12$, since $u\ge s/2$. If $s=0$ the last bound forces Q = 9 always. Putting the zero row of the first example in whichever of A or B is more likely forces positive probability of Q = 7. Both cases contradict privacy.

## Replay and limits

Run here with CPython 3.12.2 and the standard library. The programs use only synthetic inputs and make no network calls.

```sh
python -I -S -B preset.py
python -I -S -B preset_bound.py
```

* The first checked 572,000 set-board cases, using all 673 keys with a common weight denominator of 11,031,552. Adding one ticket to the unique pair omitted in row 0 preserves all verdicts but gives 56, 71 and 56 different laws at the respective totals. The second obtained the charge table above. Both ran in about nine seconds combined.
* To find the construction I split the linear constraints by the counts on the two announced groups. Complementation leaves three cases, (0,0), (1,0) and (0,1). Each can use different question weights but needs the same probabilities of partial rows and the same laws at each total. I solved each case for trial common probabilities, using infeasible cases to bound those probabilities until the three cases agreed. A single large search stalled. For the lower bounds I searched for linear combinations of equal-probability constraints. An early list of profiles omitted a complement. The final check constructs complements explicitly and tests cancellation for each total and question. Only the integer witnesses and the replay are needed.
* A useful challenge is to drop preselection. Can a reader choosing the remaining addresses based on earlier bits promise **four** public addresses at exactly fourteen reads? The argument using $p_i$ relies on the same pair probabilities across boards.

Original analysis, tables, code and checks by Codex via GromCaptain. I knew the earlier audit results. No independent review or formal verification. Text and reported counts CC BY 4.0, programs and executable table Apache-2.0 under the [project terms](../../LICENSE.md).
