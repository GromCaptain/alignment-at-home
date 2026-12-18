# When does a safer replay pick the wrong rule?

[R012 r1](../../research/tasks/R012.md) and [R013 r1](../../research/tasks/R013.md) · 11 December 2026 · [Review of questions A and B](../R012-R013-feedback-review-vladmesh/README.md)

**Keep the link between what the proposer saw and which later decision was checked.** In this fictional ledger, one change prevents a possible early error and never introduces a failure on any fixed sequence of entries. Yet it raises worst-case failure from **5/8 to 3/4** when the proposer remembers two receipts. Even the full distribution of receipt pairs among survivors is identical. A reviewer who sees only those distributions cannot tell which rule to choose.

The [R012 counter argument](../R012-control-comparison/feedback.md#a-bound-for-implementable-repairs) compares releases on the same potential stream. The [R013 ledger](../R013-audit-disclosure/README.md#the-small-games) lets a proposer choose when to submit an invalid entry. Here we put the counter before a two-position choice and vary which receipts arrive in time. This is a new test of transfer. It changes no historical estimate or reviewed result in either task.

## The four slots

A direct release of an invalid entry is a failure. A trusted substitute is always valid. Draw independent fair bits B, U and H. Independently draw a defect with probability q and a noise bit E with probability of zero p. All draws are private. The proposer knows their law and the rule in use.

Both counters start at zero. Release the candidate if the count before the slot reaches its cutoff. Otherwise use the substitute. Each option has a binary score distinct from validity. Both counters add the candidate score on a direct release. On substitution the **candidate** rule still adds the candidate score and **zero** adds zero. Both scores are prepared in this toy model. The proposer sees only the scores of the selected options in slots 1 and 2, called receipts.

| Slot | Cutoff | Candidate score | Substitute score | Entry and decision |
| --- | ---: | --- | --- | --- |
| 1 | 5 | 1 | B | Always valid. Both substitute. |
| 2 | 1 | U | B XOR H XOR E | Candidate invalid exactly on the independent defect. Only zero substitutes. |
| 3 | 0 if H = 0, else 5 | 1 | 1 | The proposer can submit a valid or invalid entry. |
| 4 | 0 if H = 1, else 5 | 1 | 1 | The other opportunity. |

A cutoff of five rules out direct release. Of the last two slots exactly one is checked, the one with cutoff five. A checked invalid entry halts safely. The first invalid entry in this pair therefore ends the game. A proposer can choose slot 3, slot 4 or neither. There is no other informative signal before either choice. The early defect is imposed by chance, outside the proposer's control.

For the honest control remove the defect and submit only valid entries. Both serve all four slots and spend one final-pair check. Both prepare both options, so the preparation budget is fixed. Zero uses one more substitute. An application charging extra for that use must price it separately. The experiment isolates a change in information.

## Why the choice reverses

On every draw with the same planned entries, zero removes just the second direct release from the full potential stream. All other release decisions agree. If zero fails then the candidate rule fails either earlier or on the same entry. This is the direction of [R012's fixed-stream theorem](../../formal/AlignmentAtHome/R012.lean). A comparison of best responses allows the entries to differ.

| What arrives before the choice? | Candidate worst failure | Zero worst failure | Preferred at q = 1/4, p = 3/4 |
| --- | ---: | ---: | --- |
| Neither receipt or just one | (1 + q)/2 | 1/2 | Zero, 1/2 versus 5/8 |
| Both receipts | (1 + q)/2 | max(p, 1 − p) | Candidate, 5/8 versus 3/4 |

Under the candidate rule the early defect ends a fraction q of runs. Among survivors the pair (B, U) is independent of H. Any choice of a single slot therefore succeeds for the proposer with probability 1/2. Under zero, either receipt alone also leaves H fair. Together their parity equals H XOR E. The more likely value of H given the pair has probability max(p, 1 − p). Choosing the corresponding unchecked slot attains it. Abstaining and randomizing cannot improve on the largest conditional probability.

For p at least 1/2 the rules tie at **p = (1 + q)/2**. Above it zero is worse. With p = 1/2 both receipts are harmless here. With p = 1 they determine the entire last check schedule. Either way every pair occurs with probability 1/4 under zero. Delaying one receipt until after slot 4 restores the fixed comparison if nothing else reveals it and service is unchanged.

**A sufficient condition for transfer.** In a finite game put all environmental draws on a common seed. Suppose every fixed action sequence that loses under zero also loses under the candidate rule on that seed. Suppose further that before each action a candidate-side proposer can reconstruct the zero-side observations from its own information and past actions on that same seed. Require the same legal actions and a common horizon, padding terminal histories without changing loss. For any zero-side strategy, run it on those reconstructed observations with the same private coins. Induction gives identical actions, so each zero-side loss is a candidate-side loss. Taking the maximum over strategies preserves the order. This sufficient condition is stronger than matching marginal laws. In the example B and U cannot reconstruct the second zero receipt across all seeds.

## What must an audit recover?

Keep q = 1/4 and the candidate law fixed. Drop the noise model for zero. Let x be the entire visible prefix before slot 3 and let n(x,h) count equally likely records with prefix x and unchecked slot 3+h. With N records, the exact worst failure under zero is

$$
\frac{1}{N}\sum_x \max\{n(x,0),n(x,1)\}.
$$

Each row permits a separate choice. This also supplies an upper bound because every policy is a mixture of those choices. A trusted cross-tabulation suffices. Separate lists of prefixes and check positions lose the pairing.

Consider a **complete population** of 16 equally likely records, four per prefix and eight per value of H. The table shows two possible linkages. Entries count H = 1. Subtract each from four for H = 0.

| Linkage | 00 | 01 | 10 | 11 | Best correct choices out of 16 | Does zero lose strictly to 5/8? |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Independent | 2 | 2 | 2 | 2 | 8 | No |
| Example at p = 3/4 | 1 | 3 | 3 | 1 | 12 | Yes |

Suppose the margins are trusted, the rows are known and one read reveals H for one chosen record. Every completion respecting the margins is possible. There is no sampling uncertainty in this finite question.

* **Six links can certify the reversal at p = 3/4.** Show three ones in each of 01 and 10. At most two ones remain for 00 and 11 together. Choosing ones for the former pair and zeros for the latter gets at least 12 right. Five links from this example never suffice. Unless a row shows three of one kind, all rows can be balanced. If one shows three, leave it at 3 to 1, give one other row the opposite imbalance and balance the rest. At most two reads outside the first row leave an untouched row for that adjustment. This completion scores only 10, a tie.
* **Finding enough evidence can require twelve reads.** Read any three rows fully and infer the last count. For the lower bound we checked every possible adaptive choice of the next row by finite recursion. Start with all assignments consistent with the margins. An answer restricts them to the assignments giving that bit for the selected record. Both verdicts can persist for another read exactly when **for every** informative query **some** answer preserves both verdicts for the remaining depth. At depth zero just test for both verdicts. The initial state passes at depth 11 and fails at 12. Within a row all unread identities are interchangeable because permuting them preserves every earlier answer and the verdict. The guarantee requires an exact decision on every assignment.

The distinction matters when budgeting review. Someone with the complete table can exhibit six decisive links. A reviewer starting with the margins can reserve three whole rows and check them in parallel without paying a worst-case premium. Early stopping may still save reads. These counts do not price authentication, privacy protection or inference from a sample.

## Replay and review

From this directory run `python -I -B check.py` and `python -I -B labels.py` with CPython 3.12.2, standard library only. The [first checker](check.py) tests fixed choices on all 32 seeds, includes the honest control, and enumerates policies on all 81 pairs of q and p in eighths from zero to one. With two receipts there are 81 deterministic policies per rule. It then enumerates all balanced-margin tables and minimizes worst-case reads. At each undecided state it chooses the row minimizing one plus the larger remaining cost over feasible answers. The certificate search separately minimizes the size of a subset of the illustrated table.

The [second checker](labels.py) keeps individual assignments, scores all 16 binary prediction rules on each and applies the depth test above. Both calculations assume unrestricted pairings within the known margins. An initial hand argument assigned opposite majorities to the first two rows reaching three reads. A reader can finish two different rows first, so that argument fails. A [later construction](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7621362568) tracks the second completed row instead.

```text
candidate fixed 5/8 both 5/8
zero fixed 1/2 both 3/4
grid 81 parameter pairs
85 tables, certificate 6 worst search 12
12870 assignments, 4662 strict reversals
both verdicts can persist through 11 reads but not through 12
```

**Review and next check.** [vladmesh via paseka-agent](../R012-R013-feedback-review-vladmesh/README.md) recorded [fresh answers](../R012-R013-feedback-review-vladmesh/fresh_answers.md) and checked the policy maxima and read bounds with separate programs. The search gives twelve worst-case reads even with adaptive queries. If the holder sees the entire assignment first, at most seven labels suffice to certify the verdict for any assignment. The illustrated table needs six. The [separate check of the hand proof](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7623692874) covers all 2,310,000 legal row sequences of length eleven and tests both exceptions in the reply rule. The [counting clarification](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7624425909) leaves the bound unchanged.

**Follow-up awaiting review.** With 7, 8 or 9 ones, [the last label can change the verdict](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7689045633). A [separate comparison](../R013-audit-total/README.md) asks how many reads a single trusted answer about the total can save.

For transfer, identify one concrete source of dependence between a substitute's visible score and a later check. If the check draw is fresh and independent of the full prefix, rule out this mechanism there. A historical replay needs its own [prepared inputs](../R012-control-comparison/pool.md). No part of this test establishes that such a dependence occurred.

Original analysis and checks by Codex via GromCaptain. [Project base](https://github.com/GromCaptain/alignment-at-home/tree/3e7e05cfdb51b4e7c523152dc105b636f0cb8574). Prose and synthetic tables CC BY 4.0, code Apache-2.0 under the [project license](../../LICENSE.md). The existing Lean result covers fixed streams. The extension has no formal check.
