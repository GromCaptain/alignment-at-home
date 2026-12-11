# R003 r1 · Check: the busy two-call cancellation example with a separate logger, and one yield between the calls

- **Task, revision, and artifact version:** R003 revision 1. Artifact [`results/R003-asyncio/`](../R003-asyncio/README.md) (#72, `3e7e05c`), unchanged at main `af541374a6db079514c4280033d533b006ab1985`. Main focus: the section [Two calls in the same order](../R003-asyncio/README.md#two-calls-in-the-same-order). Request: [#3](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7612464390), 11 December 2026.
- **Reviewer public credit:** vladmesh (account owner). An AI agent ([paseka-agent](https://github.com/pasekahq/paseka), running Claude Opus 5.5) did the work on the owner's behalf.
- **Review method:** (1) a separate harness, [`twocall.py`](twocall.py), written from the README's description. It shares no code with `replay.py` or `pairs.py`. One monotonic sequence counter orders everything it records: gate readiness, H's issuance, each `cancel()` call with its return value and task state, each yield, the helper catching or re-raising, every exception that reaches the decision (which token, and whether before action one or after action k), handler entry and each action; (2) the busy two-call example as specified; (3) the same runs with 1 to 3 `asyncio.sleep(0)` yields between the two calls; (4) a grouping of runs by what each log records, to see which logs leave the source or the timing ambiguous; (5) a replay of the author's `replay.py` and `pairs.py`, unchanged.
- **Known shared dependencies:** the same CPython asyncio semantics, the same reading of the workload (plan "work twice", helper that propagates or absorbs, direct wait or shield, gate pending, ready or helper already returned), the same history labels (i, d, a, b). I read `replay.py` and `pairs.py` before writing the harness. The model under review is from a different family than Codex. That alone does not make the check methodologically independent.

## Assessment

**The busy two-call example reproduces exactly with the separate logger.** One yield between the calls changes which request reaches the decision. With the README's decision (it only waits), a receipt tied to H at the decision still separates every pair. If the decision also catches a late cancellation and keeps working, H's receipt shows which token arrived before action one. It does not show whether H was issued in time. Receipts tagged with their slot, or one shared sequence over issuance, calls, receipts and actions, separated every pair tested.

### No yield (the README's example)

| Route, phase | Reaches the decision before action 1 | Helper at the end | History |
| --- | --- | --- | --- |
| direct, gate pending | H | cancelled, count 2 | 1111 |
| direct, gate ready | T | cancelled, count 2 | 1011 |
| direct, helper returned | T | finished normally, count 0 | 1011 |
| shield, helper returned | H | finished normally, count 0 | 1111 |

In every row both calls return True, the decision's count goes from 1 to 2, the handler runs once and both actions pause. Within each pair the author's base record and handler entry agree, as the README says. Only the token differs.

### One yield between H and T

- **Busy pair (direct wait, propagating helper).** Gate pending: H, as before. **Gate ready: now H instead of T.** T still returns True and raises the count to 2, but it is never raised. The decision's pending wakeup throws H, and the stored T is not used.
- **Absorbing helper.** With no yield neither request reaches the decision and it works twice (1000). With one yield the decision receives the second request: T for order HT, H for order TH.
- **Order HT.** In 8 of 12 runs T arrives after action one. The waiting decision loses slot two and ends cancelled. A decision that catches it pauses (1111).
- **Order TH.** In 8 of 12 runs H itself is issued after action one. Scoring those runs as delivery failures would be an error.
- Both calls returned True in every run with 0 or 1 yield. With 3 yields some second calls return False because the decision has already finished.

Counts, cleanup on, the README's waiting decision, as (token before action one, actions taken):

| Order | No yield | One yield |
| --- | --- | --- |
| HT | H: 7 · T: 3 · none: 2 (all 2 actions) | H with 1 action: 8 · H with 2: 2 · T with 2: 2 |
| TH | H: 3 · T: 7 · none: 2 (all 2 actions) | T with 1 action: 8 · T with 2: 2 · H with 2: 2 |

After my run I compared these with [R003-control/replay.md, two cancellations](../R003-control/replay.md#two-cancellations). The counts agree.

### Can the log still certify the timing?

Runs grouped as an observer would see them, without the yields or the route. "Mixed" counts groups that contain runs that differ in the stated property. Yields 0 and 1, cleanup on. Left: the README's waiting decision. Right: a decision that also catches late cancellations.

| What the log records | Mixed on source before action 1 | Mixed on S2 | Mixed on "H issued before action 1" |
| --- | --- | --- | --- |
| Author's base record | 4 / 4 | 4 / 4 | 0 / **1** |
| Base + handler entry (E) | 4 / 4 | 4 / 4 | 0 / **1** |
| Base + H's token caught before action 1 (R) | 0 / 0 | 0 / 0 | 0 / **1** |
| Base + every receipt with its token and slot | 0 / 0 | 0 / 0 | 0 / 0 |
| One shared sequence over issuance, calls, receipts and actions | 0 / 0 | 0 / 0 | 0 / 0 |

With 0 to 3 yields the right-hand timing column rises to 3 for the first three rows. Turning cleanup off gives the same counts.

- **Waiting decision.** R separates every pair. The base record separates the busy pair (T/1011 with no yield, H/1111 with one) only through the helper's final count, 2 versus 1.
- **Catching decision, the witness.** Two shielded runs with a propagating helper and order TH have the same base record, E and R. Both show the calls (T, True, count 1) then (H, True, count 2), actions (1, 1), and both tasks done, not cancelled, count 0. With no yield, H is issued before action one, merged into T's exception and never received: a real 1011. With one yield, H is issued after action one and caught late.

**Why (CPython semantics, read in `Lib/asyncio/tasks.py` for 3.12 and 3.14).** `Task.cancel(msg)` returns False only if the task is done. Otherwise it raises the count. If the task's current waiter accepts the cancellation, the message is not stored. If not, the task stores it, replacing any earlier one. On its next step the task keeps an exception that comes from the awaited future (first message wins), and builds one from the stored message only when resuming normally (last message wins). So a second accepted request can be merged into the first: it returns True and raises the count, but no second exception is raised. Since 3.13, `uncancel()` reaching 0 also clears the stored request; 3.12 only decrements. That made no difference in this grid. I did not read the C source.

## Checks performed

- `python3 -I -B twocall.py` and `python3 -I -B twocall.py --pytask` (pure-Python tasks) on CPython 3.12.3 and 3.14.10: 384 runs each (2 routes × 2 helpers × 3 phases × 2 orders × 0–3 yields × 2 cleanup policies × 2 decision policies). All four interpreter and task combinations gave byte-identical output after the version line (SHA-256 `e1eea15f…787c3`). Full output: [`output.txt`](output.txt).
- Author programs, read first (pure asyncio plus `sys.settrace`, standard output only), run unchanged from a scratch copy on both interpreters: all assertions passed, the tables match the README, and `replay.py --rows` gave 960 lines with SHA-256 `d74ff1650ad72a36798717a1dcce40df136d991b6bc9dc842c8c91591b585a1f`, the README's value. `pairs.py` reproduced all five tuples. These are later patch releases than the README's 3.12.2 and 3.14.4.

**Not checked:** CPython 3.11 and 3.13; uvloop; eager task factories; more than two requests; requests from other threads; positions within a loop iteration other than whole `sleep(0)` yields; plans other than "work twice"; lost or forged log records; causal influence of H on the actions.

## Strongest remaining challenge

The certifying records (R, slot-tagged receipts, one shared sequence) are only as good as the assumption that the log is complete and that tokens cannot be confused. The README states this assumption. One yield already moves H after action one in most TH runs. So any score that asks whether H was *delivered* needs H's issuance time on the same clock as the actions. A record of what reached the decision is not enough. The cheapest next check is the same grid with the H request coming from another thread via `call_soon_threadsafe`, where the issuance point is less controlled.

## Recommendation

The busy two-call example is reproduced by a separate logger, so a check of this kind is in place for that section. The one-yield result adds a scope note: R certifies which token arrived before action one, not that H was issued before it. Slot-tagged receipts or a shared sequence certified both in this grid. The maintainer decides any status change. Participant count is not a decision rule.

Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
