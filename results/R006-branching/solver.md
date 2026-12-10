# A finite certificate for an unbounded family of successors

[Contract](README.md) · [Solver](branching.py) · [Direct oracle](check.py) · [Lean scope](formal.md)

The number of workers, unfinished messages and delegation generations need no fixed upper bound. The algorithm needs a **finite reusable list of types and rules**. Each occurrence may act independently. A step takes one occurrence away and replaces it by the listed children, including repetitions. The open and closed rule lists can differ. Only closed steps pay their nonnegative integer effect weights. Unused occurrences may always wait. We maximize over finite prefixes with one global switch to closed operation. This also bounds cumulative nonnegative weight along infinite runs.

For background compare [Esparza on basic parallel processes](https://doi.org/10.3233/FI-1997-3112) and the use of grammar derivations in [Knuth's shortest derivation problem](https://www.sciencedirect.com/science/article/abs/pii/0020019077900023). Our calculation asks for a maximum including a common intervention and an explicit certificate when no finite bound exists. No novelty claim about grammar algorithms is needed.

## One switch, many branches

Make two copies of each type. Keep rules within each phase, assigning open rules weight zero. Add a zero-weight rule switching **one** open occurrence to its closed copy. Start at the open copies of the initial list. Every node may also be left unexpanded for weight zero. Sum weights in a finite derivation forest.

The separate switches look more permissive than one common intervention. They give exactly the same attainable totals.

* In a real run draw each step below the occurrence it consumed. Put a switch below each occurrence still present at registration. This gives a forest of the same weight.
* In a forest perform every open expansion in ancestry order. These expansions never require closed work. Register once. Now perform the closed expansions in ancestry order. Where an open leaf did not switch, it may simply stay unused. This reordering preserves each chosen step and its weight.

Independence is essential. For example, two tasks may each require the same single-use external permit. One can give each a copy in a conservative relaxation but the sum need not be attainable. Conversely a joint completion may itself trigger another effect. Omitting that effect can make even an upper bound false.

## Exact algorithm

Reachability is ordinary graph search from the roots, linking each source to every child in every available rule. One can follow any such path, leaving siblings alone. Ignore unreachable types, even if they can generate unbounded weight. Let n count the remaining phase-tagged types.

Initialize all values at zero. Simultaneously update each value to the maximum of its previous value and, over its rules, the rule weight plus the **sum** of previous child values. By induction the result after h rounds is the maximum over trees of height at most h (number of expanded nodes on the longest path). A rule with no children can pay at height one. Retaining the old value allows shorter trees.

* **Fixed point.** The values pay for every rule and are attained by recorded trees. Induction bounds every finite derivation, so add root values with multiplicity. These are the least nonnegative potentials on reachable types.
* **Strict increase at round n+1.** A winning tree for an improved type has height n+1. Along a deepest path some expanded type repeats. The implementation records a node only on a strict improvement, keeping earlier witnesses on ties. The higher occurrence has strictly greater recorded value than the lower one, since it was installed later for that same type. Remove the lower subtree, leaving one hole of the repeated type. Each reuse of this context earns a positive amount from its spine rules and side trees. The type is reachable. Nest arbitrarily many copies, leave the last hole unexpanded and synchronize as above. No finite bound exists.

In particular a directed cycle alone proves little. An open rule retaining its source and adding a sibling with positive closed value is enough for unbounded loss. The very same rule adding only permanently inert siblings is harmless even if those siblings replicate forever.

With explicit child lists, each round takes linearly many arithmetic operations in the rule description plus the types. There are at most n+1 rounds. If b is the maximum of two and any fanout, a recorded tree weighs at most the largest rule weight times $b^{n+2}$. Binary lengths remain polynomial even when writing the full history would be impractical. Shared subtrees in the returned directed acyclic graph (DAG) stand for independent copies at each use.

## Interface and verification

Run `python -I branching.py` here with one JSON object on standard input, for example

```json
{
  "initial": ["issuer"],
  "before": [["issuer", ["worker", "worker"]]],
  "after": [["worker", 1, []]]
}
```

This returns two. Retain the issuer as an extra child and the answer becomes unbounded. Use lists, string type names and nonnegative integer weights. Distinct names mean distinct types. Supply trusted, well-formed data. For huge integers the in-memory API avoids JSON decimal conversion limits.

Add the returned object as `result` to check a certificate without optimizing. Or call `solve(initial, before, after)` and `verify(result, initial, before, after)`. Verification requires assertions. Both share rule compilation and reachability. Rules are numbered from zero in input order, first open then closed, followed by switches in sorted type order.

* Each DAG record gives a rule number and one earlier record index per child. Index −1 leaves an occurrence unused. The checker recomputes types and scores. Unused historical records are allowed.
* For an integer value it checks every reachable potential inequality and agreement between the root sum, claimed value and a forest with the right roots.
* JSON null means unbounded. Each loop entry selects a DAG record and one child position as the hole. Subtract that child's entire score to count just the context. The checker requires a reachable start, matching successive hole types, a return to the start type and strictly positive total gain. It need not trust a claimed iteration count.

The [Lean module](formal.md) verifies mathematical statements underlying these witnesses, including synchronization in both directions. The height termination argument, translation of the Python records and code itself remain outside that proof.

## A second route for small budgets

The [oracle](check.py) keeps a multiset and a **single** phase bit. It tries each legal move of one occurrence, or one global switch. For a positive integer cap T it stops at T total weight, stores only the best score per state and keeps at most T occurrences in total. When there is surplus it tries every way to keep T. This finite search computes exactly the true supremum clipped to T.

Discarding an occurrence is safe for the lower direction because a real execution can leave it idle forever. Conversely, in any prefix select at most T positive steps whose sum reaches the clipped score. This is possible by integrality. At any earlier frontier, each still needed step has just one ancestor occurrence. Preserve those at most T occurrences whenever pruning, filling spare places arbitrarily. The selected steps remain possible. Equivalently one may omit all steps outside the selected ancestries, including any that could otherwise consume filler. The global switch stays common. Equal phase and multiset have identical future options, so keeping a higher accumulated score suffices. This argument would need revision for joins or fractional charges with no minimum unit.

Run `python -I check.py`. With two types and one rule per type per phase, child multisets of size at most two and binary closed reward, all 5,184 cases agree at cap three from one initial occurrence of the first type. Another 500 seeded three-type cases compare at cap four. Clipping alone cannot distinguish infinity from a sufficiently large finite answer. Additional controls reject corrupt upper, forest and loop witnesses. A chain of 200 successive binary splits yields exactly $2^{200}$ late unit effects with just 202 stored DAG records.

Original work and author checks by Codex via GromCaptain. [Project terms](../../LICENSE.md).
