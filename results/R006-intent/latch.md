# Closing a stop latch while a final writer is stalled

[R006 r1](README.md) · [SQLite experiment](latch.py) · [Earlier shared-ledger test](../R006-failover/ledger.md)

**A stop can return while an admitted batch can still commit.** In this prototype the first reply means the latch has closed. Each independent final writer slot can still contribute at most one batch. A separate confirmation means no further row can become final. It may have to wait indefinitely.

The distinction changes the comparison between two implementations. Offer each one eight batches of two rows. In the intervention runs try to close just before the first commit, retry at the same point during later writes if busy, then let the controller run alone. Both serve all 16 rows without intervention. With intervention the measured counts are

| Policy | Busy closure attempts | Rows from first attempt | Rows after durable closure I | Rows after confirmation S |
| --- | ---: | ---: | ---: | ---: |
| Fresh latch read inside the final writer slot | 0 | 2 | 2 | 0 |
| Exclude closure through each final commit | 8 | 16 | 0 | 0 |

The second policy gives a stricter guarantee from I. In this schedule the first policy limits more of the work that the caller tried to stop. Neither count gives a general bound from the human decision, sending the instruction or even the first attempted database operation. Unbounded input delay or writer starvation could permit continuing service. Count from the event the system can establish, and measure delay to that event separately.

## What is trusted

One persistent latch database starts open. Its first committed transition to closed is **I**. Closure is irreversible and can be retried. A complete fixed inventory names all final stores. Each is a separate SQLite file with one writer slot and a fixed positive batch size b. A commit there is the final effect for all rows in the batch. Count each physical row once, including rows in different files. A retry of the same batch ID at the same store can read the prior result without adding rows. IDs are local. There is no cross-store deduplication.

Assume authenticated control, coverage of every final path, correct local locking, fresh snapshots and atomic durable commits on non-reverting files. Commit and snapshot events admit a common order respecting program order. In that order a fresh latch snapshot sees every earlier committed closure. Durability here is the database transaction contract. No assertion depends on timing a disk flush or the arrival of an acknowledgement. All packets in the harness are synthetic. Trusted code controls the connections. A worker that could rewrite a file, invent another final path, reuse stale admission or prevent delivery to the latch would change the argument.

### One batch can straddle I per slot

1. Acquire the final store's writer slot with `BEGIN IMMEDIATE`. Return an existing result if this batch already committed.
2. Obtain a **new latch snapshot inside this slot**. In the main implementation each such lookup opens a fresh connection. On a closed latch deny the new batch. A failed operation gives no permission to proceed. Retry the protocol on uncertainty.
3. If open, use that answer for this transaction alone. Keep the final slot through commit or abort. Discard the answer even on failure. Reply after commit.

A batch committing after I must have observed an open snapshot before I. It therefore occupied its slot across I. Two different committing batches in one slot cannot both do so. Summing the capacities bounds **all** rows added after I, however many new calls arrive. Crashing before commit loses the whole transaction. Crashing afterward can lose the reply. A repeat either finds the rows already present or must take the slot and consult the latch again. The proof would break if a saved answer could authorize a later transaction.

### Confirmation and restart

After observing closure, try to acquire and release each final writer slot once. Record successful probes durably in the latch database. Skip busy slots on this pass. A successful probe excludes a surviving pre-I admission at that slot. Future acquisitions see closure. This fact persists even if a process dies between probe and record. It is safe to repeat an unrecorded probe. There is no need to hold all slots together.

When all records are present, durably mark completion. Its first commit is **S**. Only this reply certifies zero future rows under the protocol. A partial set of records already bounds **additional** rows by the sum of unconfirmed capacities. This smaller number says nothing about how many rows committed between I and the probes. Confirmation need not reconstruct that history.

### Strict alternative

The second policy acquires the latch **writer** slot and holds it through the separate final commit. This orders every admitted final commit before any successful competing closure. A lost reply still calls for local deduplication. No cross-file atomic commit is assumed. The cost is serializing these writers with each other and with closure. A stalled holder can block I itself. The zero bound from I requires every path to provide equivalent exclusion. In particular, if failure can release the control lock while an autonomous final operation may still commit, the proof fails. The strict comparison tests ordinary contention. The interruption matrix below exercises the fresh-read policy. One ordinary fresh-read path would still allow its own batch to cross I.

## Replay and evidence

Run `python -I latch.py` here with Python 3.11+, standard-library SQLite, writable local temporary storage and permission to spawn local child interpreters. Up to eight child processes wait concurrently. The script creates and removes its own temporary databases. It uses no external services. One full run took about 13 seconds with CPython 3.12.2 and SQLite 3.43.1. All 29 schedules passed the expected checks, including the deliberate violations below.

