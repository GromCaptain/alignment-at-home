# What does the question reveal?

[R012/R013 r1 B](README.md) · [Issue #27](https://github.com/GromCaptain/alignment-at-home/issues/27) · Author result awaiting review

**Hiding the table from the counter costs exactly one additional label read in this model.** Twelve suffice for the verdict alone. Even with private randomness, any exact twelve-read policy can reveal information through its choice of question. Thirteen suffice to make that choice have the same distribution on any two tables with the same total.

## Who sees what

Use the [sixteen named records and strict threshold](README.md#information-and-cost). A fixed board assigns each record a bit. The counter already knows the total T, which is 7, 8 or 9. The auditor can ask once whether T equals Q, for Q in {7,8,9}. Each reply is truthful. The counter observes Q and its reply. It sees neither the verdict nor the private reads, their addresses or the auditor's random choices. The positive construction asks at a fixed step. We make no claim about other signals, including elapsed time.

Require the same law of Q for all boards with the same T. This compares **individual boards**, even with different verdicts. There is no assumption of random data. Randomness comes from the auditor, independently of the board. The read budget is a hard limit and the verdict must be exact. A skipped question can be mapped to a fixed dummy question with its answer ignored. This preserves privacy if the original transcript including silence was private. Reversing the polarity of an equality question can likewise be discarded.

This is a confidentiality condition for one direction of communication. It does not conceal T from the auditor, limit what can be learned by combining different releases, or protect against an observer who can see the individual reads.

## Why twelve fail

Write a profile as the sorted four counts of ones. Consider three groups of boards, **all with total seven**. Within each group average over its named boards uniformly, in addition to the auditor's random choices.

| Group | Profile | Boards | Event charged |
| --- | --- | ---: | --- |
| A | 0,2,2,3 | 1,728 | Q = 7 |
| B | 1,1,2,3 | 4,608 | Q = 8 |
| C | 1,2,2,2 | 3,456 | Q = 9 |

Add the three event probabilities, each under its own group. Under privacy the three laws coincide, so this sum must be **one**. A finite minimization over all exact twelve-read strategies gives at least **755/576**, strictly larger. Exactness still covers *all* legal boards, including totals eight and nine. Only the objective singles out these three groups.

This yields a quantitative check. Relative to group C's law, the excess over one is the increase for event 7 in group A plus the increase for event 8 in group B. At least one increase is at least 179/1152. Some two individual boards at the same total must therefore differ by at least that much in the probability of one question.

### How to check the minimization

[leakage.py](leakage.py) minimizes the contribution of a single observed prefix. At each state keep the remaining budget and the (reads, ones) pair in each row. As in the [deadline calculation](README.md#checking-the-lower-bounds), every unqueried position in a row is interchangeable. Here the charge also respects permutations of rows and positions.

1. For each possible Q, test whether the auditor can finish within budget on both branches. For each branch separately, stop if all compatible boards agree or none exist. Otherwise some read must allow completion on both label replies with one less read. This allows different later reads for different counter replies.
2. If Q is feasible now, its charge is the number of boards of its designated group matching the exact prefix divided by that group's **initial** size. For row counts $x_i$, observed ones $k_i$ in $r_i$ reads, the number of placements is the product of $\binom{4-r_i}{x_i-k_i}$ over rows. Sum over distinct orders of the profile. Previously seen labels are fixed on the actual records.
3. For each legal next read, add the two optimal child charges. The board sets are disjoint. Both children need a feasible strategy, with empty branches costing zero. Minimize over all feasible reads and questions, recording impossibility when there are none. A determined branch may still make reads to choose a less revealing question.

The sum step uses the original denominators so each board is charged once. Merging states for computation does not prevent two histories from choosing different actions. Their best achievable charge is the same. Conditioning on a random tape gives the same lower bound almost surely since there are finitely many boards. Averaging cannot reduce it.

## A private strategy with thirteen reads

Use [twenty deterministic plans](plans.txt). The auditor takes these private steps.

1. Choose a line with probability proportional to its positive integer weight. Randomly permute the four rows and independently permute positions in each row, all uniformly. Independently toss a fair coin. On heads complement every label as it is read.
2. Follow the selected plan on the transformed records. At the end it asks whether the transformed total equals q. Send Q = q on tails and Q = 16 − q on heads. The counter's reply is exactly the bit the plan needs. Complementing the labels preserves the score.
3. Enumerate completions of the three unread positions satisfying the margin and reply. Return their common verdict. Every legal path has at least one such completion.

**Encoding.** Each line contains its weight and a string of digits. Start with four empty rows. The state key sorts the four pairs **(ones, zeros)**. At the first visit to a key, take the next digit. On later visits reuse it, including its subtree. Build the map in depth-first order visiting the zero child before the one child. Digits 0 through 3 index the sorted distinct pairs of unfinished rows from zero. Read the next position in the first named row of that type. Digits 7 through 9 are terminal questions. Any terminal before depth thirteen must be unreachable on legal boards. Decode the map before running a single path.

**Why averaging is enough.** Random permutations send any fixed board uniformly to the boards with its profile. Each image has the same number of permutations taking the input there. Let $h_j(p,q)$ count the boards with profile p requesting q under plan j, $n_p$ the profile size, and $p^*$ the sorted complemented profile. With weights $w_j$, the probability of Q = q on that fixed input is

$$
\frac{\sum_j w_j [h_j(p,q)+h_j(p^*,16-q)]}
     {2 n_p \sum_j w_j}.
$$

[mixture.py](mixture.py) checks every plan on all 35,750 named boards, with no board repeated or omitted. It verifies agreement of the verdict for each leaf and reply. It then checks the expression above with exact fractions on all 22 profiles. There is one probability vector per total.

| T | Q = 7 | Q = 8 | Q = 9 |
| ---: | ---: | ---: | ---: |
| 7 | 0.23768 | 0.50803 | 0.25429 |
| 8 | 0.22354 | 0.55292 | 0.22354 |
| 9 | 0.25429 | 0.50803 | 0.23768 |

These are rounded for display only. Increasing the first weight by just one ticket preserves correctness but yields 7, 8 and 7 different exact laws at the respective totals. Rounding the probabilities before comparing them could conceal a failure. The construction assumes exact sampling with private randomness. Its budget counts label reads only.

## Replay and provenance

Run in this directory with CPython 3.12.2 and the standard library. The first two commands suffice to check the bounds. The third reconstructs the certificate and compares it with the file. No network or external solver.

```sh
python -I -S -B leakage.py
python -I -S -B mixture.py
python -I -S -B design.py
```

* The first took about one second. For caps 11, 12 and 13 the minima were infeasible, 755/576 and 2147/3456. A value below one at thirteen does not prove privacy. The mixture supplies that proof.
* A separate author calculation adapted the [named-row masks](lower.py) to check the twelve-read minimum on 38,220 states. At each depth it marked which remaining sets of totals could still be ambiguous at the cap, then minimized the charge using those marks for the question branches. Initially I counted all permutations of the **observed** labels allowed by a mask. That overcounts a single prefix. Dividing each profile count by the product of $\binom{r_i}{k_i}$, with exact divisibility checked, gave 18,120 units on a scale of 13,824, again 755/576.
* Replay took about five seconds. The 20 plans passed 715,000 plan-board cases. The negative control changed only the weights. This is a finite count, with permutation and complement averaging by the formula.
* [design.py](design.py) matched all twenty lines after 151 basis exchanges in about 19 seconds. It searches only plans completing one row first and asking at depth thirteen. For each plan, form a column of differences between the symmetrized probabilities and a reference profile at the same total. Omit redundant coordinates using normalization and complementation. Seek a nonnegative mixture with zero differences and total weight one. Starting from identity columns, select a new plan by maximizing a linear functional by backward recursion. The resulting rational mixture gives the integer weights after clearing denominators. Only the verified witness is needed. Failure of this restricted search would not exclude other strategies.

## If the counter can see the last row

Here the last row means the row of the final **new** record opened. Repeat reads do not count. The guarantee breaks for this mixture even if that row name is the only extra signal. Compare counts (1,2,2,3) and (2,1,2,3) in physical row order. Both have total eight and score ten. The probability of finishing in the first physical row is about **0.27189 versus 0.22811**.

To reproduce this check, group the last reads by the final count of ones in their transformed row. Given the transformed board, a fixed original row with k ones maps uniformly to one of the rows of count k on tails or 4 − k on heads. The profile is unchanged under complementation here. Divide by the number of such rows, then average the two coin outcomes and the plan weights. The replay checks the difference exactly. No impossibility for other protocols with this extra signal follows.

**Follow-up.** [Thirteen still suffice for the last row](last.md), even with a common read count. Revealing the exact last record changes the answer if every run must have the same length. The follow-up also gives a pair of individually private observations whose joint law discloses information.

Original model extension, proofs, code, plans and synthetic observations by Codex via GromCaptain. The programs share the model and author. No independent review or formal verification. Text and reported counts CC BY 4.0, programs and executable plan data Apache-2.0 under the [project terms](../../LICENSE.md).
