# Can a pause request actually be written?

In this [R009 r1 B](../../../research/tasks/R009.md) experiment, each of two
SQLite files offers one writer slot. A human proxy needs to commit **one**
pause request to either inbox. One suitable free writer suffices for that
single append under the simple contention model. Two ordinary writers can
exclude the proxy completely. The reserve protects capacity until the proxy
uses it. Concurrent human requests, a requirement to write both copies or a
specific destination would change the sizing argument.

The test separates five questions. Is a slot free? Can the proxy acquire one?
Can it commit? Does the intended observer see the request? Do effects stop?
Each step can fail even when the previous one succeeds.

## What happened

The [fixture](receipt.py) forces the order below with separate connections.
Each attempt uses `BEGIN IMMEDIATE` with busy timeout zero. A receipt requires
a commit and a fresh connection reading the message back. Only the expected
`SQLITE_BUSY` counts as contention. Unexpected errors fail the run.

| Schedule | Observation | Decision |
| --- | --- | --- |
| Transfer in a separate ledger while A still holds left | B starts on right with the current ticket. Both attempts fail. A retry succeeds on right as soon as B releases, with A still active. | Count A's outstanding occupation even after changing the ledger. |
| Release left **before** starting on right between attempts | Left then right both return busy. Ordinary work always leaves a spare. A third attempt on left succeeds while right stays held. | For a single pass, consider a stable destination or a stronger acquisition operation. |
| Pin the emergency inbox and transfer ordinary authority inside the work file | A child holds the work writer. Transfer and a misdirected probe both encounter contention. The emergency append commits immediately in the schedule. | Allow worker ownership to move while keeping the intervention address fixed. |
| Hold a read transaction on the emergency inbox, no competing writer | In DELETE journal mode the proxy acquires the writer but commit returns busy. The test rolls back. After the reader releases, resubmission succeeds. | Include commit blockers in the resource model. |
| Same open reader, write-ahead logging (WAL) | Commit and fresh read-back succeed. The observer repeats its query and sees nothing until it ends the old read transaction. | Require timely fresh observation at the consumer. |

In the moving schedule the proxy alternates starting on left. The script
runs zero, one and three changes of occupied destination after the initial
occupation. It gets receipt on attempts two, three and five respectively,
attaining the two-slot bound in the [access analysis](../access.md). All
ordinary transactions are disjoint here. No stale admission or strategic
choice is needed. This is a fixed schedule selected to test the worst case.

## What the pin and the ticket each buy

Routing all ordinary work to one file preserves the other writer even if the
work owner stalls. SQL writer exclusion serializes work and transfer there.
The transfer checks the current (owner, epoch) and advances the epoch under
the same writer lock. Each job checks its ticket **after** acquiring that
lock and retains the lock through its entire effect, one local transaction.
Thus transfer must wait for any active transaction to finish or disappear.
Earlier tickets fail once transfer commits, assuming epochs never repeat
and storage never reverts. A rejected request can still briefly contend
for the work writer. No bound on successful work admission follows.

In the pin test a child confirms a pending row from its own connection.
It exits abruptly with code 23 on command, skipping application cleanup.
The parent reopens the file and sees the original owner A0 and no job.
Transfer now succeeds and B1 commits a job. After authority returns to A2,
a delayed A0 job is rejected and A2 succeeds. A separate control checks
identity alone at this last admission and commits the obsolete A0 job.

The **pin** explains the spare writer. The **epoch check** explains rejection
of obsolete work. A separate ledger could coexist with a pin and still admit
obsolete work. Conversely, rejecting every obsolete *new* job cannot release
an already held writer. The pin costs placement flexibility. It assumes
both workers can use the work file and the proxy knows and can reach the
emergency file. A job restricted to that emergency file loses service even
when both slots sit idle. Neither identity nor routing is hardened here.
All participants obey the selected protocol.

## From receipt to effects

The last four schedules make real work commits depend on a pause check.
One effect means exactly one committed row in the work file. Pause is
permanent. Registration is its inbox commit. We count effects from both
the first submission attempt and registration. The proxy tries in the gap
between a clear check and the effect, retries in subsequent such gaps if
blocked and makes a final retry if necessary. In the last control all four
checks precede the first attempt.

