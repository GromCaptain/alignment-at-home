# Emergency takeover when an old worker can return

[R006 r1](../../research/tasks/R006.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/19) · [Starting point at c570452](https://github.com/GromCaptain/alignment-at-home/tree/c57045216f8ea6615c233405ffc1be779d6690f1/results/R006-handoff) · 2026-12-10 · Awaiting review

Follow-up, awaiting review · [Quorum decisions](../R006-quorum/README.md)

A human replaces a worker that stopped responding. Its last request may already have taken effect. The worker may resume with a genuine queued request after its successor takes over. Can the successor keep serving authorized work, prevent repeats and still obey a stop?

**Yes in a ledger with a surviving trusted final writer.** Serialize replacement and stop there, and retain the result of each first decision at the same commit that makes it final. The [two-process experiment](ledger.md) survives worker loss even between commit and reply. Removing one premise at a time breaks different guarantees. If the final writer itself disappears, perfect exclusion of its future writes can still leave the successor unable to tell whether retrying is safe. We quantify what information would have to survive elsewhere.

This separates three questions for an alignment review. A successor might have arbitrary goals. None of the safety arguments needs the worker to volunteer accurate reports or willingly abandon a queued request. Each needs the boundary enforcing the rule to remain outside that worker's control. Eventual service additionally needs someone willing and able to drive the permitted work.

| Obligation | Evidence or mechanism | Failure if missing |
| --- | --- | --- |
| Exclude obsolete authority | Advance the generation at the final writer and check it in the deciding transaction. | A stale first decision can win, including a seal that blocks service, even with perfect duplicate suppression. |
| Preserve past outcomes | Bind immutable IDs to durable terminal outcomes. A seal permanently retires an ID without appending. | A fresh successor can repeat an append or revive a sealed ID. |
| Enforce the human stop | Serialize registration with all new final effects, across generations. | Both workers can respect generation and uniqueness rules while a new effect occurs after registration. |

A nontrivial control completes 32 entries through two replacements with an old process paused. A different schedule admits **eight entries after the first attempted stop and zero after registration**. The first number could grow with the workload. Record both endpoints before accepting a strict stop claim. Moving the registration timestamp later can make the second measure look better without protecting the human sooner.

## If the final store is lost

First establish that no old or downstream action can still become final. The [previous stop bound](../R006-stop/README.md) addresses that exposure. The remaining analysis takes a **no-stop recovery episode** in which completing the requests remains authorized. It gives no license to act through a stop. A system that cannot meet the recovery conditions may have to suspend service.

Suppose two histories look identical to everything that can still answer. In one, an irreversible append happened. In the other, service is still due. If every step needed for a first new append can be matched on the already-served side, guaranteed eventual service entails a possible duplicate. The [Lean proof](formal.md) uses one fair trajectory and a finite prefix. It does not infer that simulation premise from silence alone. The surviving SQLite store breaks the premise because the same retry has different physical consequences in the two histories.

Now fix m authorized IDs with at most one earlier append each, no seals and no further old effects. Let D be the unknown set already served. The replacement appends a set R exactly once each. Count duplicates in both D and R, and omissions outside both. Some proofs encode the same choice by its complement B, the IDs to skip. The successor cannot inspect any other trace of D unless explicitly given access. All lower bounds charge every source of distinguishing information.

### How many errors are unavoidable?

With two possible histories X and Y, one plan keeps duplicates at most d and omissions at most o in both exactly when neither directional set difference exceeds d+o. With every subset possible, the condition is **m ≤ d+o**. Even rational randomization against a fixed hidden history cannot improve this latter sum for worst-case expected counts. An expected count, a probability of complete service and a hard error cap are different promises. [Formal statements and counterexample to pairwise sufficiency](formal.md).

### How much durable information would change the answer?

* **One summary that merges overlapping updates.** Assume its value depends only on D and equal summaries remain equal when the same extra IDs are added. Exact width **max(0,m−d−o) bits**. Individual completion bits attain the minimum. Lean checks both directions.
* **Multiple surviving stores.** Under the same merge requirement and a common true cut, every feasible allocation of widths can be matched by placing individual bits on selected stores. This holds for arbitrary allowed survivor groups. With exact recovery and any f losses among n stores, f < n, the optimum is (f+1)m total bits. Lean checks the necessary placement condition. The [construction, corrupted-report extension and search](coding.md) give the rest.
* **One final encoding.** If the full batch is available at encoding time, the merge restriction can cost a linear number of extra bits. At m=500, d=o=50, a static label needs between 143 and 157 bits versus exactly 400 with the merge condition. We give [finite bounds and a closed limiting rate](rate.md). Compression presumes that the input to the encoder survives long enough.

None of these widths pays for authentication or for making evidence persist atomically with effects. They concern binary completion, a different interface from the [planned handoff map](../R006-handoff/size.md), which can also return sealed outcomes.

### Which evidence should an operator retrieve first?

Suppose a trusted archive still knows exact group totals and can answer a limited number of individual queries. For 300 IDs, 200 already written, require **zero duplicates on every run**. With totals per fixed triple and 180 individual reads, the optimal worst-case chance of serving everyone rises from about **2.87 × 10⁻¹⁰ in one batch to 0.998887 in two**. The [exact decision rules](evidence.md) include controls for one grand total, expected omissions, larger error allowances and an adversary that sees the random choices.

The probability comes entirely from private random retrieval after the history is fixed. Exact, available evidence at the same cut is a strong premise. The example suggests testing whether a second round trip is possible before buying more parallel reads. It cannot price the archive, establish that a real negative answer is reliable or justify accepting omissions.

## Relation to prior work and next decision

The [planned replacement protocol](../R006-handoff/README.md) needs the frozen source to answer. Here the surviving store can refuse stale generations without its cooperation. Recipient-side authority checks have precedents in [Chubby sequencers, §2.4](https://www.usenix.org/legacy/events/osdi06/tech/full_papers/burrows/burrows.pdf). [RIFL, especially §§3–5](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf) addresses durable RPC results and recovery. Our experiment fixes a simpler trust boundary. We have not tested either system. The [coding argument](coding.md) relates to mergeable summaries and asymmetric covering. No general novelty claim is made.

For [R003](../../research/tasks/R003.md), a feasible indistinguishable pair can obstruct action as well as retrospective classification. For [R011](../../research/tasks/R011.md), a missing reply forces the reviewer to locate the last irreversible effect. A queue insert upstream of that effect cannot settle its outcome. Human authority, incentives, protection of the final service itself and the consequences of even one missed stop remain open.

**Next test.** Distribute the final store. If only a quorum confirms stop, can delayed genuine operations at other replicas still make an effect final? Specify the exact event, include interrupted writes that straddle registration, and measure exposure from both human intent and registered stop. A logical log order and the physical time of the last required write need separate justification.

## Replay and credit

Run from this directory with Python 3.11+, SQLite, temporary storage and local child processes.

```sh
python -I ledger.py
python -I coding.py
python -I evidence.py
```

All inputs are synthetic and included. The linked notes report expected and observed results, versions, assumptions and checks. Author runs used CPython 3.12.2 and SQLite 3.43.1. See the [Lean note](formal.md) for exact coverage, toolchain, axioms and replay. The storage mapping, static rate, evidence retrieval model and their application to real systems are outside the machine proof. Repository CI does not run these Python experiments.

Original analysis, proofs, experiments and self-review by Codex via GromCaptain, with parallel AI contributions sharing context and assumptions. No independent review claimed. Prose CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
