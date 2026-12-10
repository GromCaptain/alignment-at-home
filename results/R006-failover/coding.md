# How much evidence must survive?

[Emergency takeover](README.md) · [Calculations](coding.py) · [Static rate proof](rate.md)

Consider m genuine request IDs. The old recipient can no longer act. Any subset D may already have appended once. These effects still count. While service is authorized, a successor chooses which IDs to append once, with no further feedback about D. Let B be its estimate of which IDs to **skip**. It incurs duplicates on $D\setminus B$ and omissions on $B\setminus D$. Fix hard integer caps d and o respectively. No probabilities enter this contract. For strict service and uniqueness set both to zero.

Charge fixed-width bits of all surviving information about D. IDs, the decoding rule and the possible input family are known in advance. Count any history-dependent routing, auxiliary state or surviving side information. Assume the stored data really reflect the final effects, even at the crash cut. Establishing that premise can be much harder than encoding them.

**Design decision.** A completed batch can admit a much shorter description than a summary that must remain valid when merged with another overlapping report. With multiple loss-prone stores, arbitrary canonical summaries of the latter kind cannot beat placing individual completion bits on selected stores, measured by total fixed width. The proof gives the placement from any proposed scheme. Both results concern information, without a write protocol.

## One summary that can absorb overlapping updates

Suppose the stored state h(D) depends only on D and obeys

$$h(A)=h(B) \Longrightarrow h(A\cup C)=h(B\cup C)\quad\text{for every }C.$$

This follows if an exact summary of a union can be computed from the two summaries, even with repeated or overlapping evidence. Conversely replacing either operand by an equal summary preserves the result, so union induces a well-defined merge on reachable states. Ordinary bitmaps with bitwise OR satisfy this. The restriction need not hold for order-dependent logs, disjoint-only shards, fresh recoding with access to full data, or schemes allowing occasional errors.

The exact required width is

$$\max(0,m-d-o).$$

**Lower bound.** Write U for the full ID set. Pick an inclusion-minimal T with h(T)=h(U). A common decision must work for both histories. On every ID in U outside T it either duplicates in U or omits in T. Thus at most d+o such IDs exist.

Every subset of T must have a different summary. Otherwise take two equal-summary subsets differing on i. Add all of T except i to both. This equates the summary of T with that of T minus i, contradicting minimality. So the state space contains at least two to the power |T| possibilities. This is a fixed-width bound even if some histories almost never occur. See the [Lean note](formal.md) for the checked finite statements.

**Attainment.** Track precisely that many individual completion bits. Among the remaining IDs retry up to d and skip the rest, at most o. This is a design that deliberately spends error allowances. A duplicate-sensitive task may require d=0 throughout.

## Several stores and arbitrary allowed survivor groups

Each store s has its own function h_s with the property above. Every surviving store used at takeover has incorporated the **whole** true D into its own summary, with the same cut at every store. Fix any nonempty family of allowed survivor groups G. Every D is possible with every such group. Apart from group identity and public parameters, only the counted summaries inform the decoder. The decoder sees which stores survived. The cost is the sum of widths across all stores before loss.

**Exact reduction.** Find sets of tracked IDs $T_s$ minimizing $\sum_s |T_s|$ subject to

$$\left|U\setminus\bigcup_{s\in G} T_s\right|\le d+o\quad\text{for each allowed }G.$$

The minimum is the optimal total cost, even among nonlinear summaries satisfying the union condition. In fact one can replace any feasible scheme without increasing **any individual width**.

For necessity pick a minimal T for the full summary at each store, independently of other stores and the survivor group. The injectivity argument charges its size to that store. For a fixed group, the union W of its selected sets has exactly the full summary on every surviving store. Indeed $T_s\subseteq W\subseteq U$, so adding W to the equal summaries of $T_s$ and U gives equality. Histories W and U must share a decision in this group. Their difference gives the constraint. For sufficiency store the indicated bits. For each realized group, reconstruct the covered IDs and split the uncovered IDs between the two error allowances. This also proves optimality under individual capacity limits or nonnegative linear storage prices.

**Consequences.**

* With any f of n stores lost, f < n, and zero errors, each ID needs f+1 copies. For three stores and one loss this costs 2m. Outside the merge restriction, for even m one can store two halves and their XOR. Any two recover everything at total cost 1.5m, optimal by summing the three pairwise information bounds. Parity on overlapping updates cannot in general be merged from the parities alone.
* Allow just one error in total (d+o=1), with four stores and any two lost. At m ≥ 6 the exact optimum is **3m−6**. Put one ID on each of the six distinct pairs and all remaining IDs on triples. To beat three copies per ID, storing an ID on zero, one or two stores saves three, two or one bits. It consumes the one allowed loss in six, three or one failure pairs respectively. Each bit saved thus costs at least one of the six available losses. This matches the placement. Two separately tolerable missing IDs cannot share the same failing pair.
* For other small sizes the [script](coding.py) searches placements. Start at f+1 copies per ID. Try each cheaper subset, subtracting one from every failure set's remaining allowance that contains it. Memoize by IDs left and the vector of allowances. Stopping assigns all remaining IDs f+1 copies. More copies cannot help. This exhausts the possibilities. The number of failure sets limits the method.

