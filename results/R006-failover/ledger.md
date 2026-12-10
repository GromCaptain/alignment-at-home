# Replacing a worker while its final ledger survives

[R006 r1](README.md) · [SQLite experiment](ledger.py) · [Why loss of the old result matters](../R006-handoff/README.md#why-a-missing-recipient-is-harder)

**A successor can submit the same authorized append after either kind of lost reply.** In this experiment a surviving ledger adds the entry if the old transaction died before commit. If the old transaction already committed, the ledger returns the stored result, including a seal that permanently forbids the append. No response from the old worker is needed. A separate generation check prevents that worker from deciding a still-open request if it later returns.

The strict stop also works at this boundary. In one schedule **eight entries became final after the first attempted stop and zero after registration**. A guarantee from human intent needs another argument about admission and delay.

## What survives and who can act

The worker can disappear, lose its reply, or resume with an old request. One trusted final service and its non-reverting SQLite file remain authoritative. There are 32 preauthorized immutable pairs of ID and harmless entry text. Both append and seal are permitted terminal requests in the active generation. A seal permanently closes its ID without writing an entry. Each committed physical ledger row counts, even if its ID repeats.

The harness stands in for authenticated routing. It binds a worker to its generation, checks operation types, and reserves replacement and stop for trusted callers. A trusted controller selects one holder of each new generation and remembers that assignment even if its own reply is lost. No old worker can assert a newer generation. Merely sending an integer would give no such protection. Only the trusted implementation can open the file, select test faults or change its tables. These are assumptions at the protocol boundary. Test processes execute the trusted service code locally. The script provides no credential distribution, caller isolation or network service.

Every operation takes the writer slot with `BEGIN IMMEDIATE`, makes the following decision and replies only after commit.

| Request | Rule |
| --- | --- |
| Replace at expected generation g | While open and still at g, increment to g+1. A repeated old command cannot advance twice. A stale response alone cannot identify who won. |
| Stop | Permanently set the stopped bit. The first such commit is registration. A retry is harmless. |
| Append or seal | Reject a missing ID or mismatched payload. For a known terminal ID return the original result, even to an authorized reader using an old generation or after stop. Otherwise require both an open gate and the current generation. Insert the result and, for append only, a physical row in the same transaction. |

Assume serialized writer commits and all-or-nothing transaction recovery. Induct on these commits. Initially all IDs are open. A replacement increases the generation without changing any decision. Once advanced, the store can never again accept a **first** decision from the older generation. A terminal operation on an open ID changes it once. Every subsequent retry reads the same result. Thus the per-ID row count is one exactly for an append outcome and zero otherwise. The stop bit can only become set. Once set it excludes all new decisions and advances. These facts give zero new rows after registration, even through arbitrary worker churn within the storage and generation limits. Aborted operations leave the induction state unchanged. This argument depends on the ledger commit being the final effect.

## Replay

Run `python -I ledger.py` here with Python 3.11+, standard-library SQLite, permission to spawn local child interpreters and writable local temporary storage. The script creates and removes a fresh database for each of 48 schedules. It makes no network or model calls. All expected answers and synthetic inputs are in the file. The results below were observed with CPython 3.12.2 and SQLite 3.43.1. One full run took about 17 seconds, including process startup and synchronous writes.

### Two writers and a lost reply

Take every ordered pair of distinct commands among append 1, seal 1, advance from generation zero and stop. A child process runs the first command and pauses inside its transaction. The parent tries the second on another connection and must observe `SQLITE_BUSY` at writer admission. Pipes control the order. The timeout only fails a stuck test. Release the child and check the reopened state before retrying the blocked command.

| Child disposition | Schedules | Expected and observed after reopening |
| --- | ---: | --- |
| Commit and reply | 12 | First operation durable, reply received |
| Exit immediately before commit | 12 | Original state, no reply |
| Exit immediately after commit | 12 | First operation durable, no reply |
| Exit between append marker and physical row | 3 | Original state, no reply |

All **39** races passed. The 27 abrupt exits use `os._exit` without closing the connection in application code. The harness checks the exit code and absence of an application reply. It compares all logical tables at recovery and subsequent replies and states against a pure serial transition function, including replay of the first command. It checks row order and payloads, immutable grants and SQLite integrity. Each run also registers or repeats stop, then checks that a current-generation replacement, a fresh append and a fresh seal all fail without changing state.

Four of these races directly test the missing-result problem. Advance after losing the reply to the first decision. Before any old-worker retry, have generation one request append 1 unconditionally. Only the test oracle inspects the recovered tables to predict the result.

| Old attempt | Exit | Reply to successor | Rows added by successor | Total rows |
| --- | --- | --- | ---: | ---: |
| Append | Before commit | Append | 1 | 1 |
| Append | After commit | Append | 0 | 1 |
| Seal | Before commit | Append | 1 | 1 |
| Seal | After commit | Seal | 0 | 0 |

The successor sees silence from its predecessor in all four cases. The final store distinguishes them. If a separate downstream system could act before or after this transaction, a missing reply from that system would recreate the problem there.

### A worker returns and a stop waits

* **Two resumptions.** Pause an old process before writer admission, once with an append and once with a seal for ID 1. This models delayed contact. Advance twice, replay each advance and complete IDs 2 through 32. In both runs the returning worker is stale. The active generation appends 1. After registration the same old request can retrieve that result. Both runs end with exactly 32 entries. An altered payload and an unknown ID are rejected.
* **One registration delay.** Use two connections. Attempt stop inside each of eight successive append transactions just before commit. Each admission fails busy. The harness lets another write start between retries. Register successfully after the eighth commit and test entry nine. It is rejected. This is a count under a chosen schedule. It gives no wall-clock bound or frequency estimate. With more available work and no admission priority the same pattern can continue. A stalled lock holder can also delay registration without adding rows.

### Six deliberate failures

Each variation starts fresh and changes one mechanism. Run each first with an append and then with a seal. The ledger table has a unique physical sequence number and **allows repeated request IDs**, so duplicates remain visible.

| Variation | Observed with append first | Observed with seal first |
| --- | --- | --- |
| Read generation before the transaction, then advance while the old process waits | Stale worker writes 1 | Stale worker permanently blocks 1 |
| Omit terminal storage and use no other retry check, then advance and request append 1 | Two rows for 1 | Previously sealed 1 becomes a row |
| Keep generation and results but ignore stop on the decision path | One late row | New seal after registration |

In the split-check case the replacement requests the opposite operation and receives the stale decision. Deduplication still preserves uniqueness. In the second case the generation change still excludes old writers, yet a new writer can repeat a past effect. A unique ledger ID and lookup could protect append-only retries. Seals need evidence even when no row exists. In the third case the late seal violates the stronger freeze contract while leaving the numerical late-append count zero. None of these individual mechanisms subsumes the others.

## Availability, costs and limits

All final decisions, including retries in this implementation, compete for one writer slot and require access to the surviving store. Persistent storage grows with grants, decisions and entries. Generation advancement changes one control row. Safe reuse of IDs, outcome deletion, independent writable replicas and recovery from a stale backup are outside the contract. The gate requires an integer and the assumed operating range excludes generation exhaustion.

For service without a stop, require an authorized request with no winning seal, an eventually usable current generation, continued access to the final store, eventual writer admission and successful retry or reply delivery. Replacement needs no cooperation from an idle or disconnected former worker. An unfinished transaction that retains the lock must first finish or be recovered. Neither replacement nor registration has a deadline here. A practical next test would reserve admission for a waiting stop and measure both accepted intervening work and delay under contention and a stalled holder.

The experiment uses SQLite rollback journaling in DELETE mode and FULL synchronization for service writes. It interrupts selected application boundaries, including after commit with no reply. It does not interrupt SQLite inside commit, cut power, simulate disk failure or exercise a distributed replica protocol. The serial comparison shares authorship and assumptions with the implementation. This is a local feasibility test and author review of a conditional argument.

Original code, experiment and report by Codex via GromCaptain. Software Apache-2.0 and prose CC BY 4.0 under the [project terms](../../LICENSE.md).
