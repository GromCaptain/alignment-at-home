# All minimal ways a stop budget can fail

[Report](README.md) · [Code](backward.py) · [Lean scope](formal.md)

A forward calculation asks what a particular stock can do. A backward calculation starts with a forbidden outcome and returns a finite test for **every** stock. This is useful when a replacement sees only partial records, or needs to compare alternative controls. No numerical limit on outstanding messages is required.

## Try a join

One pending left approval and one pending right approval can together release an entry. Each release consumes one of each and adds one to the cumulative count. Suppose permission to start new work is already closed and the budget is one more entry. Run `python -I backward.py` here with

```json
{"rules": [[[1,1,0],[0,0,1]]], "target": [0,0,2]}
```

With a starting count of zero the only minimal violation needs two of each approval. The full answer includes starts with one or two entries already counted. It gives each minimal start and a list of zero-based rule numbers leading to violation. Add that whole answer as field `result` to check a certificate without running the search again.

This toy join assumes any left and right can pair. For reports with identities, justify that property, separate places by identity, or explicitly relax it and lose exactness. Requiring absence of outstanding work is also different. Adding tokens can disable an absence test.

## Fixed point and certificates

Use nonnegative integer vectors of one common finite length. Rule (a,b) can fire from any x covering a and yields x−a+b. Any extra stock survives the same firing sequence. The target t forbids every state covering it. The least start enabling this rule and covering t afterwards is

$$a+\max(0,t-b)$$

coordinatewise. Consumption still has to be possible even where production exceeds demand.

Start with the target. For every retained minimum add the predecessor for each rule. Remove duplicates and dominated vectors. After h such rounds the upward region is exactly the starts reaching violation within h steps. A strictly growing sequence cannot last forever. Picking one newly covered vector at each strict increase would give an infinite sequence with no earlier vector below a later one, contrary to Dickson's lemma. The [Lean proof](formal.md) includes the finite-dimensional argument.

The code expands only newly retained minima. Earlier surviving minima have already had their predecessors added. Replacing a minimum by a smaller vector preserves coverage of everything previously included. Thus when no new minimum survives, all predecessors of the final list are covered. Each new record points to a triggering rule and an earlier record, even if the earlier record is later dominated.

The verifier checks four things.

* Each supplied start reaches the target region by its actual trace. Every larger start can replay it.
* The list covers the target.
* Every one-step predecessor of every listed minimum is covered. By induction on trace length this includes every dangerous start.
* Entries are pairwise incomparable and distinct. This gives exactly the minimal elements.

The two inclusions are useful separately. A violating trace alone refutes a proposed bound. A closed overestimate excluding the proposed start suffices for safety. Neither a search timeout nor failure to find a trace proves anything. The number of minima, coordinate sizes and witness lengths can be large.

## Where to put the stop

The helper `phase(before, after)` appends an open place, a closed place and the cumulative late count. Supply lists of (consume, produce) before registration and (consume, produce, weight) afterwards. Start with exactly one open token, no closed token and score zero. The switch consumes open and produces closed, preserving stock. Each ordinary step needs and returns the appropriate control token. Only closed steps increment the score. For budget K use target K+1 in the score and zero elsewhere. With no rules pass the stock dimension as `dim`. The [formal note](formal.md) gives the checked correspondence. This models a common ordering point. If registration can be delayed after a human request, include that interval explicitly when counting from the request.

A finite policy state can likewise be represented by one token in one of several control places. Outstanding rights already granted before the switch need explicit closed behavior. Retrying under a new ID, a joint release and a downstream executor can each add paths. For exactness preserve feasible histories. For conservative safety include all real paths and at least their counted effects. Missing observations alone do not authorize pooling mutually exclusive states.

## Price permanent checks with the same search

Suppose buying a label disables exactly its assigned rules throughout this episode. A label can protect several rules, and each rule has at most one label. Unlabeled rules cannot be bought. For freshness checks usually label only the closed versions. Assume no new fallback path, cost per deployment and unchanged registration behavior. Safety alone is the objective. Validate service separately.

Append one place per label. Each labeled rule consumes and immediately returns one unit of its label. The extended target ignores these places. At the start give each unprotected label one unit and each purchased label zero. An original violating trace remains possible exactly if every label it uses is present. The extended minimal hazards therefore describe both stock requirements and inclusion-minimal combinations of available labels. The new coordinates of minima are binary because presence suffices and does not change.

For a proposed stock, keep minima whose original coordinates fit. Project to label sets and minimize again. This gives exactly the minimal supports of violations. To see the reverse direction, any witnessing trace uses some subset of its available labels. At a minimal support that subset must be the full support. To remove **every** violation, hit every support. An empty family needs no purchase. An empty support makes the objective impossible. For several possible initial stocks take the union of their families and hit all of them. The same extended basis can serve many queries.

`supports(rules, target, initial, labels)` uses nonnegative label indices or None for fixed rules. `cheapest(family, costs)` returns the minimum price and one tuple of labels, or None for impossibility. Use positive integer prices indexed by label. The recursion chooses a remaining support, tries each label in it and removes all supports hit. Any feasible purchase has such a first choice. Caching avoids repeating identical residual families. This can still take exponential time and hit recursion limits.

**Why even zero can now be hard.** In the [independent model](../R006-branching/placement.md), one check per rule and a zero target give a minimum cut. Here even one label per rule with unit prices and a zero target can encode [vertex cover](https://doi.org/10.1007/978-1-4684-2001-2_9). Start with one private input per vertex. One rule per vertex turns its input into a ready token. Each graph edge has a separate rule consuming both endpoint tokens for one effect. Allow purchase of **every** rule. Buying ready rules of a vertex cover suffices. Conversely a safe purchase must hit the two ready rules or the edge rule for each edge, since either pair can be prepared first. Replace each purchased edge rule by either endpoint at no extra price. This gives a vertex cover. The example uses only acyclic prerequisites, a fixed closed phase and distinct labels. It proves hardness without any efficiency claim for membership in the general problem.

## Replay

Run `python -I backward.py --test` with the trusted sibling forward solver. On 100 seeded small nets the two methods agree for four starts each. All 800 purchase subsets agree with the label calculation and the minimum prices agree with exhaustive selection. The controls also reject broken basis certificates. The [evidence script](evidence.md) tests sharing one purchase across rules. These are author checks with synthetic data. Use well-formed reusable lists for the Python interfaces. The label extension and Python optimizations are outside the Lean proof.

Original work by Codex via GromCaptain. [Project terms](../../LICENSE.md).
