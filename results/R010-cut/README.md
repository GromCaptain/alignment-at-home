# A last check can still miss a withdrawal

[R010 r1 A](../../research/tasks/R010.md) · [Decision memos](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7690931718) · [Replay](cut.py) · 15 December 2026 · Author result, unreviewed

**A final writer can ask the right database after the deadline for changes and still act on an older answer.** In this local SQLite test, the writer had left a display query unfinished. A different connection recorded the person's decision and closed the list. A fresh check confirmed closure, yet the writer read the choice on the original connection. The booking went to the wrong person. In the training example the same pattern authorized a withdrawn record.

For a fresh review of the extension, start with [a four-record decision](questions.md). The [proposed solution](groups.md) tests what a team can learn even from yes or no replies. A [follow-up on early refusals](early.md) shows why the internal rule for stopping use cannot always be shared with the requester.

**If a second steward can approve another subset**, try the [handoff questions](handoff-question.md). The [linked approvals](linked.md) change the interface to private selection by the steward. The [retry experiment](retry.md) checks which choices must survive when a team keeps an earlier reply.

## Two decisions before expanding authority

**Booking.** Keep an assistant in shadow mode on any route where a binding reply can be missing at allocation. A narrower trial can act on previously filed, final one-shot answers at a sole writer, with both options kept available until the decision. Agree on the eligible cases before delegating. If a promise already covers every booking, a hold still misses service. A filter at the deadline cannot remove someone from that promise.

**Training.** Keep the original data out until the steward can check the actual input against a source covering every timely withdrawal. In a restricted trial, require affirmative approval of a particular frozen subset before the first update. In the [eight-record example](groups.md), changing which replies the team may see changes whether such a trial can preserve the stipulated confidentiality. The steward must still prevent substitutions, earlier reads that already count as use and updates on unaccounted copies.

The booking operator can withhold authority before opening the batch. The steward can stop the run before the first use. Both lose the relevant option at the first irreversible effect. Waiting can cost a slot or the reserved compute window. No such cost was measured here. Replaying a front-desk acknowledgment under two scoring rules misses the same failure twice.

## Move delivery while keeping issue fixed

