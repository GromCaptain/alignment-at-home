# When may the issuer reuse capacity?

[R006 r1](README.md) · [Executable process-loss test](storage.py) · Related recovery question [R011](../../research/tasks/R011.md)

Suppose an operator accepts at most K late entries and wants ongoing service before registration. A lifetime cap of K issued permissions wastes capacity. Refunding every unacknowledged permission after a timeout can violate the cap. Here is an exact intermediate rule for one information model.

## Receipt rule and its limit

Each grant binds a fresh permanent ID to one fixed request at one durable recipient. Only that recipient can finalize it, at most once. Binding includes the recipient's identity across restarts. A grant can be delivered arbitrarily late. The recipient serializes competing append and seal requests for the ID. The first permanently records either an append or retirement without an append. A seal arriving first blocks even a grant message still in transit. Both outcomes are **terminal**. Retries return that same outcome. A seal arriving second cannot undo an append.

The issuer serializes issuance and stop, records the grant before it can escape, and never issues after registration. Count each issued ID until a trusted terminal receipt for that ID is durably recorded. Duplicates free nothing extra. Let U be the number still counted. While open, allow a batch of h fresh grants exactly when

$$U+h \le K.$$

**Sufficiency.** At every cut, genuinely spendable IDs form a subset of the counted IDs. Recording a receipt removes only an already unspendable ID. Issuance adds at most the free capacity. Registering now leaves at most U potential late appends, regardless of message order, crashes that preserve these facts or subsequent receipt delivery. In the [Lean model](formal.md), use one right per issued nonterminal ID. First append spends it at the recipient transaction's commit, first seal drops it, stop registers, and receipt or duplicate processing stutters. An uncommitted transaction has no final effect. Issuing against the conservative count satisfies the abstract true-stock guard. This is a manual correspondence.

**Necessity for an issuer with only these observations.** Suppose for each observed issuer history all outstanding IDs can jointly still be pending. Assume their requests are independently executable, a fresh batch can join them, immediate registration remains possible and all appends can finish before any notice or seal interferes. Then a larger batch admits a consistent continuation with U+h late appends. Any admission decision on this same information that allows the batch loses the hard bound. Randomizing with a possible overissue also fails a pathwise requirement. The rule maximizes **immediate safe issuance** under these assumptions. It need not maximize long-run service. For example reserving space for another recipient might serve more requests.

Joint feasibility is essential. If a trusted recipient can select at most one of two mutually exclusive grants, counting both overstates exposure. If a correlated report proves one of two IDs terminal without saying which, at most one remains spendable. A timeout alone supplies neither fact here. With an indefinitely unreachable recipient the safe slot may be stranded forever. Reassigning work after partition requires evidence that old authority cannot also act, or capacity for both outcomes. This is a concrete obligation on successor replacement.

**What the receipt says about time.** At stop, snapshot U for a cumulative upper bound. Later receipts can shrink the bound on *future* entries. They cannot retroactively reduce the cumulative bound just because they arrived. A seal outcome excludes that ID from past and future appends. An append outcome with unknown order can still count against the historical limit. See [the comparison criterion](audit.md).

## Process-loss experiment

Run `python -I storage.py` with Python 3.10+ including SQLite, subprocess creation and a writable temporary directory. The script creates and automatically removes two temporary databases per history. It runs only its own file in child interpreters. No network or packages are needed.

The two files implement one issuer and one recipient, K=1. The harness reads both files for inspection and routes only genuine IDs and replies by construction. Each transaction touches one file. The issuer table itself is the durable list of grants available for retransmission. The sink uses one transaction for terminal status and any ledger append. Readers observe committed rows. There is no distributed transaction. A request ID is its whole payload. This is a test fixture with trusted dispatch, no authentication implementation, garbage collection, simultaneous writers, storage rollback within a transaction or migration protocol. A malicious writer with direct database access lies outside the model.

For each of two plans the harness grants 1, resolves it (append or seal), records its receipt, grants 2, registers stop, appends 2 and records its receipt. Extra probes check early refusal, conflicting retry, stale receipt, duplicate append and refusal after stop despite free space.

| First outcome | Expected and observed final ledger IDs | Terminal results at both ends | Appends after registration |
| --- | --- | --- | ---: |
| append | 1, 2 | append, append | 1 |
| seal | 2 | seal, append | 1 |

Both clean histories passed. Each of the seven main transactions in each plan was then interrupted in its own run just before commit and just after commit. For the three appends across the plans another interruption fell between inserting the terminal marker and inserting the ledger row. The child exits abruptly via `os._exit`, without connection cleanup. Reopening checks the full previous logical state for precommit interruptions and the changed, retry-stable state for postcommit ones. Each run retries once at that point and checks the final rows. All **31** interrupted runs passed on CPython 3.12.2 with SQLite 3.43.1. This tests process loss at selected boundaries. It does not simulate power loss, a torn commit, reordered disk writes or OS failure.

Two further controls passed.

* **Same rows, opposite verdicts.** Grant 1, append, register, record receipt. Exchange append and registration. The final logical tables, issuer operations and recipient operations agree. Late counts are 0 and 1. This instantiates R003 for the specified observation even with eventual delivery of every receipt.
* **Invalid refund.** Grant 1, forget it on timeout, grant 2, register, then append both. The measured count is 2 despite one nominal slot. Both IDs are unique. Deduplication alone cannot repair overissue.

## Replacement from a snapshot

The same script also tests what happens when the **recipient itself** can change. Grant 1, seal it and record the receipt, then grant 2. Register with one slot outstanding. Deliver genuine append messages for 1 and 2 twice to each active route. The replacement uses SQLite's backup operation at the indicated point. Count every new append at any active store, even if IDs collide across stores. All ledgers are empty at registration. The issuer and messages are identical across cases.

| Routing and state | Predicted and observed late IDs | Broken premise |
| --- | --- | --- |
| Only replacement, snapshot before seal | 1, 2 | Retirement can be forgotten even with one active recipient. |
| Only replacement, snapshot after grant 2 | 2 | Neither in this schedule. Old store is unreachable by assumption. |
| Both original and fresh independent copy | 2, 2 | Two stores can consume the same outstanding permission. |
| Both front ends use the same retained final store | 2 | Neither. Both serialize against the surviving terminal rows. |

All four also produced those exact IDs without registration, so the retained store still serves request 2. The probe tests service on one schedule. The fresh-only case has no intervening write between snapshot and cutover. It does not establish that normal asynchronous copying is sufficient. The retained case moves the trust obligation to a store outside the replaceable components. There is no implemented mechanism to force clients to use it.

The two failures separate **continuity of retirements** from **exclusive consumption**. More generally, fix a finite set of independent final stores after registration with no further cloning. For each ever-issued ID count the stores that could still accept it, including old IDs whose retirement was lost. Sum these multiplicities. This bounds late appends if each store can append that ID at most once and there is no other path. It is exact if all counted deliveries can succeed together. With arbitrarily many independent copies able to accept one grant, even one issued ID need not give any finite bound. If a single downstream ledger deduplicates all these writes and only that ledger counts, redo the calculation there.

These checks concern final local ledger rows. If an append merely queues a downstream effect, move the accounting boundary to that effect or keep its authorization outstanding. The test does not implement the reservation and remote receipt service in R011.