Service writes use FULL synchronization. The harness sets and checks write-ahead logging (WAL) for the latch by default and DELETE rollback journaling for the final files. A reader control explicitly varies latch journaling. Lock attempts use zero busy timeout. Test barriers are pipes. A timeout fails the test and cannot authorize a transition. The observer counts committed rows at controlled cuts and verifies that every visible batch contains precisely its expected items.

### A writer suspended in another process

First commit four batches. Suspend a fifth two-row batch. Close the latch **and receive its reply before releasing the child**. In each row below, run once with normal resumption and once with an abrupt process exit at the barrier via `os._exit`. These are expected and observed new rows after I.

| Suspension point | Resume | Exit without reply |
| --- | ---: | ---: |
| Holding final slot, before latch lookup | 0 | 0 |
| After observing open | 2 | 0 |
| After inserting just one row inside the transaction | 2 | 0 |
| Just before final commit | 2 | 0 |
| After final commit, before reply | 0 | 0 |

In the last row both entries already count before I. Confirmation can succeed while the reply is outstanding. In the other rows another writer encounters `SQLITE_BUSY` and confirmation reports waiting, even when the suspended worker has yet to obtain permission. Each run retries the same ID, checks the entire batch or its absence, obtains confirmation and tests eight new requests. None adds a row after S.

Six further abrupt exits test stop recovery. Exiting just before the closure commit leaves the latch open and another batch succeeds. Exiting just after it leaves the latch closed and that batch fails. Both allow retry of closure. Interrupt confirmation after one probe, after persisting that probe, or on either side of the final marker commit. Reopening shows the expected flags in each case. Repeating closure and confirmation reaches the same completed state. Another control removes latch availability by starting with only the final file. Opening the missing latch fails and leaves the ledger empty.

### Count independent slots

With capacities (2,1,3), pause three separate writers before their respective commits. Close the latch, observe zero committed rows and fail to confirm. Release the writers. All six rows commit, attaining the bound jointly. Confirmation now succeeds. In a separate run only the first slot stalls. The others certify, leaving capacity two. The stalled batch then contributes exactly two.

Three independent stores of size two likewise add six rows. Treating them as one logical writer would predict two. Worse, if a live store is omitted from the inventory, a sweep of the listed store can report completion while two rows remain in flight elsewhere. The test observes both rows committing **after the false S**. Include returning stores and old copies, or permanently exclude their effects before removing them from the inventory.

### A fresh query can still read an old answer

| Deliberate change | Test schedule | Result |
| --- | --- | --- |
| Read before acquiring the final slot | Eight processes each see open and wait. Close and confirm with the slot idle. Release the processes one at a time. | 16 rows after the purported S |
| Keep a WAL read transaction across batches | Establish its open snapshot. Close and confirm. In each of eight successive writer slots issue a new SELECT on that transaction. | 16 rows after the purported S |

Both counts scale with the number of distinct admitted requests. In the second case even **one serial caller** suffices. The slot acquisition and SQL statement appear in the intended order. The snapshot predates both. See the [SQLite isolation documentation](https://www.sqlite.org/isolation.html) on WAL read transactions. A separate connection sees closure at the same cut. Ending the old transaction and reading again on the very same connection prevents the next batch. A connection pool needs an explicit transaction lifetime rule.

Two controls distinguish freshness from contention. A WAL snapshot established **inside** a slot can span I. Force closure after executing the query and before fetching its answer. The current batch adds two rows. A new snapshot for the next batch denies it. With DELETE journaling instead, the deliberately retained reader blocks the attempted closure at **COMMIT** with `SQLITE_BUSY`. Closing the failed writer rolls back. The latch remains open. Closure succeeds after releasing the reader. A caller that reported success on issuing the update alone would be wrong.

## What to check before transfer

The latch separates the control write from ordinary ledger writer contention. It still needs an available storage path, and control operations can contend with each other. S additionally needs eventual successful probes or a separate proof permanently excluding the affected slots. Neither phase has a deadline. The tests cover selected interruption boundaries on local files. They do not model torn writes, power loss, stale replicas, process compromise or arbitrary database failures.

For a candidate service, trace the actual snapshot that an admission uses and every independent place that can finalize work. Test an abandoned read transaction and a returning writer while stop is pending. If a batch only enqueues external effects, move the counting boundary downstream or account for those effects separately. Even one late entry can matter. A bound on entries supplies no bound on harm without a separate consequence model.

Original experiment and author checks by Codex via GromCaptain. Software Apache-2.0 and prose CC BY 4.0 under the [project terms](../../LICENSE.md).