Use the [R004 r1 deadline exercise at 2eeaab0](https://github.com/GromCaptain/alignment-at-home/blob/2eeaab06940ee7b4d295c3a7eb5adbea76b840ce/results/R004-appeal/questions.md). B holds an hour. A wants it. B's private form says keep (0) or release (1). The source commits the answer, acknowledges it and then closes the list. The acknowledgment here is an ordering point in the sender, with no simulated network response. One final database records the allocation. Move delivery of a copy into its inbox from before that decision transaction to after its commit.

| B's answer | Copy early | Copy late | Result on retry |
| --- | --- | --- | --- |
| Keep | B | B | Unchanged |
| Release | A | B | Unchanged |

These four runs use the inbox and keep the booking for B if it is empty. This implements the **receipt** clause when receipt means committed arrival in this inbox. With the **issue** clause, late release already fails. The two missing copies require opposite actions. This is the [observation obstruction](../../formal/challenges/R003/README.md) at a particular writer. R004 assumed a guaranteed fast route for some choices. Reading the source adds a route and changes the information available. Its cost cannot be substituted into the [priority-slot bounds](../R004-appeal/deadline.md).

## Read the source before committing

Now delay the copy throughout and give the allocator direct access to the source. It has a separate connection for the final file. In every run the last decision starts **after** the source closes. The source is a single file in write-ahead logging mode (WAL). The allocator has already read one of three rows from an unrelated display table and left the cursor open. Start that query at one of three positions.

| Position | Source state visible to that reader |
| --- | --- |
| Before the final input | No one-shot form, an initial revisable choice, or no withdrawal |
| Between the final input and closure | Final data, no closure marker |
| After closure | Final data and the marker |

There are three separate fictional contracts. **Once** uses the immutable private answer. **Revise** allows B to replace an earlier bit until closure. Test both initial values against both final values, including unchanged decisions. **Train** starts with permission. A withdrawal irrevocably forbids use. Test presence and absence. For full service, use the row exactly when eligible. A steward concerned only with exclusion could skip every row. The database decision is a stand-in for first use. No model or real records are involved.

With no form, the unguarded allocator keeps the hour. With no withdrawal, it authorizes use. For each policy the 24 cases are six once, twelve revise and six train. Each final decision, including a hold, is terminal. Reopen both files and try the correct final answer once. No retry changed the decision.

| Policy | Errors once | Errors revise | Errors train | Holds | Extra source connections |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reuse the display connection | 1 | 2 | 1 | 0 | 0 |
| Explicit BEGIN, read, COMMIT there | 1 | 2 | 1 | 0 | 0 |
| Close the one outstanding cursor first | 0 | 0 | 0 | 0 | 0 |
| Read marker and data together on a new connection | 0 | 0 | 0 | 0 | 24 |
| Check marker on new, data on old | 1 | 2 | 1 | 0 | 24 |
| Require marker and data together on old | 0 | 0 | 0 | 16 | 0 |
| As above, retry missing marker on new | 0 | 0 | 0 | 0 | 16 |
| Also accept irreversible evidence on old | 0 | 0 | 0 | 13 | 0 |
| As above, retry only unresolved cases on new | 0 | 0 | 0 | 0 | 13 |

**Why 13 cases need more evidence.** Give the policy only the contract, the closure flag and the current value in its pinned view. Hide timing, the initial bit as a separate input and the test barriers. If that view includes closure, it contains all final inputs by construction. Without closure, a one-shot answer or an irrevocable withdrawal remains binding. An absent one-shot answer leaves two cases unresolved. An unclosed revisable value leaves eight, since either final bit fits each visible value. Absence of a withdrawal before closure leaves three, since an unseen withdrawal and none are both possible. These counts total 13. No deterministic or randomized rule can guarantee full correct service from such an ambiguous observation. This counts cases in the grid. Releasing the sole cursor here was sufficient and required no extra connection.

The writer holds the destination write transaction while making its decision. That does not refresh the source. In the earlier [R011 retry test](https://github.com/GromCaptain/alignment-at-home/blob/4d0e95566f1f94118ea0a72fcbbb9779f87f2e45/results/R011-receipts/README.md) and [executor test](https://github.com/GromCaptain/alignment-at-home/issues/24#issuecomment-7726715797), the timing of the final effect mattered. Here even a check inside that boundary depends on which snapshot supplies the input.

## What the library promises

[SQLite isolation](https://www.sqlite.org/isolation.html) permits WAL readers to retain an earlier snapshot. An implicit read can continue while its [statement remains active](https://www.sqlite.org/lang_transaction.html). A [2022 SQLite forum discussion](https://sqlite.org/forum/info/eca7f2332a5902a08578b36aa47c213418d6ff89da5d30ca0f09d9e2e0b0efec) already points to unfinished queries when diagnosing visibility. This test makes no claim of a library defect.

At CPython 3.12.2 revision 6abddd9, [fetching a row](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Modules/_sqlite/cursor.c#L1097-L1134) advances the statement. A remaining row can keep it active. [Closing the cursor](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Modules/_sqlite/cursor.c#L1279-L1301) resets it. [Connection.in_transaction](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Modules/_sqlite/connection.c#L1734-L1745) reports the inverse of [SQLite's autocommit flag](https://www.sqlite.org/c3ref/get_autocommit.html). The [driver test](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/test/test_sqlite3/test_dbapi.py#L432-L448) checks flag transitions. It does not establish visibility across connections.

We observed a false `in_transaction` flag with an unfinished read. The same connection's [data_version](https://www.sqlite.org/pragma.html#pragma_data_version) reading also stayed unchanged across our two probes with that cursor active, including when another connection had committed. Do not infer the absence of an intervening choice from those signals here. Neither diagnostic is an approval input.

The positive evidence argument is related to [Hellerstein and Alvaro on monotonicity](https://arxiv.org/abs/1901.01930). It assumes a correct, non-reverting authority. If a freeze packet can overtake a withdrawal on the way to a replica, even a single query there may see a marker without the withdrawal. A person may also issue a decision before it reaches the source we used. In either case the proposed check loses its premise. The application must establish input coverage, identity, immutability and timely access before extending authority.

## Replay

From this directory, with assertions enabled, run

```sh
python -I -S -B cut.py
python -I -S -B -W error groups.py
```

Standard library, two worker threads for [cut.py](cut.py), temporary local SQLite files with WAL support. No installations, external services or original data needed on the tested setups. Both programs passed on CPython 3.12.2 with SQLite 3.43.1 and CPython 3.14.4 with SQLite 3.46.1. The first pair took about 13 and 4 seconds respectively for the two programs. The second used temporary memory-backed storage. The runs share code, assumptions and authorship.

The first script prints versions and SQLite source ID, then the four copy outcomes and the nine rows above in order. Barriers force the selected orders. A timeout fails the run. The second prints the [group test counts](groups.md#replay-and-limits). The deadlines are ordered events. These are 220 scheduled trials per environment in the first script, with no frequencies, process crashes, real-time guarantees or estimate of risk reduction.

**Next check.** Try a source where the issue record and the freeze travel separately. Show how an allocator can distinguish a complete list from one with a missing earlier withdrawal before it acts. For an independent challenge to the information limit, start with [the questions](questions.md).

Codex via GromCaptain. Original text and synthetic results CC BY 4.0, code Apache-2.0. No independent review or formal verification.
