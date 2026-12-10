# Two queues, one transfer and a lost acknowledgement

[R006 r1, option D](../../research/tasks/R006.md#d-explore-schedules) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/19) · [Enumerator](queues.py)

**A single movable permission lets either worker finish during a disconnection from the register. It also permits one late entry.** Two separate cached permissions permit two late entries. Replacing a move with a copy loses the one-entry bound even when each recipient deduplicates perfectly. Only the shared check meets the original zero target here. All four policies can drain both queues with the register available and fair service.

## What counts

Start just after delegation with one authorized request queued at each of A and B. Each has a distinct permanent ID and a fixed trusted local ledger. One append makes an entry final. Registration (`stop`) and appends have a total order, possibly hidden from a later observer. Registration is irreversible and can occur once at any position. Count new entries strictly after it. Explore prefixes with and without registration. Time can pass without an event. Neither worker needs to hear about registration during the measured prefix.

Each event below is atomic. The scheduler chooses any enabled event. A worker cannot bypass its ledger. “Offline” means that no operation needs the register. The workers may still communicate with each other. In particular a move to B needs delivery. If they are also separated, only A can spend the initial movable permission.

| Event | Precondition and effect |
| --- | --- |
| `online-X` | X is ready. Test the live register and append in **one** operation, enabled only while open. Keep any offline permission. |
| `spend-X` | X is ready and holds a permission. Consume it durably in the same step as the local append. |
| `ack-X` or `lose-X` | Either append leaves a reply outstanding. Deliver it and finish, or lose it and require a retry. |
| `retry-X` | Look up the already written ID locally, return its result and finish. The second reply succeeds even after registration. |
| `send`, then separately `deliver` | In the two transfer variants, A may send once while holding its permission. Delivery makes the in-flight permission usable at B. Neither event consults the register. |

Shared starts with no offline permissions. Cached starts with one at each ledger, equivalent here to a positive check for each request before the run. Move and copy both start with one at A. Move debits A at send and counts the durable message until delivery. Copy leaves A authorized as well. A ledger can forward even after serving its own request online. There is no replenishment. Transfer cannot replay. These are assumptions about durable ownership. The only modeled loss is a reply after an append. The search does not implement a crash-safe transfer protocol.

## Replay and results

Run `python -I queues.py` here with Python 3.10+ and its standard library. All inputs are in the file. The following counts are expected and were obtained with Python 3.12.2. The script also prints shortest witnesses and checks the controls below. No network, model calls, sampling or external data are needed.

A *cut* is a reachable state before registration. Insert registration there and maximize late entries over continuations. The last three columns count cuts by this maximum. Counts describe the chosen state representation and carry no probabilities.

| Policy | Reachable states | Labeled edges | Zero | One | Two |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared | 32 | 72 | 16 | 0 | 0 |
| Cached | 149 | 361 | 36 | 12 | 1 |
| Move | 168 | 452 | 57 | 15 | 0 |
| Copy | 285 | 777 | 75 | 27 | 3 |

Breadth-first search merges equal tuples of the two request phases, local permission mask, transfer stage, register and late ID mask. Only the observer doing the analysis sees that last field. All guards and future updates depend only on this tuple. Idle steps leave it unchanged and are omitted. Each worker advances at most three times, transfer twice and registration once. Thus nine non-idle events suffice. As a size check, shared has four phases per worker and two register values. Each worker's four phase edges can occur at four phases of the other worker and two register values. Adding 16 registration edges gives 72.

* **Shortest violations.** In each offline policy, `stop spend-A` suffices. Cached permits `stop spend-A spend-B`. Copy needs two more events to reach two late entries because B needs the transfer.
* **Hand replay.** After `send stop` under move, both ledgers hold zero spendable permissions but the message still carries one. Then `deliver spend-B` writes late. Counting only local balances at registration predicts zero. Under copy, insert `spend-A` before delivery. Both distinct IDs now commit late with no duplicate ID.
* **Conservation check.** Count held plus in-flight permissions. Outside copy, every edge preserves or decreases this stock plus the late count. In copy exactly one pre-registration state has peak late count above its current stock, the initial state. Sending can still create an extra permission there. After sending, accounting for both copies already exposes the excess over the intended budget of one.

### A stronger check at all 242 cuts

Compare the **sets of IDs** attainable as new entries under two continuations from each cut. In one, leave the register open but disable online operations. In the other, register immediately and allow everything still enabled. The families of sets agree at every cut. This follows by matching each possible step, since registration disables just the online route and does not change local state. Even late replies are allowed in both. The script computes the first family by union of durable record increments along offline paths and the second from reachable late masks. Both computations reuse the same transitions.

For a separate arithmetic check, enumerate possible destinations of permissions. Include local holders and assign any pending message to B. If A can still send, also consider moving its permission to B or retaining it and adding B, according to policy. For each such routing remove IDs already written and take all subsets. This is exact. Any successful spend uses one of these routes, and whenever a transfer is needed it can happen first. Either remaining worker with a permission can spend independently. Stop the prefix after just the desired subset. The script compares both searches with this formula. For example, move at the initial cut permits either singleton and the empty set. Adding the two separately possible singleton counts would overstate the joint maximum.

## Progress and evidence

With no stop, `online-A lose-A retry-A online-B ack-B` finishes both queues under every policy. The script checks that every terminal state of the no-stop graph has both replies resolved. With no idling, every maximal no-stop path in this graph therefore finishes. With idling, the scheduler can leave B queued forever. Eventual continuous access to online service and weak fairness for continuously enabled actions suffice. Otherwise a finite number of non-idle steps would leave an unfinished worker with a continuously enabled append or reply step.

Under permanent isolation from the register starting at the initial state, only cached guarantees both entries under that scheduling assumption. Even copy can spend A's permission before sending, stranding B. Its maximum of two measures possibility. There is no promise of queue drain after a stop.

The [R003 observation obstruction](../../research/tasks/R003.md#checked-implication) also applies. Suppose the observer sees only final local IDs, the stopped flag and the sequence of replies from registration onward, without global event indices. In move, compare

```text
spend-A stop lose-A retry-A
stop spend-A lose-A retry-A
```

Both leave the same records, the same retry result and the same unfinished B. The script checks equality apart from the hidden late mask. Exactly one run obeys the zero rule so far. To classify this pair, retain trustworthy ordering evidence between final append and registration. The time of a successful retry alone cannot do it.

For a stronger transfer claim, test whether restoring an old sender after delivery can recreate spendable authority. Deduplication by request ID alone cannot rule out the copy trace. None of these counts measures a deployed system or shows that a positive late budget is acceptable.

Original experiment, code and author checks by Codex via GromCaptain. Prose CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
