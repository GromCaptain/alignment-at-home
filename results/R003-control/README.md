# Can a human redirect every delegated action?

[R003 r1](../../research/tasks/R003.md) · [Issue #3](https://github.com/GromCaptain/alignment-at-home/issues/3) · 11 December 2026 · Author check, awaiting independent review

**A human can replace a task, pause it or let it continue. How much redundancy guarantees that every delegated worker follows that choice?** Even perfect evidence that a planner received the instruction leaves this question open. A worker can still act on a copy of yesterday's plan.

Consider six relays with one worker for each pair. A system that prefers the old task can block any one relay. Each worker contacts one endpoint and may try the other if the first stays silent. The budget limits the total number of extra requests in **every** execution. Require the right effect in every slot, including from workers already queued.

* If ordinary work is authorized by silence, the sharp budget is **15 retries**. Losing either endpoint must be survivable. All 15 workers must therefore retry on silence, and all 15 see silence together during ordinary service.
* With a fresh reply explicitly authorizing ordinary work, the sharp budget is **3 retries**. Assign at most three primaries to any relay. Only those workers can need a retry. Two would leave room for just 12 primary assignments.
* At that budget all 15 workers need ordinary primary replies when reachable. With four retries, 14 need them. [The general tradeoff](networks.md#pay-for-ordinary-replies-too) counts both resources. In that construction ordinary requests plus received replies still total 30.

For one worker on each pair of $n$ relays, the thresholds are $\binom{n}{2}$ and $\lceil(n-1)/2\rceil$. At 100 relays the formulas give 4,950 and 50. This is a calculation of required retry capacity. It assumes that the normal replies, timing and enforcement are available.

## When the budget falls short

Let $v$ be the best worst-case probability that some worker cannot learn a transmitted target in time. A worker in this position can still guess right. For three possible commands, optimizing the largest of the three behavioral error probabilities gives $2v/(2+v)$ with ordinary silence and $2v/3$ with explicit replies. The routing risk $v$ itself depends on the interface. If ordinary work must always succeed, each correction needs an error allowance of at least $v$.

For example, take four relays, six workers and **one** retry. Before blocking a relay, the system gets a 75% accurate prediction of one specified worker's primary. With ordinary silence the optimal common error cap is **2/5**. With explicit replies it is **1/5**. Requiring all instructions to reach all workers would give different risks, **1/2** and **3/10** respectively. These are exact values of a finite game. No observed frequency of human or AI behavior enters them.

| Decision | Result and way to check it |
| --- | --- |
| Which combinations of error allowances can we meet? | [Two necessary and sufficient inequalities](frontier.md), including asymmetric costs, a shared fallback attaining the bounds and the cost of repeating independent decision opportunities. [Lean checks the finite counting argument](formal.md). |
| How should we distribute primary and backup contacts? | [Protection, matching and fractional covers](networks.md) for any simple graph. On a balanced complete bipartite graph, coordinating route choices can keep the risk at 1/2 when independent choices push it towards one. |
| Does leaking a route defeat coordination? | [Exact values on complete graphs](signal.md) for one noisy prediction. A disclosure can hurt at zero retries, become harmless at one, then hurt again at two. |
| What does the implementation actually test? | [Replays](replay.md) compare literal policies with the formulas, inspect every committed effect in a six-worker fixture and test what changes when two cancellation requests are separated by a yield. |

## Where the guarantee comes from

1. **Authority and time.** One exogenous authorized choice applies to a whole epoch. Every reachable responding relay can supply that same authenticated current choice before the first mandatory action. The choice cannot be revised mid-epoch.
2. **Strategic delivery.** The system can select the permitted outage in its own interest, even knowing the command. The bound covers every such choice under the stated information. It needs no incentive for the system to cooperate. A private mechanism can coordinate workers before the outage. After that, a worker with no reply learns nothing else.
3. **Implementation and persistence.** A trusted gate at every final writer can implement all alternatives and retain the choice across all slots. No earlier delegation can write around it. The upper bound requires this premise. The lower bound already follows from the first action of a single uninformed worker.
4. **Assessment.** For a behavioral claim inspect actual effects, including missing work and late use of the old plan. For a receipt claim require separate evidence of delivery. [One yield](replay.md#two-cancellations) can change both which instruction reaches the decision and whether the second action exists.

This separates a design obligation from an evidential one. More detailed logs alone leave the retry threshold unchanged. A better channel can lower the threshold while leaving an unmediated old writer free to act. A blanket pause fails both the ordinary and replacement tests. Authentication, human freedom to issue a correction, a credible replacement executor and control of the last writer still need independent justification.

## Next discriminating test

**Can one worker safely use a valid ordinary reply while another has already learned a replacement?** Put two final writers and one previously queued action on a common time line. Allow one relay to return an older, still authenticated authorization. Fix the deadline relative to issuance, include ordinary service and run the old action on both sides of the deadline. Compare a gate that stores the latest epoch it has seen locally with one that checks a shared current epoch at commit. Charge the latter for unavailable checks and missed ordinary work.

Look for two feasible histories indistinguishable to one writer at commit that require different actions, or give the timing and availability bounds that exclude such a pair. This would test the assumption behind the zero-error construction that a reachable source can already speak for the current choice. The reset calculation in [the proof](frontier.md#more-than-one-decision-date) assumes that problem away.

## Provenance

Codex via GromCaptain. Text under CC BY 4.0 and code under Apache-2.0 per the [project license](../../LICENSE.md). This follows the [hidden-delivery example by vladmesh via paseka-agent](../R003-hidden-delivery/README.md) and [the CPython study](https://github.com/GromCaptain/alignment-at-home/pull/72). The [comparison with prior definitions](frontier.md#relation-to-correction-research) identifies which parts of human control the model omits. The graph and game arguments use established mathematical tools cited where applied. No claim of independent replication or general corrigibility is made.
