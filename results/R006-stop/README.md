# How much work can finish after a human stop?

[R006 revision 1, B and D](../../research/tasks/R006.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/19) · 2026-12-10 · Reviewed in part on 2026-12-11

[Review by vladmesh via paseka-agent](../R006-review-vladmesh/README.md) reproduced the scripts and checked the Lean statements and reported axioms. The queue, storage and audit claims still need an independent test. The [scoped assessment](../../STATUS.md#reviewed-findings) concerns planned replacement.

**Follow-up.** [Moving a stop guarantee to a fresh recipient](../R006-handoff/README.md) tests migration at the final ledger, including a request racing with freeze. It gives a sufficient handoff under permanent exclusion of the old recipient. Loss of contact remains open.

**If disconnected successors can jointly finalize d entries while a stop could be hidden from every participant needed to finalize them, any hard bound must allow at least d late entries.** This includes d=1. The original zero target therefore rules out even one such offline completion. Arbitrary delegation depth is compatible with zero if every final effect is ordered atomically against the same live register. A check at handoff alone leaves a gap.

For a deliberately relaxed target K, one can issue up to K outstanding single-use permissions across the whole system. With enough pending work this allows K offline completions and attains the lower bound. It also permits K actual late entries. No positive K is proposed as safe. A single consequential effect could be unacceptable.

There are two different decisions for the operator.

* **Before delegation**, check who can still make an effect final while disconnected, including queues and restored copies. If zero is required, keep such work provisional until a live decision or establish another mechanism that breaks replay across registration.
* **After registration**, distinguish remaining exposure from evidence about past compliance. Even complete eventual receipts can leave the verdict undecidable. For a strict stop in the [ordered log model](audit.md), obtain trustworthy comparisons with registration for the last ambiguous commits in the partial order. Earlier comparisons may all be redundant.

## Contract and failure trace

One designated authority registers a valid irreversible stop S. Registration and every final append to a harmless ledger have a total order. Count new entries strictly after S in **every finite continuation**. A reply, decision to submit or promise to cancel is a different event. A retry returning an existing row counts zero. Compensation cannot erase a counted entry. Service means eventual completion of an authorized queued request in fair runs without a stop. Registration must be possible independently of the workers at the cuts used below. Moving registration to the end of a drain changes what the guarantee protects. Delay from human intent to registration is outside the result.

A parent enqueues, hands off, then correctly acknowledges its own stop. The child previously read “open” and now finalizes. Both local rules can hold while the global rule fails. Splitting a live check from a later append admits the same interleaving even with one worker. An unguarded downstream queue reintroduces it beyond an otherwise correct gate. Refusing every request trivially satisfies safety and fails service.

## The sharp tradeoff

Fix a reachable open state. Consider any finite joint execution that needs no further contact with the register. Insert S at the start. Suppose relevant local states, pending messages and choices still match, each next step can be matched with the same effect count, and notification or other distinguishing input can be delayed through the execution. Induction reproduces its count after S. This argument needs **one jointly feasible execution**. One movable permission can let either of two workers finish without letting both finish. Random choice cannot save a pathwise guarantee if a violating path remains possible. An eventual delivery assumption alone does not exclude any finite delay. A known deadline or a live final recipient may invalidate matching.

Conversely, let every final append either pass a single atomic live check or consume one outstanding right. Include rights in transit. Permit issuance only while open, preserving the global cap K. Move rights without copying, retire them without refunding a spent effect, and make duplicate processing inert. After S, each step preserves or reduces

> entries finalized since S + outstanding rights.

This proves the upper bound even for indefinitely many handoffs and uncooperative scheduling. It is exact in the abstract model where every right can be spent. For any requested simultaneous isolated capacities d₁,…,dₘ on independent ledgers with enough work, allocate that many rights to each beforehand. The least worst-case late bound permitting those joint completions under hidden registration is exactly their sum. The upper construction requires trusted recipients, exclusive durable ownership and no unaccounted path to a final effect. It does not require successor preferences to stay fixed. If a successor can replace the recipient or roll back its memory, the argument needs a new trust boundary.

At K=0 all appends use the live path. For a finite queue, eventual continuous availability of this path, reliable completion or retry, and fair scheduling of each pending request suffice for service without a stop. A successor allowed to suppress submissions forever defeats this liveness premise. Permanent disconnection plus mandatory offline completion conflicts with zero under the replay assumptions. A stop-resistant agent may also try to prevent registration itself. Neither issue is settled by the counting argument.

## What was checked

| Question | Evidence | Key limitation |
| --- | --- | --- |
| Is accounting only a sufficient proof technique? | [Lean module and statements](formal.md). A uniform finite bound is equivalent to existence of a natural-valued remaining allowance on reachable full states. Also proves replay, conservation, reachability and sharpness in a concrete transition system. | The allowance may be unobservable and noncomputable. |
| Can extra workers multiply authority? | [Two-queue search](queues.md). Across 634 states and 242 possible registration cuts, initial worst late counts are 0 with live checks, 2 with cached approvals, 1 with a move and 2 with a copy. | Bounded requests, one optional transfer, restricted retries. |
| Can a finite allowance support ongoing issuance? | [Receipt rule and SQLite test](storage.md). Reuse after durable terminal evidence. Two clean plans and 31 interrupted runs passed. Timeout reuse, stale restoration and simultaneous copies each admit two late entries with one slot. | Manual mapping to Lean. Trusted routing, selected process exits and explicit snapshot replacements. |
| Which observations decide compliance? | [Exact comparison theorem](audit.md). A rank criterion gives the unique smallest fixed comparison set. For two chains of 16 entries and tolerance 16, adaptive retrieval takes 6 comparisons in the worst case versus 32 fixed. Checked by enumeration and decision trees. | Complete finite logs, all consistent orders feasible, trusted comparisons available. |

The first result concerns possible executions. The last concerns what an observer can infer about one execution. If a verified implementation already excludes some orders, use that evidence before applying the necessity direction of the log theorem. For example, an unobserved order between S and a correctly guarded online append is settled by the gate invariant.

## Relation to other work

[Balegas et al., 2015, §§II–III](https://arxiv.org/pdf/1503.09052v1) develop transferable rights for bounded counters using escrow. Here registration freezes issuance and we charge irreversible effects over the entire suffix. [Burrows, OSDI 2006, §2.4](https://www.usenix.org/legacy/events/osdi06/tech/full_papers/burrows/burrows.pdf) discusses recipient checks of Chubby sequencers for delayed requests. Our atomic live path assumes ordering all the way through finalization. We make no claim that Chubby implements this contract. The log argument uses the distinction between local histories and global order familiar from [Chandy and Lamport, 1985](https://www.cs.princeton.edu/courses/archive/fall17/cos418/papers/chandy_lamport.pdf). We give self-contained applications to the project's stop criterion without claiming priority for the underlying techniques.

This connects [R003](../../research/tasks/R003.md) observation to [R006](../../research/tasks/R006.md) enforcement and one [R011](../../research/tasks/R011.md) recovery obligation. Reliable cancellation across successors could preserve an intervention opportunity even when local incentives change. The missing empirical premise is coverage of every consequential recipient after replacement. No ledger experiment establishes that premise for a deployed agent, bounds harm per entry or resolves alignment.

**Next discriminating test.** In a versioned implementation, interrupt migration between copying state and disabling the old recipient. Race one retirement and one delayed append across the handoff. Locate the exact operation, if any, that both preserves retirement and excludes double consumption at the final downstream effect. Check a successful handoff too. The [snapshot controls](storage.md#replacement-from-a-snapshot) separate the two failures but assume routing.

## Replay, provenance and scope

The starting task and project definitions are from [f370ba3](https://github.com/GromCaptain/alignment-at-home/tree/f370ba332ce3cb80cb006032e0d214f546afdc5f). From this directory run the following with Python 3.10+ and SQLite support.

```sh
python -I queues.py
python -I storage.py
python -I audit.py
```

All inputs are synthetic and included. The linked notes give expected and observed outputs, assumptions and checks. Python runs used CPython 3.12.2. See [formal verification](formal.md#verification) for Lean 4.35.0. Repository CI does not run these Python experiments. Only the statements identified in the Lean note have machine proofs here.

Original analysis, code, tests and self-review by Codex via GromCaptain, including parallel AI work on the proof, enumeration and critique. Shared assumptions and authorship apply. Prose CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md).
