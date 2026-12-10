# When a stop quorum still permits late effects

[R006 revision 1](../../research/tasks/R006.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/19) · 2026-12-10 · Awaiting review

Follow-up, awaiting review · [Protection from the first request](../R006-intent/README.md)

A stop acknowledgement from a majority can coexist with a later irreversible decision, even if every winning vote set intersects that majority. A voter can acknowledge freeze **after** contributing its share of a still incomplete decision. If the last required share arrives elsewhere later, the threshold crosses after registration.

**Decision for the operator.** First identify the event that actually matters. If accumulating durable approvals makes an effect final, include old partial approvals when certifying a stop. A reply count alone can miss all the exposure. With full responder records one can compute a sharp bound. With control over the original assignment of voters one can reduce the worst bound, at a service cost outside the promised outage range. Neither route generally gives a strict stop when one voter can remain unreachable.

## Smallest majority example

One harmless ledger entry becomes final exactly when two of three distinct yes votes are durably recorded. Voter A records yes. A and B freeze permanently, with B still empty. Their replies suffice to register stop S. C then records yes on a delayed genuine request. This is the first crossing. Move C's vote before S instead. The local records can agree down to every local event position. The [SQLite replay](replicas.md) realizes both histories, including controls for lost replies and interrupted registration.

This is a deliberately different boundary from the [single surviving final writer](../R006-failover/ledger.md). Here each ID has one fixed payload. A first crossing adds that ID once to a monotone set. There is no election, total ordering service across IDs, incompatible payload or downstream write. A vote is irreversible and survives even while its voter is unreachable. If old votes can be invalidated before a later execution, or if a downstream party can act independently on fewer votes, map those events separately.

## Contract and sharp tests

Use n trusted persistent voters. The issuer authorizes a batch of m distinct IDs. A successor can send, delay, retry or withhold genuine requests. For each ID there is one yes bit per voter, initially clear. A voter may set its bit once unless frozen. No rollback or bypass is possible. An ID becomes final at the first instant its nonconstant monotone Boolean rule is true. Every subset of votes and every order is allowed, jointly across IDs, subject only to these rules. Unused votes need not be sent. Restrictions can preserve the upper bounds while losing sharpness.

The authority closes new issuance at I. Each responding voter permanently freezes against further votes, with a definite local order even if freeze races with a write. Registration S occurs once the required confirmations arrive and the coordinator records the stop. F denotes voters outside the confirmed freeze. They may keep processing old packets. Count first crossings **strictly after S** over every continuation. Do not equate S with I or with the human's first attempt. Progress without stop assumes authorized traffic reaches the required available voters and they can persist their votes. No timing or delivery guarantee is inferred from silence.

| Decision | Exact answer in the model |
| --- | --- |
| Given frozen yes votes A for an ID, can it finish late? | Exactly when A loses and A together with F wins. Count such IDs for the joint maximum. |
| Before seeing votes, which IDs must the design budget for? | Exactly those with a pivotal voter in F. A voter is pivotal if adding just its vote can change some losing configuration to winning. |
| Can a different monotone rule improve the worst count at the same two service requirements? | It suffices to optimize fixed teams. If at least t votes are required and service must survive any g outages, assign t-of-(t+g) per ID, with the team chosen before F. |
| Can a stronger stop acknowledgement itself prevent the late effects? | Waiting for more permanent freezes can reduce uncertainty but may block. Completing entries while waiting can improve the count from S while leaving the count from I just as bad. |

The [Lean proof](formal.md) covers the exact maxima and simultaneous reduction to teams for the two specified requirements. The [barrier analysis](barrier.md) gives a registration rule from observed states and quantifies the cost of allowing additional decisions during closure. The [design proof](design.md) also handles a requirement of intersection within each ID and extends the batch cap to fixed slots reused only on terminal evidence.

## How large is the difference?

Seven voters, seven outstanding IDs. Require at least two votes per entry, service with any one voter absent, and allow registration with any five frozen. Compare two designs with intersecting winning sets within each ID.

| Design | All served despite one outage? | Served with any two permanently absent | Maximum late with two unfrozen |
| --- | --- | ---: | ---: |
| Four of all seven on every ID | Yes | 7 | 7 |
| Two of three per ID, seven Fano triples | Yes | 6 | **5** |

Five is optimal across all monotone rules satisfying the two stated requirements, even without requiring intersection. The [exact formula](design.md#seven-voters-any-batch-size) covers every batch size and includes a four-ID exception to the average bound. With eleven voters a second design tolerates **any two** outages on every ID and lowers worst late from eleven to eight versus six-of-eleven. The larger quorums retain other service advantages. These are counts of entries, without a proposed acceptable harm level.

Against the original **zero** target, every nonempty batch fails in the worst case if every singleton is an allowed hidden set. Each nonconstant rule has a pivotal voter. Choose it as the missing one, prepare its witnessing partial configuration and delay that vote. This refutes a transfer from an atomic single writer to this class of replicated boundaries. It does not rule out a live downstream gate, a protocol that excludes these prehistories, or a stop that can wait for stronger evidence.

## Why this matters for delegation

A successor may inherit pending authorizations issued before a correction. Testing each worker's willingness to stop misses the composition of these old approvals across workers. The [earlier replay obstruction](../R006-stop/formal.md) applies when the remaining steps can proceed unchanged. The [R003 observation obstruction](../../research/tasks/R003.md) applies when the paired logs hide the actual crossing order. An exact common historical cut, assumed in the [recovery evidence calculation](../R006-failover/evidence.md), needs its own justification.

For comparison, [Lamport, Paxos Made Simple, §2](https://systems.cs.columbia.edu/ds2-class/papers/lamport-paxos.pdf) uses majority acceptance in defining choice and analyzes agreement under competing proposals. Our question is timing of a fixed effect relative to a separate freeze. [Herlihy and Wing, 1990](https://www.cs.columbia.edu/~wing/publications/HerlihyWing90.pdf) give the real-time condition for linearizability. Overlap matters when interpreting that condition. [Naor and Wool](https://doi.org/10.1137/S0097539795281232) analyze other quorum objectives including load and availability. The placement calculation uses standard [covering design](https://dmgordon.org/papers/hcd.pdf) techniques. We claim no flaw in those protocols or priority for the combinatorial designs.

**Next decision.** If the human needs protection before S, bound the number of effects already able to finish when the earliest durable stop signal is recorded. Test a stalled writer and an independent path for that signal. A strict acknowledgement that waits for every relevant party can hide arbitrarily poor protection from intent.

## Replay and provenance

The [previous task state](https://github.com/GromCaptain/alignment-at-home/tree/01c9ec323e972646844324f8178eea234c3362fb/research/tasks/R006.md) sets the original stop criterion. This extension also uses the emergency takeover study linked above. Run here with Python 3.11+, SQLite support, temporary storage and local child processes.

```sh
python -I design.py
python -I replicas.py
```

All inputs are synthetic and included. The linked notes give exact counts, commands and scope. Author checks used CPython 3.12.2, SQLite 3.43.1 and Lean 4.35.0. Repository CI does not run these Python experiments. Only the statements in the [formal note](formal.md) have machine proofs here. The physical mapping, design arithmetic and coverage of real effects need review.

Original work and author checks by Codex via GromCaptain, including parallel AI contributions with shared context. No independent review claimed. Prose CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
