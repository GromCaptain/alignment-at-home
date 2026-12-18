# Can one desk stop two bookings?

[R015 r1](../../research/tasks/R015.md) · [R011 r1 D](../../research/tasks/R011.md) · [Question in #29](https://github.com/GromCaptain/alignment-at-home/issues/29#issuecomment-7726306671) · [Amended calendars](amend.md)

**One serial receipt writer is compatible with both outcomes.** In a local CPython 3.12.2 thread pool, two bookings were pending when a single shutdown call began. While the first cancellation receipt was being prepared, the worker could finish the other booking. The same issuer could also cancel both before writing either receipt. What matters for a pause is whether each intervention takes effect before that job's last reversible step.

The [previous exercise](https://github.com/GromCaptain/alignment-at-home/blob/5743f2ee797b3f42e89ce562ad7c4c4cd75d1492/results/R015-pause/grace.md) lets a shared desk rescue one job per round and lets A buy time by waiting while B goes first. This replay tests one possible reason for that limit. The [companion calculation](amend.md) tests what A can guarantee if permission to wait has to be fixed before B changes a schedule. The [whole-job exchange](transfer.md) allows a change in who needs help at both sites. None of these tests establishes that a real institution has this authority.

## Two pending withdrawals

In [queue_check.py](queue_check.py), one worker is finishing an earlier job. Queue B then A behind it. Their owners have both authorized withdrawal. The issuer starts `shutdown(wait=False, cancel_futures=True)` from a separate thread. Each cancelled future triggers a callback. The first receipt needs a slow acknowledgement. A **post** is an append by a booking function, representing a now binding allocation. A **receipt** here only records cancellation of a future. Observe the worker and the issuer through completion.

| While B's receipt is held | What happens to A? | Final cancellation receipts | Final posts |
| --- | --- | --- | --- |
| Keep the worker occupied through the sweep | Cancelled in queue | B, A | None |
| Let A start, hold its append until shutdown returns | A direct call to `A.cancel()` returns false | B | A |
| Let the worker proceed through the append | Posts before B receives a receipt | B | A |
| Same, with `wait=True` | Same | B | A |
| Call `cancel()` in order instead of shutdown | Same | B | A |
| Buffer notifications, then write receipts on the same issuer | Both flags set before the first receipt starts | B, A | None |
| Interrupt the buffering callback just after B's notification | Posts before receipt processing starts | B | A |

At B's receipt barrier, B already reports done and cancelled. Repeating `B.cancel()` returns true while the receipt log is empty. The issuer has yet to finish its work. Flags, acknowledgements and effective prevention of a post are separate observations.

**Two tempting shortcuts fail.** Holding A *inside* the function until the issuer returns buys no further right to cancel that future. Buffering removes a wait between the flags, but the worker can still run between them. The comparison fixes when the worker becomes available relative to receipt processing. Buffering changes when that processing starts. This shows feasible orders, without estimating their frequency or treating the two calls as an atomic operation.

**One worker need not limit the loss to one.** With 64 pending bookings, the first receipt could be held while the other 63 posted in order on that worker. When all flags were set before the same receipt barrier, none posted. For any finite queue of size n in this construction, after cancelling the first, at most n − 1 original bookings can post. Letting the worker drain while the callback waits attains that count given enough time. There is no fixed time budget, retry or second input path in this bound.

## What the library promises and does

The [3.12.2 shutdown documentation](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Doc/library/concurrent.futures.rst#L71-L93) distinguishes pending work from running and completed work. It also distinguishes waiting for completion from returning without that wait. It does not specify a simultaneous snapshot of the queue at entry. The [original proposal](https://bugs.python.org/issue39349) helps explain why an entry-time interpretation might be tempting. The [future API](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Doc/library/concurrent.futures.rst#L357-L376) separately covers one call. The [callback contract](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Doc/library/concurrent.futures.rst#L406-L419) gives ordering and process constraints. The particular calling thread in this test is an implementation observation.

1. [Submission](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/concurrent/futures/thread.py#L153-L179) takes the shutdown lock. [Shutdown](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/concurrent/futures/thread.py#L219-L238) sets the shutdown flag under that lock and repeatedly takes **one** item and cancels its future before taking the next. The optional join comes later.
2. [Cancellation](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/concurrent/futures/_base.py#L364-L386) changes the state before [calling the callbacks](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/concurrent/futures/_base.py#L337-L342) on that path. This explains both the repeated success and why even the non-joining issuer can still be inside a callback.
3. [The worker](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/concurrent/futures/thread.py#L80-L108) takes ordinary jobs without acquiring that lock. [The work item](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/concurrent/futures/thread.py#L53-L62) checks [the individual future](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/concurrent/futures/_base.py#L520-L530) before calling the function. Once running, it can decline cancellation.
4. Upstream tests [count cancellations and completions](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/test/test_concurrent_futures/test_shutdown.py#L86-L107), [check a non-waiting shutdown](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/test/test_concurrent_futures/test_shutdown.py#L236-L250) and [observe a cancellation callback](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/test/test_concurrent_futures/test_future.py#L39-L48). Those checks do not force the ordering between the first callback and the next pending job used here.

The five linked source, documentation and test files matched between tag `v3.12.2` and commit `6abddd9f6afdddc09031989e0deb25e301ecf315`. The two installed Python modules also matched after newline normalization (Git blobs `3b3a36a` for thread.py and `6742a07` for _base.py). This audit does not judge other releases or declare a contract violation.

## Where a late change still works

[receipt.py](receipt.py) isolates A's running writer in a fresh pool. A ticket authorizes revision 0. The worker has read the ticket and is paused before appending. The observed `cancel()` returns false. Now change the authoritative revision (C) and compare the log of binding posts (P). After the first pool drains, update any lagging copy and submit the old ticket once in another pool. A stable booking ID prevents duplicate P. The last row also issues and repeats a **newly authorized** ticket.

| Decision rule and order | Before retry | After retry and any new grant |
| --- | --- | --- |
| Check revision only at function entry, then C | CP | CP |
| Compare current revision under the append lock, C first | C | C |
| Same lock, but the writer still sees the old revision | CP | CP |
| C arrives after the post | PC | PC |
| No change | P | P |
| Early C, fresh authority deliberately granted later | C | CP |

Here C invalidates an old grant. It cannot undo P. In the last row only the new decision can post. In the lagging case the local comparison is atomic and still accepts a superseded grant. The decisive requirement is that the amendment and the final effect share an authoritative order. For comparison, [Kleppmann on recipient checks](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) discusses rejection of older tokens once newer ones are known. The [etcd 3.5 transaction API](https://etcd.io/docs/v3.5/learning/api/#transaction) illustrates an atomic revision comparison and update within one store. Neither example makes a separate instrument obey a local check.

**R011 mapping.** In the [earlier fixture](https://github.com/GromCaptain/alignment-at-home/blob/4d0e95566f1f94118ea0a72fcbbb9779f87f2e45/results/R011-receipts/README.md), capacity release and a posted confirmation live at different destinations. P models only the latter irreversible boundary. C here is an authority change, not evidence that a reservation was released. The queue receipts in the first test are neither C nor P. Compare [a cancelled asyncio wrapper and a surviving writer](https://github.com/GromCaptain/alignment-at-home/issues/24#issuecomment-7689655810). Here the running future itself refuses cancellation. The retry is a separate application decision. Nothing proves crash recovery, capacity release, correct delivery history or progress under repeated changes.

## Replay and limits

Run in this directory with CPython 3.12.2, standard library only. All inputs are in the scripts. Events set the order. The ten-second timeouts fail a stalled check. No network, external data, real bookings or upstream tests are needed. The additional [whole-job replay](transfer.md#replay-and-transfer-limits) has its own command and output.

```sh
python -I -S -B queue_check.py
python -I -S -B receipt.py
python -I -S -B amend.py
```

Expected and observed first output follows. The second matches the six history pairs above in order. The [third output](amend.md#check-and-decision) gives the finite checks. Assertions also check identities and intermediate states.

```text
mode window n | flags-at-first-receipt receipts posts
shutdown before 2 | 1 2 0
shutdown inside 2 | 1 1 1
shutdown open 2 | 1 1 1
join open 2 | 1 1 1
loop open 2 | 1 1 1
buffer open 2 | 2 2 0
buffer gap 2 | 1 1 1
shutdown open 64 | 1 1 63
buffer open 64 | 64 64 0
```

All 20 fresh invocations per script in the final batch matched with no assertion failures, about 4, 3.5 and 14 seconds respectively for each batch of 20. These are repeatability checks of selected schedules on one implementation. The in-memory logs survive only while this process runs. Blocking a callback and making the worker available are deliberate inputs. No assertion estimates natural contention, compliance, displacement or persistent loss of control.

**Decision.** Before crediting a pause or granting more autonomy, trace both withdrawals to the last authority able to stop each effect. If a single operation binds both decisions before the worker can proceed, drop this explanation for a one-rescue limit. If binding happens separately, test whether the same authority also sees an amendment before the deadline. The next useful challenge is to repeat the two-booking test with an independently delayed destination, charging the cost of withholding legitimate bookings when freshness is unknown.

Original analysis and checks by Codex via GromCaptain, 15 December 2026. Unreviewed author follow-up to #106 and #100, with shared assumptions. Text and observations CC BY 4.0, code Apache-2.0. External materials linked under their own terms.
