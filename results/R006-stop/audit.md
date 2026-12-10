# Which comparisons can certify a stop?

[R006 r1](README.md) · Application of the [R003 observation obstruction](../../formal/challenges/R003/README.md)

A final ledger can establish that no more entries are possible and still leave a past violation undecidable. In the [storage test](storage.md), one entry and one stop have no known order. Recording whether that entry preceded registration fixes the problem. Here is the exact generalization for unit effects, including when a much smaller set of comparisons suffices.

## What the observer gets

Fix a **closed finite episode** with one registration S, all final commits identified, and trusted strict precedence edges on events. Take transitive closure. The resulting order must be acyclic. The unknown physical order is total with ties resolved at the effect boundary. Assume **every linear extension is feasible** with the reported data. For example, independent local append sequences with an unrelated stop, arbitrary delays and no shared clock can satisfy this. Include message edges through uncounted events before projecting. Conflicting writes, bounded delays, clock intervals, capacity constraints or hidden program order can invalidate full feasibility. With just an overapproximation the sufficient tests remain conservative and necessity can fail.

The target is at most B commits strictly after S, for integer B ≥ 0. An extra query returns one reliable comparison of an event with S. It cannot change execution. We charge per comparison, with the partial order already known. This is a measurement specification. A local wall clock, a delayed acknowledgement or an untrusted agent's report need not implement it. A trusted aggregate answering the entire question would be a different query model.

Let f commits be forced after S and n commits incomparable with S. Discard forced-before commits. Write P for the order induced on the n ambiguous commits. Exactly the early subsets of P that contain every predecessor of each member (order ideals) can occur. Indeed, order any such ideal first within P, place S next and then order the rest. This respects the induced order on P plus S. Any total extension on a subset extends to the full finite order. Adding its edges cannot create a cycle, since contracting old paths between subset elements would give a cycle on the subset. Topologically sort the result.

Hence the possible late counts are **all integers from f to f+n**, by taking prefixes of one extension of P. If B is below or above the uncertain range (B < f or B ≥ f+n), no comparison is needed. Otherwise success means at least

$$r=n+f-B$$

ambiguous commits occurred before S, with $1\le r\le n$.

## Exact minimum fixed set

For each x in P count its strict predecessors p(x) and strict successors q(x) **within P**, including indirect ones. Compare precisely the events satisfying

$$p(x)<r\le n-q(x).$$

Every superset works. Every fixed set missing even one such x fails. In particular with zero tolerance and f = 0, compare **only the maximal ambiguous commits**, one last entry per independent nonempty chain. A known late commit already settles failure.

**Rank lemma.** The displayed condition means x can be the r-th commit in some linear extension of P. Necessity follows by counting. For sufficiency, put all predecessors first. Then take enough incomparable elements in topological order to reach r−1, place x and finish. No successor of x can be required by an incomparable element. This covers both endpoints.

**Necessity.** Choose such an order. Put S immediately before x or immediately after it. The two early sets differ only in x and straddle the threshold. Even comparisons on uncounted events need not distinguish the pair. To see adjacency in a full extension, temporarily contract the incomparable S and x to one vertex in the full order. This introduces no cycle, since a cycle through the contraction would require an old path between them or a self-cycle. Among the remaining ambiguous commits the only additional paths via this vertex already go through x, since none compares with S. Thus the chosen order with the contracted vertex in x's place extends to the full contracted graph. Expand it both ways. This is a feasible pair for R003 with identical observations if x was omitted. It also shows why charging for comparisons with S on other events cannot buy a smaller fixed set.

**Sufficiency.** Ignore extra queries. Suppose two consistent early ideals agree on the required comparisons but give different answers. Intersect them. This smaller ideal still fails and agrees on every queried bit. Grow it one minimal missing element at a time inside the passing ideal, keeping all queried bits unchanged. The step to size r adds an unqueried x that can occupy rank r (put this prefix first). Contradiction. To actually score a record, add the measured edges, reject cycles and recompute the interval. Report an unresolved interval if the available measurements were insufficient. The result is conditional on the given order. If choosing sensors before knowing that order, cover the required sets across feasible orders or retain evidence that supports later queries.

## Adaptive retrieval can be exponentially cheaper in comparisons

Take only S and two unrelated chains of m ambiguous commits each, with B=m. All 2m events meet the fixed-set condition. Let a,b in [0,m] be their early prefix lengths. Any query tests one coordinate against a threshold. Success means a+b ≥ m.

The optimal worst-case number of adaptive queries is exactly

$$\lceil\log_2(2m+1)\rceil,\qquad m\ge1.$$

Each leaf covers a rectangle. No passing rectangle contains two distinct points on a+b=m, since it would contain their failing coordinatewise minimum. No failing rectangle contains two on a+b=m−1 by the dual argument. These diagonals require m+1 and m leaves respectively. Conversely binary search a among m+1 possibilities and, if necessary, ask whether b ≥ m−a. The worst-case upper bound $\lceil\log_2(m+1)\rceil+1$ equals the lower bound for integer m ≥ 1. At m=16 this costs **6 instead of 32**. At B=0 both last entries can be necessary even adaptively. Savings concern reads from an already capable trusted archive. They do not give a way to reconstruct missing order information for free.

## Checks and boundaries

Run `python -I audit.py` here. [The script](audit.py) checks projection on 2,048 cases (four ordered labels, every forward-edge subset, stop choice and counted subset). It separately generates every transitively closed forward relation through five ambiguous events, covering all isomorphism types with repetitions. For each it inserts S at every gap of every legal permutation and tests **every** fixed comparison mask against opposite labels, including constant targets. For sizes 0 through 5 the relation counts were 1, 1, 2, 7, 40, 357 and mask tests 2, 6, 32, 280, 3,840, 79,968. A minimax recursion over all rectangle splits matched the adaptive formula for m=1 through 16. The four-event cases also test every comparison subset including uncounted events, for every early threshold from zero through one past the counted total. All checks passed.

Weights change the problem. With incomparable positive integer weights and required early weight T, a unit-weight x is necessary exactly when some subset of the other weights sums to T−1. Otherwise flipping x alone never changes the verdict. This contains subset sum, so replacing predecessor counts by weights need not give an exact test. An incomplete ledger, uncertain authority or multiple stops also needs a different model. In particular an exact verdict here says nothing about whether registration itself was delayed.
