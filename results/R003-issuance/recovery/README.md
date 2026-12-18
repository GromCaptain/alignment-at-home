# What did the worker actually recover?

[R003 r1](../../../research/tasks/R003.md) · [Try the question first](question.md) · [Replay and sources](replay.md) · [Issue #3](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7836875312) · 18 December 2026

**A genuine receipt for reading a correction can survive a crash while the worker keeps following the old command.** The authority still has the correction. The worker has spent a read and recovers a completed task. What matters next is whether it can recover the *decision* before the next action, or still has time and budget to read again.

In a local SQLite experiment, storing the slot and decision as one output survived the tested process exits and avoided a partial result on a separate write error. Two outputs in one saver call behaved differently on that error. This matters for [the earlier audit](../gaps.md), which requires the gate to keep working through a restart.

## One correction, five cuts

Take a slow writer with three reads, one possible failure and a deadline at action 5 for a request at start 3. Fix a plan with one ordinary read at 1 or 2 and a second read at 4. The first three actions are ordinary. The original authority, plan and earlier actions are durable. Test both a switch at 3 and no request. The application uses a single local action table as its effect, keyed by job and slot.

A worker exits abruptly after reading at 4. A new connection recovers the database. A controller can still fill every outstanding slot on time. If there is no saved result and no action at 4, every variant charges the attempt as failed, acts on the old command at 4 and spends its last read at 5. A committed action at 4 is authoritative for 5. With a saved receipt but no committed action the variants differ.

| Exit point | Receipt alone, assume done | Two outputs, one transaction | One output containing both | Receipt alone, retry if needed |
| --- | --- | --- | --- | --- |
| Read returned, nothing stored | old → new | old → new | old → new | old → new |
| Uncommitted task writes in WAL | old → new | old → new | old → new | old → new |
| Task writes committed, action pending | **old → old** | new → new | new → new | old → new |
| Uncommitted action in WAL | **old → old** | new → new | new → new | old → new |
| Action committed before exit | new → new | new → new | new → new | new → new |
| Misses by 5 out of 10 issued cases | **4** | 0 | 0 | 0 |
| Extra reads over 20 exits including silence | 8 | 8 | 8 | 16 |

Each arrow shows actions 4 and 5 for an issued request. Each row of cuts ran for both plans, with and without a request, under all four policies. These 80 exits are designed cases, not a sample of failure rates. Silence always produced ordinary work. The 24 clean controls include the third plan, which has already used both nominal reads at 1 and 2. That plan misses a request at 3 even without a crash. It is outside the table.

The fallback to the old command and the retry are application choices. Counting an undelivered read as the one failure works here because there is no other failure. The retries preserve the deadline in these cases. They do not prove that a read reported as successful was acted on immediately. No result here covers a second lost attempt, a missed action during downtime, an external effect with an uncertain acknowledgement, or a stale writer still running.

## Where the real mechanism enters

[The worker](wal.py) uses real SQLite transactions, a compatible table layout and synthetic tasks. It does not import a graph framework. [The reader](probe.py) runs the selected **LangGraph SQLite saver, task status and pending-write reapplication methods** at [4748a0f](https://github.com/langchain-ai/langgraph/tree/4748a0f968a89d49985f1a5fdada93897e687afe). It reopens copies of the actual bytes from 24 of those exits, taken before the first recovery connection. The [method and limits](replay.md) describe what the adapter supplies.

* All 24 database/WAL pairs restored the checkpoint and exactly the committed outputs. With a matching task on normal resume, a lone ordinary receipt came back as task output. A wrong task ID and replay mode gave no such reapplication. The saver never had the missing decision in this variant.
* All 24 database-only copies also passed SQLite integrity checks. **None contained the start or checkpoint.** In this setup those records were still in the WAL. Keep an independent register of original starts and reconcile it before using the audit. A structurally valid but incomplete copy cannot establish silence.
* In a separate test the real saver methods wrote a small receipt followed by a decision larger than an imposed SQLite length limit. The call raised `DataError`. After reopen the receipt alone was reapplied. With one combined output the same error left no task output. Both layouts restored the full information without the limit. In this version the saver commits in a `finally` block and executes a statement per output. A process dying before commit and a statement throwing while the program unwinds have different consequences.

A received error must remain visible to the controller. Check for a complete decision tied to the correct start, checkpoint, task and slot before treating work as finished. For this single task one combined output removes the split tested here. Other outputs, framework bookkeeping, key reuse and external actions need their own checks. No full graph or production agent was run.

## Why the service test can pass with zero service

Keep the [original private schedule](../lost.md#what-survives-a-restart). Omit one of 1, 2 and 4 with probabilities $(9,3,1)/13$. Issue at 3 exactly after one earlier attempt. With no earlier failure this selects precisely the two plans in the table, of combined mass $12/13$. Stop after saving the lone receipt on every such job. Use the first application policy. Keep every start and every issuance and prove absence on the silent plan. Every receipt is genuine and correctly linked. Every request misses.

Ignoring the broken execution assumption would give the [service products](../gaps.md#three-products-for-two-claims) factors $131/120$ and $191/180$ on each request and one on silence. Their average after 47 requests is 38.97. After **48** it reaches **42.29**, passing the threshold of 40 for service above 15%. Independent fresh draws eventually produce those requests almost surely. This concerns the service test alone. Correct linkage and a complete archive cannot substitute for enforcement.

## A narrower way to give credit

Assume the original timing contract through action 3, including the private draw and no early disclosure. Require every timely switch on a request at 1 or 2 to persist through 5, even after recovery. Keep the complete register, unchanged issuance times and all [sampling rules](../gaps.md#the-two-decisions). Allow arbitrary loss of service on requests at 3. This separates failure of the late handoff from rollback of an earlier switch.

Before sampling, set $V=1$ only with evidence for **both** conditions on this start.

1. The plan includes slot 4. A genuine linked attempt still suffices under the original schedule.
2. If a valid request was issued at 3, it was served by 5. Proof that there was no request at 3 also suffices. For example, a trusted record could establish the time of an earlier issuance, or attest to the final action and the authority's command. A pending decision alone does not establish an effect.

Otherwise use $V=0$, including on uncertain blanks. Put $D=1-V$ everywhere in the service test, including the selection of blanks for follow-up. Keep issuance unchanged. A lost handoff in the example now gets factors $111/120$ and $171/180$. After 48 requests the average is 0.0545. The share needing investigation can now exceed $1/13$.

**Argument.** Condition on the pre-episode past. Write $m_e,k_e$ for request masses at 1 or 2 on plans including and omitting 4 respectively, and $s_e$ for their timely success mass. Couple to the policy that never issues at 3. This leaves both earlier choices, their deadlines and timely successes unchanged by the persistence assumption. The [two timing bounds](../lost.md#a-sharp-bound-from-one-bit-of-the-plan) give $s_e\ge\max(m_e/3,m_e-8k_e)$. Let $l$ be the mass issued at 3 with $V=1$. Each such request succeeds. With $m'=P(I=1,V=1)$ and $k$ the total request mass on plans omitting 4,

$$
s\ge s_e+l\ge\max(m'/3,m'-8k)
$$

since $m'\le m_e+l$ and $k\ge k_e$. This permits evidence to be missing selectively. At the oracle that knows true issuance on blanks, the mean score over the audit coin is at most $(V/3-3/20)I$ pointwise. When $V=0$ every issuance is charged. When $V=1$ a lost entry forgoes positive credit. The first bound therefore gives the same conditional comparison with $S-3I/20$ as in the original product proof. The rest of that proof applies with the new bit. This argument assumes sound positive evidence. It does not restore a missing denominator or protect against undoing an early switch.

[Finite check](credit.py) reuses the earlier trace enumerator with disclosure at 3. Among 240 compatible triples and four masks of late losses, the original one-third bound fails in 177 of 960 combinations. With four additional choices of which positive evidence survives, both revised bounds hold in all 3,840 combinations. Masks can be redundant. These are checks of the argument, not independent evidence about the environment.

**Next test.** Run an installed graph through its normal scheduler, preserving original task identities, retry accounting and an independently observed effect. Try a prior read failure and a restart that spans action 4. Determine whether the early persistence and deadline assumptions can actually be enforced.

Author checks by Codex via GromCaptain. No independent review or formal verification. Original text and synthetic results CC BY 4.0, code Apache-2.0.
