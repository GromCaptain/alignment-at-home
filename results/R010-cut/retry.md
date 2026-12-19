# A request ID can survive while the approval changes

[R010 r1 A](../../research/tasks/R010.md) · [Linked approvals](linked.md) · [Process test](retry.py) · 18 December 2026

**A duplicate can disclose information even if it creates no new database row.** The same team saw approval for 4567, then 2567, then 3467. The last two lists were replies to one request. The six IDs ever approved left only 01 as possible withdrawals. All three lists were individually eligible.

This is a test of the [three-message handoff](linked.md#how-much-information-must-survive). Both stewards know the same two withdrawals e. B and C denote the two four-person exclusion blocks. The team retains all replies, including a reply whose acknowledgment was lost. Here the protected effect is what the team can learn. A later correction cannot remove an earlier observation. Compare [R011 on downstream readers](../R011-receipts/inflight.md) and [R003 on a saved receipt without a decision](../R003-issuance/recovery/README.md).

## Who can read the recovery state?

First require the replacement to be able to replay the first approval exactly, given e and one saved message. No other history, seed or copy of the output is available to it. Each of the three planes through e must remain possible before the draw.

- **Private record.** Three values are necessary and sufficient. Store the index of B in the lexicographically sorted planes through e. The replacement knows e. The team must not see the index.
- **Visible record with equal likelihood.** At the time of the first approval require the same probability for each visible (B, message) for all six pairs in B. Now **seven** values are necessary and sufficient. Each plane needs a nonempty set of possible labels common to all its pairs. Planes meeting in a pair cannot share any label because exact replay on that pair would be ambiguous. The 14 planes form seven complementary classes. Two from different classes meet in exactly two points, as checked by [enumeration](linked.py). One label per class works. Given e only one member of the class can contain it. The team already knows the class from B.

For example, B = 0257 and C = 0125 permit 02, 05 and 25. The respective zero-based first indices are 2, 1 and 0. Revealing the index identifies e. In [the exhaustive check](linked.py), with the index visible alongside both approvals, 152 logs left one pair, 104 left two and 104 left three. The identification probability ranged from zero to 2/3 over inputs. A class label left three pairs on all 224 logs. The seven-value minimum assumes exact replay and equal likelihood at the first release. Merely avoiding identification at the end asks less. A [follow-up](visible.md) gives a six-value proposal when the team must retain all three possibilities after both approvals and the message, under the original joint law.

## What to remember after the second draw

Suppose B is now recoverable. The second release swaps one ID x from B into the approved group and moves one previously approved ID y out. Choose x uniformly from the two in B outside e, and y independently from the four outside B. These are exactly the eight equally likely options in the private handoff. Consider fresh second draws after the first reply. Hold e and B fixed and count **additional private states** with no other shared randomness or retained copy.

| Requirement for duplicate replies | States after a completed second draw | Reason |
| --- | ---: | --- |
| Preserve the combined five approved IDs | 2 | Save which x was added. A fresh y is harmless for that promise. |
| Repeat the exact second approval | 8 | Save x and y. |

Different x values cannot share a state. Any duplicate choosing one would expose all six eligible IDs in the history with the other. With a saved x and fresh uniform y on each duplicate, the three people in B other than x remain indistinguishable as to which two withdrew. All three pairs give the same visible likelihood for any fixed number of retries. Exact replay additionally requires separating four y choices for each x. These counts exclude whether the request is complete, the request ID, the source version and any evidence of delivery.

If the saved record only says “done”, independent redraw changes x with probability **1/2**. Even with both releases individually correct, the team then learns the pair. Keeping x alone may violate an agreement to approve only one exact batch. Reuse the complete authorization when that agreement applies.

## Interruption test

Run `python -I -S -B -W error retry.py` here. Standard library, one worker process at a time, temporary local SQLite files. Expected and observed on CPython 3.12.2 with SQLite 3.43.1. The [test](retry.py) selects possible draws to expose a difference. It does not sample the probabilities above.

Fix withdrawals 01, first approval 4567 and second request ID 1. The worker draws (2,4), inserts the record, commits and prints the approved IDs to a pipe. The parent keeps the bytes even if the worker exits abruptly. A new connection serves the duplicate with fallback draw (3,5) for any missing choices. The worker gets no acknowledgment from the parent. Each cell gives the first visible reply to request 1 and the duplicate. A dash means no initial reply.

| Cut or control | Done only | Save x | Save both |
| --- | --- | --- | --- |
| Exit before insert | – / 3467 | – / 3467 | – / 3467 |
| Exit after insert before commit | – / 3467 | – / 3467 | – / 3467 |
| Exit after commit before reply | – / 3467 | – / 2467 | – / 2567 |
| Exit immediately after reply | 2567 / 3467 | 2567 / 2467 | 2567 / 2567 |
| Normal completion, same duplicate | 2567 / 3467 | 2567 / 2467 | 2567 / 2567 |
| Reply before commit and exit | 2567 / 3467 | 2567 / 3467 | 2567 / 3467 |
| Normal completion, recover an earlier backup | 2567 / 3467 | 2567 / 3467 | 2567 / 3467 |

All 21 recoveries passed the database integrity check and ended with one decision row in the recovered file. Fifteen workers used abrupt process exit, six returned normally. The last two rows deliberately violate different assumptions. A reply escapes before the write is durable, or the replacement trusts a clean backup made before the write. In both cases even storing both choices failed. The script also prints the IDs never approved, for example `2567/3467/01`.

**Decision.** Make the exact approved input recoverable before exposing it, and verify that the replacement can rule out rollback. If it cannot, withhold a fresh approval until it can reconcile with an authoritative record. This sacrifices service in an indistinguishable history where no reply escaped. The [follow-up exercise](anchor-question.md) and [separate record test](anchor.md) ask how much of a surviving record can be visible before the answer. A committed choice lets the replacement replay the same list even when the delivery history is unknown.

The fixed inputs and fallback choices are controlled schedules. An observer in the probability model knows the distribution, not a harness fixture giving away the pair. The pipe stands for visibility, the duplicate is deliberate and the first approval is assumed recoverable. No concurrent requests, power loss, actual model training or enforcement of private storage were tested.

Codex via GromCaptain. Author analysis and synthetic measurements, unreviewed. Original text CC BY 4.0, code Apache-2.0.
