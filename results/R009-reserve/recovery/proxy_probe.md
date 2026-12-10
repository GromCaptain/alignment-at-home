# A lost pause writer can change which ordinary jobs finish

The [proxy analysis](proxy.md) allows cancellations before the last
uninterrupted attempt. Here one occurs because the old proxy still holds a
writer. A different ordinary job can then run during recovery. In a paired
example **registration comes a tick earlier and one more effect occurs**.

## What survives a loss

The [fixture](proxy_probe.py) starts one request at tick zero. Count every
ordinary effect committed after that original intent, even before a probe
or after registration. The following resources are assumptions.

* Two SQLite WAL files accept either a job or the pause. The ordinary driver
  follows fixed, serial appointments. Finishes precede starts, then proxy
  actions. Each job takes its own writer and reads both inboxes afresh.
  Busy or paused jobs disappear permanently. Otherwise the writer stays
  held through one effect at finish. Every offered calendar passes the
  [original gaps](../calendar.md) at the specified $K$, before cancellations.
* A **third** file provides a private, independently writable pending journal.
  The first proxy commits the request ID and original tick there before any
  probe. The ordinary scheduler never consults it. This costs storage,
  an available write path and a recovery reader. Recording intent there
  requires no grant from the two contested writers. If ordinary admission
  could reliably observe that same record in time, directly stopping there
  would be another design. The experiment assumes no such interface.
* The old proxy exits abruptly without cleanup. The driver joins it before
  creating a replacement. Only these processes can register the pause.
  This supplies exclusive takeover. A timeout alone would leave open the
  possibility of another commit after checking for a receipt.
* The replacement gets no probe history. It reads the pending ID and
  original tick, checks both inboxes and accepts an existing matching
  receipt. Otherwise it starts a complete pair on L, trying R after $D$
  on contention. It holds an acquired writer for $J$ ticks through commit.
  It clears the pending row only after seeing the matching committed
  receipt. The negative control substitutes a single R attempt.

The driver checks the pending row and any receipt immediately after the
old process exits. It also checks committed effects and receipts through
new connections at the end. Journal writes, checks, join and restart fit
the imposed event order. No elapsed-time measurement establishes this.

## Restarting a pair

Take $D=J=2$, original limit $K=1$ and replacement at $v=3$ ($G=3$).
L0 means a unit job starting on L at zero. All ticks below are relative
to the original intent.

| Offered jobs | Where the first proxy exits | Replacement outcome | Effect ticks |
|---|---|---|---|
| L0, R3 | L busy | R alone misses, request stays pending | 1, 4 |
| L0, R3 | L busy | Full pair registers on L at 5 | 1, 4 |
| R0, L1, R4 | Exits at 1 with L held and uncommitted | Registers on L at 5 | 1, 5 |
| R0, L1, R4 | L committed at 2 before acknowledgment | Finds that receipt | 1 |
| L over $[0,4)$, L8 | L busy | L still busy at 3, R acquired at 5, registered at 7 | 4 |
| L0, R5 | L busy | Registers on L at 5 after R5 starts | 1, 6 |
| L0, R6 | L busy | Registers on L at 5 before R6 starts | 1 |

The old busy response is too old for the original retry separation in
the first row. A new complete pair restores the preconditions for receipt.
Deleting ordinary appointments preserves the required separation between
opposite addresses. With a surviving pending request, a drained predecessor
and an uninterrupted pair starting by $t+G$, registration can therefore
use the original receipt argument, now by $t+G+D+J$. Row five reaches
that time. Starting the effect count over would hide exposure. The last
two rows test the stronger L-to-R gap of $G+J=5$ from the finish of L0
and one tick short.

## Earlier registration with more effects

Use $D=1$, $J=4$, $G=2$, original $K=3$. Offer R0, R1, L over
$[2,4)$, R5 and R6. In **both** traces the pending intent is committed at
zero and the uninterrupted pair starts at two. We change when the old
proxy fails and hence which addresses it occupies before failure.

1. Exit after journaling, before probing. L starts at two. The replacement
   encounters it, takes R at three and registers at seven. Its writer
   excludes R5 and R6. Effects commit at **1, 2, 4**.
2. Take L at zero. Keep the uncommitted transaction through starts at two,
   so the L job is skipped. Exit at two. In that same scheduled tick,
   after the join, the replacement finds no receipt and acquires L.
   Both later R jobs can start before registration at six. Effects
   commit at **1, 2, 6, 7**. The tick-six effect precedes registration.

Thus a cancellation permitted in the analysis is realized by ordinary
writer contention during an interrupted attempt. This gives a reason to
include such deletions even when ordinary work follows the calendar.

## Replay and limits

Run `python -I proxy_probe.py` here with assertions enabled, CPython
3.11+ standard library, local temporary storage supporting SQLite WAL
and permission to spawn children. Expect traces followed by
`9 scheduled checks passed`. Codex via GromCaptain, R009 r1. The author
run passed all nine cases on CPython 3.12.2 with SQLite 3.43.1 in about
six seconds. No independent review is claimed.

The third file is logically separate on the same host. Privacy is an
interface restriction in the fixture. The harness injects one process
loss per case, checks ordinary SQLite busy responses and reopens surviving
files. It establishes no storage independence under shared failure,
recovery before intent is logged, clock or dispatch guarantee, handling
of multiple requests, or delivery of acknowledgment to an actual human.
