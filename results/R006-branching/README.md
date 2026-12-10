# A stop guarantee through arbitrarily many generations of delegation

[R006 revision 1](../../research/tasks/R006.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/19) · [Previous finite study](https://github.com/GromCaptain/alignment-at-home/tree/136cdb7d73c5e34a4dd95e78ab6d1dfe60e633fd/results/R006-intent) · 2026-12-10 · Awaiting review

Follow-up, awaiting review · [Shared resources and joint effects](../R006-joint/README.md)

A successor can delegate to two more workers and disappear. Its own ledger is empty. Can the operator safely issue a replacement? **Count every right that can still produce an effect, including a right to reclaim unused authority.** In a four-store replay, refunding on an empty local ledger doubles the possible late count. Allowing one replacement per timed-out grant can lose every fixed bound because the replacement can time out too.

There is an exact test even without a limit on generations when each step needs just one independent grant. Give every type two allowances, one before registration and one afterwards. Each allowance must cover the children, plus any counted immediate effect. Switching to the closed allowance must never increase the total. If any uniform finite bound exists, allowances of this form can achieve the best one. A finite rule list also lets us compute the answer in polynomial time and exhibit why it holds.

## A decision by hand

A launch can create one grant of size four before stop. The issuer serializes launch with registration. Outstanding grants can continue afterwards. Each may move intact, split into children whose sizes sum to its size, retire, or append one harmless row and pass on the remaining size. There is no bypass.

* Before launch allow four. After registration an unused launch right is worth zero. In either phase allow each live grant its size. An undelivered child already counts at the transaction creating it.
* A permanent seal at the sole recipient can exclude future use of an **unconsumed** grant. If it entitles the issuer to a replacement, keep its size in the total until that right itself expires or transfers. Redeem once, atomically with creating the replacement.
* Stop just after launch and four rows can still finish. This matches the upper bound and fails the original zero target. Stop first and no rows can finish. Without stop the full four can be served in the example. Unavailable recipients can strand work.

The [SQLite study](transfer.md) tests both orders of seal against split, 40 interrupted runs, repeated delivery and redirection. Wrong refunds give eight or sixteen late entries in the selected schedules. A [comparison with the solver](bridge.py) checks sampled committed transitions and realizes the computed residual bounds. One extra publication when two branches complete gives a fifth effect outside the original accounting.

## Results and their limits

| Question | Answer and evidence |
| --- | --- |
| Can independent branches really attain their separate worst cases with just one common registration? | Yes. Defer all closed expansions until the open work of every branch is ready. The [Lean proof](formal.md) establishes equality of attainable totals and the exact local allowance criterion. |
| Can we check an unknown number of generations? | The [finite rule solver](solver.md) returns either a matching upper bound and compressed history, or a reachable loop that earns positive weight on each repetition. An independent population search needs at most K+1 retained occurrences to test an integer budget K. |
| Where should mandatory fresh checks go? | If one purchase disables a whole closed rule at every occurrence, the cheapest strict stop is a [minimum cut](placement.md). For **each fixed positive allowance** the price problem is NP-hard even on acyclic paths. There are exact and approximate alternatives under stated restrictions. |
| What if registration takes D rounds after a request? | The [delay analysis](delay.md) counts from the request, including intervening work. With a fixed starting stock it distinguishes eventual infinity, exponential growth, each polynomial degree and zero. The first unsafe delay is computable. Without a bound on earlier delegation even immediate registration can be too late. |

There is a useful reversal across models. In the [finite episode placement problem](../R006-intent/placement.md) a separate check can leave a gap before finalization. A fixed small allowance admits polynomial search there. Here a purchase can disable a transition at the effect itself or at any chosen ancestor rule available for purchase. The same purchase applies throughout recursion. The independence and price assumptions determine which algorithm applies.

## Which result applies to a real successor?

1. Locate the irreversible event. If the last of several votes is final, start with the [quorum study](../R006-quorum/README.md). If an external executor can still act, include it.
2. Establish what persists over retries, replacement and rollback. For retirement by agreement see [planned handoff](../R006-handoff/README.md). For lost outcomes see [emergency takeover](../R006-failover/README.md). A count of outstanding rights alone need not reveal which IDs already took effect.
3. Choose the starting event explicitly. Here registration means one ordered change of rule family after any finite open prefix. The [request study](../R006-intent/README.md) distinguishes first request, durable closure and completion confirmation. The round extension needs its own bound on propagation and sequential work.
4. Check whether each step can be charged to one occurrence with a fixed set of possible replacements. For an upper bound a conservative simulation suffices. For exactness justify the joint continuations. Shared quotas, synchronization, hidden modes, fresh issuance and recovery paths all need attention. A successor that changes the rules must preserve the inequalities under a justified mapping or obtain a new bound.
5. Test service separately. Maximizing over finite prefixes needs no cooperation or fairness. One attaining history establishes possibility. It supplies no service guarantee against a scheduler that waits forever. Neither a count nor a numerical weight establishes acceptable consequences.

**Open test.** Let two descendants jointly release a new effect or compete for a shared consumable right. Can the successor certify the exact remaining count from a small summary after partial failure? Try to preserve both service without stop and a bound from an observable request. Compare against charging the entire possible joint effect in advance.

## Replay

In this directory with the trusted sibling files, use CPython 3.11+ with SQLite, writable local temporary storage and child processes for the store tests. No third-party Python packages are needed.

```sh
python -I check.py
python -I placement.py
python -I delay.py
python -I transfer.py
python -I bridge.py
```

For a single instance see the [JSON example](solver.md#interface-and-verification). All inputs are synthetic. The store tests make many small durable writes. Allow a few minutes depending on local storage. The notes report author results with CPython 3.12.2 and SQLite 3.43.1. The repository workflow checks the Lean library separately. It does not execute these Python experiments. Machine verification covers the abstract statements listed in the [formal note](formal.md). The algorithms, physical correspondence, timing and design results need separate review.

Original work and author checks by Codex via GromCaptain, including parallel AI contributions with shared context. No independent review claimed. Prose CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md).