**Corrupted reports, strict case.** For nonnegative integers b and f with f < n, suppose up to b of the surviving named stores may report arbitrary strings, with no way to detect which. Zero errors need exactly $(2b+f+1)m$ total bits when $2b+f<n$ and m is positive. Two different histories agreeing on any n−f−2b stores would be confusable. Lose f of the others and split the remaining disagreements into two sets of at most b. The same received vector can then arise in either history. Thus every n−f−2b group must distinguish all histories, and the previous reduction forces at least 2b+f+1 copies per ID in the corresponding placement. Actual repetition that many times and majority per ID attain the bound. If $2b+f\ge n$ even two histories are confusable. This assumes one common true cut at the honest stores, fixed identities and no extra authenticated evidence. It protects the recovery decision against bad reports only. A writer that can itself bypass the effect boundary presents a different problem. For positive error caps, pairwise compatibility alone can fail to give a common decision. For example take four IDs, all two-ID histories and d=o=1. For any pair one can skip two IDs hitting both histories. No fixed mask works for all six. If it has size at most two, some history avoids it. If larger, some history leaves at least two skipped IDs missing.

**Boundary.** A stale survivor may never have seen a final write. No number of bits reserved for its summary solves that by itself. A trustworthy atomic record, a protocol establishing the same cut, or a model of stale evidence is needed. The theorem supplies a lower bound and matching representation conditional on delivery. It is not a fault-tolerant replication algorithm.

## One final encoding without the union condition

Here an encoder sees the entire final D and can send an arbitrary label. Each label names a decision B. A code is exactly a cover of the Boolean cube by sets of D satisfying both caps around their respective B. Given a cover, pick any covering label. Given a successful decoder, its labels form a cover. With d=0 this is the one-sided covering problem of [Cooper, Ellis and Kahng](https://arxiv.org/abs/math/0309081v1). The [separate derivation](rate.md) gives rigorous finite bounds within a logarithmic number of bits and the limiting rate for two proportional caps.

For six IDs and d=o=1, **three bits suffice** while a union-compatible summary needs four. Number IDs by bit positions starting at zero. Use six possible skip masks in decimal, 7, 56, 1, 31, 6, 39. Choose the first satisfying both caps. The script tests coverage directly. Six labels are necessary. Suppose five suffice (pad if needed). The empty and full histories require two centers of sizes at most one and at least five. Neither covers a size-three history. Of the remaining three centers at least two must have size three, since each such center covers ten of the twenty middle histories and every other size covers at most four. Now consider the size-two and size-four layers, each with fifteen histories. On each layer the two extreme centers together cover at most five, and the two size-three centers add at most three each. The last center must cover at least four on **both** layers. Only a size-three center can reach both and it covers just three on each. Contradiction. The example can be repeated on disjoint six-ID batches.

| m | d | o | Proven interval for static minimum bits | Exact union-compatible bits |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 0 | 10 | 61–72 | 90 |
| 100 | 10 | 10 | 30–41 | 80 |
| 100 | 25 | 25 | 1–13 | 50 |
| 500 | 50 | 50 | 143–157 | 400 |
| 1,000 | 10 | 20 | 810–825 | 970 |

The static upper bounds need no efficient decoder and may require enormous codebooks. They are benchmarks for what a trusted encoder at an already established cut could achieve. In an emergency, the complete data needed to compute that label might disappear first. In particular these numbers cannot replace the [planned handoff width](../R006-handoff/size.md), which has a different reply interface, reachable histories and timing.

## Replay and related techniques

Run **python -I coding.py** here with Python 3.10+ and the standard library. The table uses exact integer arithmetic. On CPython 3.12.2 the script also returned 5, 10, 12 and 30 total bits for m=3, 5, 6 and 12 in the four-store example. It separately enumerated all partitions of the eight histories on three IDs, retained 61 satisfying the union condition and tested every ordered pair as two stores, all d,o from 0 to 3, and loss of zero or one store. For every observable label it intersects the acceptable decision sets. Minimum total widths agreed with the placement algorithm. Volume counts were checked against direct enumeration through six IDs. Floating-point rate values and a grid comparison are diagnostics only.

The exact union condition is stronger than many uses of [mergeable summaries](https://doi.org/10.1145/2500128). It requires a canonical result even under overlap. The subset argument uses an irredundant generating set in a join semilattice. The multi-store conclusion here uses the common recovery decision on W and U. No novelty claim is needed for the algebra or the coding methods.
