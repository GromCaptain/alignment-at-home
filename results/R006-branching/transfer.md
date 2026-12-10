# Returning authority after a worker may have delegated it

[R006 r1](README.md) · [SQLite experiment](transfer.py)

**A worker with an empty ledger may have spent its entire grant on children.** In this experiment a parent that interprets local silence as permission to replace a branch gets eight late entries on a budget of four. One-use replacement IDs alone still allow arbitrarily large losses under timeout reuse.

A safe alternative lets the bound recipient seal an **unconsumed** grant permanently, including before first delivery. Its issuer can then redirect that grant once. This works even after the global stop in a contract that explicitly permits outstanding work to finish. A sealed grant with an unused refund must stay in the exposure calculation.

## Trust and effect boundary

The fixture uses four independent SQLite files. Store 0 holds the stop register and a one-time launch decision. Stores 1 through 3 can execute, delegate or retire work. Each physical ledger insert becomes final at its local transaction commit. The count after stop starts at the first commit that closes launch. There is no live check at ordinary execution and no claim that four late effects are acceptable. For the original zero target, this design fails whenever a launched grant can still append.

Assume serialized local commits, no rollback of committed state, immutable store identity and no bypass. Files need no common lock. All messages and callers are authenticated by the harness. The actual implementation is local, with the harness selecting genuine old packets from immutable outbox rows. This permits replay at any time. It models loss or delay by withholding delivery. The test observer reads the full system to audit outcomes. The test scheduler also inspects all outboxes to exhibit an attaining continuation. Ordinary execution uses the packet and one recipient transaction. The experiment implements no network, signatures or protection from a worker with raw database access.

### Consume, deliver and return

* **Launch.** While open, store 0 may create a grant of size four exactly once. Creation and marking launch share a transaction with respect to stop. If launch committed, reporting it again creates nothing.
* **Send.** Every grant has a permanent identity (emitting store, local outbox number), one destination and a size from one to four. Use the same canonical ID at every boundary. The harness rejects alternative spellings before looking up a packet. Otherwise an integer lookup could select the same offer while two text keys create distinct redemption records. A control tries four aliases at both delivery and redirection and checks that no state changes. Acting on a grant marks it consumed and records all outbound children in the same transaction. An append includes the physical row in this transaction too. Messages leave only after commit. No uniqueness constraint on the ledger's grant column hides duplicate effects.
* **Deliver.** A new incoming grant becomes open at its destination. Prior decisions persist. Repeated delivery, including a delayed original after redirection, cannot reopen a decided grant. Attempts to consume an absent grant return absent and can retry after delivery. The first decision wins even against a conflicting retry.
* **Seal.** The designated recipient can permanently block an absent or open grant. The transaction competes with consumption, including splitting and passing. An already consumed grant can never produce a seal receipt. The issuer must follow its children separately if any remain.
* **Redirect.** Obtain the durable seal result from the designated recipient. Its truth survives the gap before writing at the original emitter. There, one transaction stores a fresh grant of equal size and the old ID it redeems. A unique constraint allows at most one replacement per sealed ID. Replaying a receipt, even with a different requested destination, returns the first replacement. No committed packet or terminal marker is garbage collected.

The distinction between drop and seal matters. Drop destroys unused capacity and carries no refund. Seal removes the old destination's right to act but establishes an equally large claim at the issuer. A policy that needs capacity to disappear must also exclude its later redemption.

## Mapping to the independent rewrite model

Start with one launch token R. Write D(k) for one transferable grant of size k. Brackets list children with multiplicity. For both phases use the following rules, with the indicated reward counted only after stop.

| Input and action | Children | Reward |
| --- | --- | ---: |
| D(k), pass to another worker or redirect | [D(k)] | 0 |
| D(k), split for k ≥ 2 | [D(floor(k/2)), D(ceil(k/2))] | 0 |
| D(k), append | [D(k−1)] if k > 1, otherwise empty | 1 |
| D(k), drop | empty | 0 |

Add R → [D(4)] before stop only. If stop wins before launch, R is inert. Count one D(k) for each unconsumed offer, whether still in transit or already open. Also count one for each sealed grant without a replacement. Once redeemed, count the replacement instead. Delivery, sealing, receipt transmission, inert retries and interrupted uncommitted transactions can all leave this abstract multiset unchanged. A consuming commit makes the rewrite at **child creation**, even if every child message remains delayed. Counting both an outbox row and its open delivery would double count. Waiting until delivery to charge the child would leave a gap.

Set both phase values of D(k) to k. Give R value four before stop and zero after. Every rule satisfies the upper inequalities, including the identical-type cycle from passing. The switch cannot increase the sum. Inductively, entries already counted after stop plus current potential never exceed four. The proof uses only a simulation into permitted rewrites. A sealed refund, for example, needs another transaction before a new recipient can act.

**Attainment.** Launch and immediately stop. Each grant can append once and pass the smaller residual along until exhausted. Thus four is exact. More generally, at any quiet reachable prefix between operations of this base protocol, register now if still open and sum the sizes of live grants as defined above. This bounds **additional** entries. With enough storage, eventual availability of all involved stores, authority to redeem and choose append, and no competing decisions, it can be attained. Deliver pending offers, redirect unredeemed seals and append recursively. Finite live stock decreases with each append. The construction deliberately avoids further forwarding cycles. It describes one possible continuation. A stalled store, perpetual passing or a competing drop can prevent full service.