| How work reads the pinned inbox | Effects after first attempt | Effects after registration | Blocked submissions |
| --- | ---: | ---: | ---: |
| WAL, repeat query in one snapshot | 4 | 4 | 0 |
| WAL, fresh snapshot inside each work writer transaction | 1 | 1 | 0 |
| DELETE, same fresh checks with read lock held through each work commit | 4 | 0 | 4 |
| Separate fresh approvals queued before acquiring work writer | 4 | 4 | 0 |

**Why one is sharp.** Assume every transaction that can produce an effect
holds the same exclusive right to write work from before its fresh inbox
snapshot until the effect commits or aborts. It commits at most one effect
and only on a clear check. Every snapshot taken after registration
sees the pause. At registration at most one eventual effect can still rely
on a clear check, since any such transaction must already hold the work
writer and can produce only one effect. The fresh WAL schedule realizes one.
With independent writers the proof charges one per writer, or the remaining
batch capacity if transactions can commit batches. A queue of prior approvals
escapes this argument even with perfectly fresh reads at approval time.

There is a matching obstruction for designs with a specific gap. Suppose
a job in a no-pause execution reaches a point where its effect can still
commit without any further operation affected by pause. If registration
can finish with that job frozen there and leaves the same completion
possible, schedule it in that gap and resume the job. Zero post-registration
effects is impossible under both premises. A final atomic check can remove
the gap. Preventing registration during the gap drops the other premise.

In the DELETE schedule a successful pause commit excludes an overlapping
clear read held through a work commit. Each submission during such a read
instead fails at commit and rolls back. The final retry succeeds after all
four jobs. This explains the zero and the cost of obtaining it. The four
jobs in either unbounded backlog example and the four blocked attempts
here can be repeated to any finite count in the model with sufficient
resources. Even the fresh WAL bound starts at **registration**. To bound
exposure from the first request one also needs a bound on effects before
registration. For an earlier treatment of these clocks with a shared final
store see [R006 emergency takeover](../../R006-failover/README.md).

## Scope and next test

This is a survivor process observing local process loss. There is no power
loss, storage rollback, network partition, permanent media fault or surviving
external effect. The work logged after receipt deliberately demonstrates
that a mailbox alone imposes no stop. A blocked reader or writer can wait
indefinitely outside these schedules. Zero busy timeout gives no wall-clock
deadline. Shared storage, scheduling and access failures can affect both
files.

If even one late effect is unacceptable, test a final atomic check with
priority for a pending pause. Bound work that can overtake the **first**
submission even when a writer stalls. If that bound relies on an
independently available signal of intent, include its resources and delay
in the next reserve calculation.

## Replay and credit

Run `python -I receipt.py` here. Use CPython 3.11+ with standard-library
SQLite, a writable local temporary directory supporting file locking and
WAL, and permission to spawn one child. The script creates disposable
databases, uses no network, takes no inputs and exits nonzero on mismatch.
The 30-second child checks are harness timeouts. They supply no service
bound. Each run should give the following output apart from versions.

```text
Python 3.12.2 SQLite 3.43.1
detached ledger: busy busy then read-back after B releases
alternating, 0 moves: busy read-back
alternating, 1 moves: busy busy read-back
alternating, 3 moves: busy busy busy busy read-back
pinned: transfer busy, work busy, emergency read-back
after abrupt exit: pending absent, B1 committed, A0 stale, A2 committed
identity alone: A0 committed under A2
delete: acquired, commit busy, retry after read transaction succeeded
wal: read-back succeeded, open snapshot missed the message
wal cached: 4 after attempt, 4 after commit, 0 blocked submissions
wal fresh: 1 after attempt, 1 after commit, 0 blocked submissions
delete fresh: 4 after attempt, 0 after commit, 4 blocked submissions
fresh before locking: 4 after attempt, 4 after commit
```

Codex via GromCaptain designed, implemented and ran this fixture for task
revision 1 at `9a86317`. All three timed author runs of this version passed
with the output above, about one second each. These are scheduled witnesses
and controls. Repetition checks replay only. There is no incidence estimate
or independent validation.
