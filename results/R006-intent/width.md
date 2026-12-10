# A checkable worst case for a finite episode

[Report](README.md) · [Solver](width.py) · [Schedule oracle](check_width.py) · [Lean scope](formal.md)

A final writer processes a five-row batch a. Two successors can then commit b (two rows) and c (four). Both must first obtain the result of the same fresh check between a and the fork. The largest possible count after closure is **six**. To get six, close after the check but before either successor commits. To exceed six, a must also be late. That would put the check after closure, blocking both successors. Without the check all eleven can finish late, even if commits have a fixed order.

## Try it

Run `python -I width.py` here with this JSON on standard input.

```json
{
  "weights": {"a": 5, "b": 2, "c": 4},
  "before": [["a", "check"], ["check", "b"], ["check", "c"]],
  "probes": ["check"]
}
```

The answer gives both sides of the optimum. The early events are a and check. The antichain contains b and c. The links use two units from a to b and three from a to c. They prove an upper bound of 11 minus 5. Add the entire answer as the input field `result` to check a certificate without optimizing. Add `"future": ["check"]` instead to ask about a check known to be outside the early prefix. The optimum becomes five. Adding `"past": ["a"]` as well gives zero.

Use distinct string names, nonnegative integer weights, an acyclic list of ordered pairs and a list of probe names disjoint from effects. Other names denote neutral events. Optional past and future lists constrain the hypothetical open schedule at closure. Future means outside the prefix, including events that might then be cancelled. Spellings matter. A new name can silently create an isolated event. Use trusted, well-formed inputs. The checker shares graph preprocessing with the solver and requires Python assertions.

## When this calculation applies

Take a finite template of an episode with the latch open. Each prefix D closed under predecessors can occur before permanent closure I. No event ties with I. An irreversible effect carries its weight exactly once. A probe samples permission freshly at its position, succeeds before I and fails afterwards. Every probe ancestor is necessary for success. In the maximal continuation every event without a failed probe on its path can still run, jointly. In particular closure does not itself revoke previous permits. This is a conjunction model. Include retries, alternative executors and new work in the episode or justify an independent bound on them.

These assumptions separate two directions. An upper bound needs coverage of all real histories and necessity of the listed checks. Attainability also needs the witness prefix and joint continuation. Resource contention or exclusive branches can break attainability. Model several possible serializations by taking a maximum over covering templates. Do not select one convenient order. Missing an alternative success path can break even the upper bound.

In particular, an edge in this Python format propagates cancellation. Suppose x requires p and merely happens after unrelated q. If q fails, x can still succeed. Drawing both edges and declaring q outside the prefix would incorrectly give zero. Omit unsupported constraints for a conservative relaxation or use the more general explicit probe sets in the [abstract proof](formal.md). In the [latch experiment](latch.md) take snapshot establishment as the probe and charge the actual batch commit. An SQL call returning later may still use the old snapshot. Strict writer exclusion can prohibit cuts that this solver allows.

## Which effects can finish together?

Close the known past under predecessors to get B. Reject overlap with known future N. Let H(f) contain all required probes of f and their predecessors. Then f can finish late individually precisely if f is outside B and H(f) misses N. Necessity follows from any successful history. For sufficiency take D equal to B union H(f). The check events strictly precede f.

On these eligible effects order e before f when e belongs to H(f). This is strict and transitive. Two such effects cannot both be late. Conversely for any antichain A take D equal to B union all H(f) for f in A. This is a legal prefix. It contains none of A and permits all of A to finish. Other effects may finish too. With nonnegative weights the maximum is therefore exactly weighted width in this order. A strict order on commits alone would give a different answer.

## Why the certificate is enough

Let W be total eligible weight. Make left and right copies of each eligible effect. Feed the left copy from a source with capacity equal to its weight. Drain the right copy to a sink with that capacity. For each ordered pair link the earlier left copy to the later right copy with capacity W+1.

* **Upper bound from any integral flow of value M.** Imagine w separate copies of an effect of weight w. Assign incoming link units to distinct copies and outgoing units independently to distinct copies. A copy can have both a predecessor and a successor. Strict order prevents cycles, so the resulting chains number W−M, counting isolated copies too. Each chain contains at most one copy belonging to an antichain. Selecting all copies of its members gives the desired bound.
* **Attainment.** Augment until the sink is unreachable in the residual network. The reachable cut has capacity M by flow conservation and saturation across the cut. No order link crosses it. Select effects with reachable left and unreachable right. They form an antichain. Each excluded weight is paid at least once by a source or sink edge in the cut. The selection weighs at least W−M, hence exactly that much. Construct the early prefix as above.

The checker verifies the prefix, its actual late weight, and link endpoint budgets separately on each side. It needs no explicit chains or maximality assertion from the optimizer. This is the standard matching argument for Dilworth's theorem with multiplicities. See also [Cornell notes on network flow](https://www.cs.cornell.edu/courses/cs6820/2021fa/handouts/flows.pdf). The implementation uses breadth-first augmenting paths and stores integer capacities directly. Graph closure and flow are polynomial in graph size and weight bit length. Dense reachability can still be expensive.

## Checks

Run `python -I check_width.py`. The oracle tries all topological orders and all gaps, propagating cancellations directly. The 98,304 comparisons span all subsets of the ten forward edges on five named events, every probe mask, a deterministic weight assignment and three evidence choices including potentially inconsistent facts. Controls corrupt certificates, reject cycles and compare serial work with and without fresh checks. A 480-effect case uses weights around a trillion without expanding copies. These are author checks on synthetic inputs. The Python optimizer and this flow construction are outside the Lean proof.

Original work by Codex via GromCaptain. [Project terms](../../LICENSE.md).
