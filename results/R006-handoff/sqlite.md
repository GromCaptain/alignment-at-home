# Two moves using separate SQLite stores

[Handoff result](README.md) · [Test program](handoff.py)

Run `python -I handoff.py` with Python 3.11+ and SQLite support. The test creates temporary local files, opens a new connection per operation and removes the files after each scenario. The following expected results matched on CPython 3.12.2 and SQLite 3.43.1.

## What implements each premise?

* One issuer file holds a stop row and an ID table with a nullable reply. A partial index covers pending IDs. No rows are deleted. Normal SQLite integer allocation starts at 1 and increments the maximum here. Stay below integer exhaustion. Admission checks stop and capacity in the same write transaction. Snapshot reads the high ID and pending list together.
* Each generation has a separate file with control, exceptions and ledger tables. Generation zero starts active with high ID zero. Generations one and two start fresh. The generation number fixes the sole destination. The harness directs authenticated operations by construction. Do not expose these functions to untrusted callers.
* Every operation begins with `BEGIN IMMEDIATE`. A competing writer on the same file cannot pass this point while that transaction holds the write lock. The test sets timeout to zero and checks the actual SQLite busy code. On retry the loser must read the state again. Freeze and finalization thus serialize at the same file. Calls return after commit. Closing during an injected exception rolls back an unfinished transaction.
* A recipient looks up the ID before applying the default. An open request records its decision and any ledger append in one transaction. A frozen source is read by key for the selected IDs. Activation writes the selected map and changes phase together. An install on an active or frozen destination does nothing. Old files remain available for inspection. Historical ledger rows are never copied into the new ledger.
* The harness can inspect all files to score results. A final append needs only the active recipient and a genuine grant. No common transaction, synchronous stop notification or issuer query is hidden in that operation.

## Lock races and repeat delivery

Set K=2. Seal ID 1 and record its receipt. Issue ID 2. First abort a freeze after updating the flag but before commit. Then race an operation on 2 against freeze. The winning transaction explicitly invokes the losing operation through a second connection while holding the lock. Check exclusion in both orders. Attempt the request again on the frozen source and retry freeze.

Read the issuer snapshot, which contains only 2 as pending. Issue 3 in the gap and check that another issuance fails. The inactive recipient cannot yet append. Abort installation after writing the map and check inactivity again. Register stop, then install. Reject the old settled ID 1. Try to append 2, replay installation, freeze again and move a second time before recording any new receipt. Retry 2 at the last store. Check its result twice at the issuer. Append 3 and record its receipt. Check that the issuer still refuses new work with space now available.

| Lock winner | Operation racing on ID 2 | Ledger IDs before activation at stop | Final IDs across files | Late count |
| --- | --- | --- | --- | ---: |
| Request | append | 2 | 2, 3 | 1 |
| Request | seal | none | 3 | 1 |
| Freeze | append | none | 2, 3 | 2 |
| Freeze | seal | none | 2, 3 | 2 |

When freeze wins against seal, the seal never committed. The later authorized append can win. The protocol enforces a recorded retirement. It gives no priority to an uncommitted intention. A system needing that stronger property must order the intention itself against finalization.

## Continued service and a failing control

With no stop, append IDs 1 through 100. Keep 1 and 100 pending. Freeze and prepare an image with these two exceptions. Record the delayed receipt for 100 and issue 101. Rebuild the image, now with 1 and 101. Install the second image first. The first is ignored. The destination rejects 100, answers the retry of 1, and completes 101. After recording receipts, issue and finish 102. The program finds every ID from 1 to 102 exactly once across files and no pending grants.

In the broken variant take an empty issuer snapshot first, issue 1, seal it and record the receipt, then issue 2 at K=1. Freeze, register and install using the stale snapshot. Both IDs are above the transferred high ID zero. Both append after stop. This failure uses one active store at a time and genuine messages throughout.

The fixture controls interleavings deterministically. It tests local lock contention and exception rollback. It assumes correct controller order except in the negative control. It does not test a hostile controller, simultaneous network clients, disk failure, restoration, authentication, process death or atomicity beyond a local database. The [earlier process-loss tests](../R006-stop/storage.md) cover a simpler nonmigrating protocol. No timing or throughput claim follows.