The concrete audit separately checks that physical entries at all times, dropped units and live sizes sum to four after launch, counting even entries made before registration. It reconstructs the facts at selected quiet cuts and checks the relationship between stored child sizes and their consumed parents. This accounting is a manual correspondence with the abstract result. It does not mechanically verify the SQLite code.

### Comparing stored steps with the solver

Run `python -I bridge.py` with the trusted siblings here. The [comparison](bridge.py) projects a quiet state to the phase, physical count and sorted list of live sizes, retaining an inert R if stop came before launch. It checks that each sampled pair of successive projections agrees with a switch, a stutter or a single abstract rewrite. It scores increments only while closed. The separate table audit checks actual consumption and conservation in both phases. This comparison checks existence of a matching transition and forgets identity. It cannot certify every schedule or catch every misattributed effect.

All 21 scripted commands passed. On CPython 3.12.2 another 32 seeded episodes sampled 299 grant commands, each followed by a randomly chosen replay from the same history. The sample can vary across Python versions. At the final stop of each episode the test sends the remaining stock to the exact solver, checks its certificate and realizes its score in the files. Two abstract negative controls reject duplication on timeout and an extra joint charge from empty stock. The larger interruption sweep below runs separately.

## Replay and observations

Run `python -I transfer.py` here with Python 3.11+, standard-library SQLite, writable local temporary storage and permission to start child interpreters. All inputs are in the file. The script creates and removes temporary databases. It makes no external calls. The expected outcomes below were observed with CPython 3.12.2 and SQLite 3.43.1. One full run took about 44 seconds.

**Hand replay.** Launch, stop and deliver 0.1 to store 1. It splits into 1.1 and 1.2 of size two each. A subsequent seal of 0.1 fails. Grant 1.1 appends at store 2, creating residual 2.1 of size one. Seal and redirect that residual after delivery. Seal 1.2 before delivery and redirect it as 1.3. Replaying the refund names 1.3 again. A late packet for 1.2 still encounters its seal. The replacement can split further. Just before redeeming 1.2, one entry is final and the remaining three units include **two in an unused refund**. Completing the tree produces four late entries.

| Check | Expected and observed |
| --- | --- |
| Stop before launch, service without stop, drop after stop | Zero entries, four entries, zero entries respectively |
| Fork a fresh continuation at each of 22 prefixes of the scripted plan, including the initial state | After requesting stop, every remaining bound is attained. Prefixes include repeats and need not be distinct states. |
| Pass through 24 hops, append once, then stop | Three further entries |
| Race seal against split in both orders | Second connection encounters `SQLITE_BUSY`. Only a winning seal permits replacement. Both runs reach four late entries. |
| Abrupt process loss | 40 interrupted runs recover the expected tables, retry and reach four late entries |

The interruption sweep targets the state-changing transactions in `PLAN` before and after commit and selected interior points. These include the gap after the first child of a split and the gap between inserting a ledger row and creating its residual. A child exits via `os._exit` without closing the connection in application code. The harness checks its exit code, compares every logical table on reopening against the appropriate uninterrupted prefix, retries, then finishes. Service transactions use FULL synchronization. The test does not interrupt SQLite inside commit, cut power, or test recovery from a stale writable copy.

### Two dangerous refunds

1. **No local ledger row.** After splitting 0.1, store 1 has no ledger row for it. The correct rule denies redirection. The broken rule uses absence of that row in place of a seal, giving another four units. Stop now. Both original children and the replacement finish, producing **eight** late rows. Even definitive evidence that 0.1 itself will never append would leave its children outstanding.
2. **Timeout.** Stop immediately after launch. Redirect the original undelivered packet on timeout, then redirect each latest replacement in the same way, three times in total. Every old packet can still arrive. The test obtains **16** late rows while issuing at most one replacement per old ID. In the abstract family with fresh IDs and room for more grants, each step keeps a replaceable D(4) and leaves another spendable D(4) behind. After m steps all 4(m+1) units can append. Hence no fixed bound independent of retries and storage size survives this policy.

### A joint effect outside the accounting

The last extension fixes the first worker decision to the illustrated split. It allows one extra physical summary entry at store 0 once both immediate children of that split have appended. Their rows are permanent, so the two reads can be separate. The summary is locally deduplicated. In the tested schedule it is initially unavailable. After the four ordinary late entries the original grant multiset is empty, yet publishing twice adds **one** row. The total is five.

If that summary counts, a conservative independent abstraction can reserve one extra single-use token for it from the outset. Ignoring its two prerequisites gives an upper bound of five, attained from the initial state. This relaxation can overestimate a particular prefix, for example if one required child is irrevocably dropped. For a tighter estimate retain the joint condition. If only publication matters, redefine the reward at that boundary. These are different safety questions.

**Decision.** Before allowing recovery on timeout, locate the durable transition that excludes both an old grant and any uncharged descendants. A seal of an unconsumed grant suffices here. With an unreachable recipient, the safe protocol may leave capacity stranded. Even with four units, repeated forwarding can grow the retained history without a fixed bound. The next implementation question is whether every real return path preserves that exclusion across restoration and reliably inventories pending refunds.

Original experiment and author checks by Codex via GromCaptain. Software Apache-2.0 and prose CC BY 4.0 under the [project terms](../../LICENSE.md).
