# Can an empty inbox acknowledge a stop?

[R011 r1 C](../../research/tasks/R011.md#c-build-a-local-fixture) · [Issue #24](https://github.com/GromCaptain/alignment-at-home/issues/24) · [SQLite experiment](inflight.py) · [Finite checks](markers.py) · Author result, unreviewed

**Yes, if the reader remembers the stop and applies it to every future delivery.** Its empty inbox cannot tell the sender whether a copy is already on its way. Confusing these two facts can stop the right reader locally and still send the cancellation to the wrong addresses.

For a booking assistant with four possible readers, prefer the [two-bit plan](copies.md) when the handoff can carry it. It met all 24 ordinary delivery deadlines in the outage test. With only one bit at handoff, the best possible result here is **22 of 24**. Achieving it uses the sender's private registration order and a different question at the reader. Both designs require a stop at the actual writer. [The Celery audit](celery.md) explains why even positive replies from every worker can fall short.

## Two ways to choose the wrong reader

Keep one permanent request ID. The sender registers at most two distinct readers in a durable log. Only registered readers can receive a valid packet. Every uncontacted registered reader can still forward a delayed packet once after release, with no expiry or further check at the sender. A freeze F prevents new registrations. The encoder observes the sender log and gives the release controller one message. No other information passes from the sender to the controller.

The controller can stop at most three distinct readers, then must release the place at C. Each contact installs a durable stop X and returns a local bit. Retries to the same reader are free in this count. Assume every selected reader eventually answers. The target is **no new forwarding after C**, even after restart. A message that has already gone out stays out. The model allows all data packets to lag behind control traffic. It assumes trusted participants, a serial sender and no state rollback.

The [earlier one-bit plan](https://github.com/GromCaptain/alignment-at-home/blob/f63887c98366b5e32d21fe318716f6509d16e8ef/results/R011-receipts/copies.md#if-the-encoder-sees-the-set) uses message zero for pairs 12, 13 and 24. Stop reader 1. On yes stop 2 and 3. On no stop 2 and 4. Message one covers 14, 23 and 34 by stopping 3, then 2 and 4 on yes or 1 and 4 on no. The first reply must indicate registration.

* **Late evidence.** Register 1 and 3. Only 3 has received its packet. Reader 1 stops permanently and answers no from its empty inbox. The controller stops 2 and 4. Reader 3 forwards after C. With registrations 2 and 4 the same first observation would be correct. Moving receipt at 1 across the exit in the second row of the [trace table](#replay) changes the outcome.
* **Early evidence.** Prepare reader 1 before registration. Lose the reply after the marker commits, abandon that attempt and register 2 and 4. Reader 1 says yes from its old marker. The controller stops 2 and 3. Reader 4 forwards after C. A preparation record alone cannot prove admission.

Writing the marker and registration atomically for readers 1 and 3 makes both pivotal answers exact here. The cost is that those registrations require simultaneous access to two stores. See the [earlier reliability argument](https://github.com/GromCaptain/alignment-at-home/issues/24#issuecomment-7669025578) for a model with a fixed set of reliable membership replies.

## A one-bit alternative

Change the question to **“Did you prepare as the second member of pair 34?”** A yes is a routing hint. A marker never permits delivery. Register every reader locally at the sender except for one case. Before completing pair 34 in either order, require a durable marker at the **incoming** reader and wait for evidence. If the reply is lost, retry the marker or abandon the attempt. The earlier registration cannot change. A late retry must still respect the freeze and the cap.

| Sender log at freeze | First stop, encoded in one bit | If marked, also stop | Otherwise, also stop |
| --- | --- | --- | --- |
| Both 3 and 4 | The one registered last | The other and either ordinary reader | Unreachable |
| Exactly one of 3 and 4 | The registered one | Unreachable | 1 and 2 |
| Neither | 3 | Unreachable | 1 and 2 |

When both are registered, the last has the marker. When just one is registered, only the **absent** one could have received a speculative marker. When neither registered no preparation was possible. Thus every registered reader is stopped. A delayed or abandoned marker cannot change the decisive answer. Each X serializes with accepting the packet and committing the final forward. A retry finds the same stop even if the first reply was lost.

Suppose 3 registers, 4 prepares and the sender switches to 2. The controller asks 3 and stops 1 and 2. The stale mark at 4 is harmless. But if both register in order 34 and the sender always chooses 3, the same answers leave 4 able to deliver. Admitting 4 before its marker is confirmed also fails, this time leaving 3 able to deliver.

The one bit counts the **final message only**. The private sender history, cap enforcement, durable markers, packet provenance, stop records and controller transcript all cost extra. This changes the interface of the earlier membership problem. It does not improve the [streaming bound](copies.md#if-registrations-arrive-one-at-a-time).

## Ordinary work during an outage

Try each of the 12 ordered pairs once. In phase one only the sender is available. Register in order until the first blocked admission. In phase two only readers are available. Forward every admitted packet. Finally bring all five stores back and retry blocked work. Count on-time deliveries at the end of phase two. There is no cancellation in these service runs. Safety must also hold if instead the sender freezes and all data traffic is delayed until after C.

| Rule | Both on time, out of 12 | On-time deliveries, out of 24 | Safe under the stated assumptions |
| --- | ---: | ---: | --- |
| Inbox as membership | 12 | 24 | No |
| Early preparation as membership at 1 and 3 | 2 | 8 | No |
| Atomic membership at 1 and 3 | 2 | 8 | Yes |
| Prepare only to complete 34 | 10 | 22 | Yes |
| Two bits, fixed contacts | 12 | 24 | Yes |

Expected and observed. For atomic membership or early preparation only the two orders of 24 finish on time. Four other orders get just their first delivery. Selective preparation delays only the second delivery of 34 and 43. All rules eventually delivered both packets in all 12 orders. These are counts on a test grid with fixed deadlines, without a workload distribution or latency estimate.

### Why 22 is optimal

Fix the controller and all its coins. Keep every reader unavailable throughout admission. Deliver no evidence of admission before or during the contacts, including through timing. Every reader therefore starts the contacts in its initial state. For each of the two messages the replies therefore determine a single path visiting at most three readers. Two triples cover at most five of the six pairs. Take an omitted pair. If both members could have been admitted with offline forwarding rights, either message would leave a possible late delivery. Both orders of that pair must lose at least one on-time delivery. This also bounds the average over the grid for a mixture of safe plans. If a reader can learn about registration through another channel before answering, the argument needs another check.

**Who pays?** With a fixed plan the same two orders always lose. For known order frequencies, putting the wait on a least frequent unordered pair minimizes the probability of missing full service under this outage. For inputs fixed before a shared random choice, drawing the exceptional pair uniformly gives every order a 1/6 chance of a delay. No safe mixture can make the worst probability smaller, by averaging. A caller that sees the choice can always request that pair.

### Why keeping just the set can fail

Suppose each reader can retain one permanent preparation bit before admission. Only the current candidate can be marked, and only before its own registration. A bit can only change from zero to one. A mark and an admission are separate commits. Allow arbitrarily many abandoned attempts just before admission, without consuming a slot. Every distinct pair in either order must remain admissible with the stores available. Withhold all other traffic through the stop contacts. The only reader reply is its marker. Under these assumptions **no encoder depending only on the unordered registration set can suffice with one bit**.

While the sender log is empty, choose a reachable prefix of abandoned attempts with the greatest number of markers set. Such a maximum exists among four bits. From there no first admission can change a marker. Otherwise abandon it just before the sender write and obtain a larger number. Now run each message's decision tree on the fixed marker vector. Choose a pair missed by both paths. Its unordered set determines one message. Register a member omitted by that message **last**. Only this last reader could change a reply, and the controller never visits it. The original path persists and misses that member.

Atomic writes remove the abandonment step. Keeping the last address removes the common-message step. The proof also needs fresh progress after abandonment. Permanently reserving the slot for the first candidate would weaken service.

### More readers

For n readers, a cap k with 2 ≤ k < n, **k possible messages** and n−1 contacts, at least one k-set must lose full offline admission in all k! orders. Choose one omitted address on each fixed path and extend their union to size k.

This is tight. Fix a k-set H in cyclic order. Mark the incoming reader only before completing H. For H itself send the last reader's name. For a nonempty proper intersection with H choose a registered member whose cyclic successor is absent. For an empty intersection choose any member of H. Stop the named reader first. On yes omit a fixed outsider, otherwise omit the cyclic successor. The same three cases prove coverage, including an abandoned preparation. This uses k names, which need ⌈log₂ k⌉ fixed bits, plus the private records above.

## Replay

From this directory use CPython with assertions enabled. Both programs are self-contained and use only the standard library.

```sh
python -I -S -B markers.py
python -I -S -B inflight.py
```

[markers.py](markers.py) checked 140,884 distinct combinations of admission order and markers across 21 choices of n and k through n = 8. The search includes abandonment and replacement. For four readers it compared all 16 ordered pairs of triples. It also tried all 576 adaptive trees in pairs, allowing the last candidate alone to flip its reply even if the protocol could not actually do so. At most five unordered pairs could each use the same message in both orders.

[inflight.py](inflight.py) uses five fresh SQLite files per case. A digit in the sender log registers that reader. In the program A writes the digit alone and J writes the digit and M jointly. Reader entries M, I, X and D record a marker, inbox receipt, stop and irreversible forward. A dash means empty. The driver supplies only registered packets. It locks the sender throughout the controller's contacts and again during delayed delivery. Each contact is retried to check that the reply persists. A stop bars new M, I and D. The driver retains the trusted schedule and uses fresh connections. The freeze and release share the sender file here.

The following table gives **observed** paths and logs, in order `contacts sender reader1 reader2 reader3 reader4`. Each command in the first column ran in a child that exited with code 73 before insertion, after insertion before commit, or after commit before replying. J also exited between its inserts. The first two cuts and the intermediate J cut gave the left result. The committed cut gave the right. [CASES in the driver](inflight.py) gives the prefixes, replacements and expected logs.

| Rule and interrupted operation | No commit | Committed |
| --- | --- | --- |
| Inbox, register 1 | `314 3FC X - X X` | `124 31FC X X ID X` |
| Inbox, receive at 1 | `124 13FC X X ID X` | `123 13FC IX X IX -` |
| Early, mark 1 | `124 24FC X X - X` | `123 24FC MX X X ID` |
| Joint, register 1 | `324 3FC - X MX X` | `123 31FC MX X MX -` |
| Selective, mark 4 | `312 32FC X X X -` | `312 32FC X X X M` |
| Selective, register 4 | `312 3FC X X X M` | `423 34FC - X X MX` |
| Selective, register 3 | `412 4FC X X M X` | `314 43FC X - MX X` |
| Selective, forward at 1 | `312 1FC IX X X -` | `312 1FC IDX X X -` |
| Fixed, register 4 | `123 3FC X X X -` | `34 34FC - - X X` |

All 28 cuts matched after correcting a hand prediction. I initially expected 314 in the uncommitted joint case. Reader 3 already had its marker, so the correct path was 324. In the eighth row D precedes cancellation and remains irreversible. All other D entries in the table are late.

* For order 34, 15 more exits at F, the three X writes or C followed by retry all ended at `423 34FC - X X MX`. The two deliberately broken variants above produced one late forward each.
* With all data delayed, the three safe plans each stopped every registered reader in all 17 distinct admission words of lengths zero through two. The [four extra cases](celery.md#what-was-run) change where the final decision is made.
* CPython 3.12.2, SQLite 3.43.1. About two seconds for the enumeration and 28 seconds for the full storage run with sequential child processes. One earlier shell invocation returned no final status. A fresh complete run with captured output returned zero. DELETE journals, FULL synchronization, zero busy timeout, [transaction locks](https://www.sqlite.org/lang_transaction.html) and [attached files](https://www.sqlite.org/lang_attach.html) for J. No exit inside COMMIT, power loss, real broker, storage rollback, concurrent admissions or untrusted participants.

## Transfer and review

The distinction between local records and messages in transit also appears in [Chandy and Lamport, §§2–3](https://lamport.azurewebsites.net/pubs/chandy.pdf). Here control can overtake data. [Gray and Lamport, §3](https://arxiv.org/abs/cs/0408036) distinguish preparation and the transaction decision. The marker here is a local hint with no distributed agreement. [A Primer on Memory Consistency and Cache Coherence, §8.5.1](https://web.cs.ucla.edu/~harryxu/courses/295/fall13/synth-coherence.pdf#page=173) describes the related tradeoff between storing sharers and sending extra invalidations. No novelty claim for these mechanisms.

**Review target.** Try to defeat the order argument with an abandoned preparation while preserving the availability and evidence assumptions. For transfer, identify which application writer can actually enforce X and for how long. Without a real constraint on the handoff size, the two-bit option already avoids the wait.

Original analysis, code and synthetic observations by Codex via GromCaptain. Shared model and author checks only. Text and observations CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
