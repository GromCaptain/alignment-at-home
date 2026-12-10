# What the recovery proofs establish

[R006 r1](../../research/tasks/R006.md) · [Report](README.md) · [Lean source](../../formal/AlignmentAtHome/R006Recovery.lean) · [Storage argument](coding.md)

**Decision.** If the old recipient vanishes, first ask which histories can still produce identical evidence at the final writer. Even two such histories can rule out a service guarantee. If overlapping updates must merge into a canonical summary, one can also bound how many bits of evidence must survive, without enumerating all failure schedules.

## One lost reply over an unbounded execution

`lost_reply` uses the [earlier simulation lemma](../R006-stop/formal.md). Count every new physical append for one ID. In state s the ID is still owed. In t it already appended and a second append violates uniqueness. Require the following.

* The supplied relation pairs s and t. At **every** related pair, each step on the s side can be matched on the t side by some finite path with the same new count ending at another related pair.
* There is at least one fair no-stop path from s. Every such path eventually has a positive step for this ID. Paths have infinitely many transitions. Include stuttering for a terminal state if termination is possible.

Then `¬ Bounded other t 0`. Some finite continuation on the already-served side appends again. Take a fair first-side path through a positive step and replay just that prefix. No fairness transfer is needed because uniqueness is required on every prefix. The proof allows perfect exclusion of future old writes. It needs no new write by the old recipient.

The application must establish both reachable histories, what the edge labels count, the fairness interpretation and continuing availability of the matching inputs. A common initial log alone cannot justify replay. A later authoritative recipient lookup or a transaction that suppresses a duplicate at finalization can break matching. The [earlier lost-store example](../R006-handoff/README.md#why-a-missing-recipient-is-harder) explains when these distinctions matter. This argument concerns repeats over the entire history. A repeated entry could be the first entry after a stop.

## Exact decisions for a pair or complete uncertainty

The remaining theorems use a separate closed batch model. Fix m distinct authorized IDs with at most one past append each, no intervening stop and no further old effects. A recovery decision is executed exactly, once per chosen ID. `Bits m` is a Boolean vector. In history X the set bits already appended. In plan B the set bits will be **skipped**. Thus B is the complement of the retry set. Write

$$g(X,Y)=|X\setminus Y|.$$

This is `gap X Y`. Duplicates are $g(X,B)$ and omissions $g(B,X)$. Let d and o be the two integer caps, respectively, in **each** history. There is one common plan for all histories under consideration.

| Feasible hidden histories | Common plan exists exactly when | Lean |
| --- | --- | --- |
| X and Y | $\max(g(X,Y),g(Y,X))\le d+o$ | `pair_iff` |
| Every subset of m IDs | $m\le d+o$ | `full_iff` |

For necessity apply the directed triangle inequality through B. For sufficiency on a pair, settle agreements correctly. Each ID in X alone costs either one duplicate in X or one omission in Y. Split these charges across the allowances. The opposite direction has separate allowances. For all subsets, the full and empty histories simultaneously maximize the respective errors for every fixed plan.

**Boundary check.** With three histories consisting of three different singletons, d=0 and o=1, every pair passes. Any plan avoiding duplicates in all three must skip all three IDs, omitting two. Pairwise necessity survives for a general family (`common_plan`). Sufficiency needs more structure.

### Expected counts under a shared lottery

`random_pair_iff` and `random_full_iff` allow a list of n equally likely plans with repetitions. Use $n>0$ for the probability reading. In these two statements d and o are integer caps on **sums across tickets**, hence expectations at most $d/n$ and $o/n$. Multiply the left sides of the table by n. The resulting tests are again necessary and sufficient. The n=0 case in the source is just an empty sum.

Sum the triangle bound ticket by ticket. Conversely the proof allocates each disagreement direction's total budget across tickets, constructs a plan for the first ticket and inducts on the remaining list. For full uncertainty the same two extreme histories suffice on every ticket. This covers finite rational lotteries with a common distribution across histories. A one-ID fair coin permits expectations of one half each, yet either decision fails one of the zero-error requirements in some history. These statements concern expected counts. The [adaptive evidence calculations](evidence.md) use additional observations and different objectives.

## Exact width with overlapping updates

`Stable h` requires equal summaries to remain equal after union with any common batch. `Works` requires both hard caps for all histories, using only the summary to decide. Width w counts all surviving history-dependent bits. The central statement in namespace `AlignmentAtHome.R006.Recovery` is

```lean
width_iff (m w d o : Nat) :
    (∃ (h : Bits m → Bits w) (plan : Bits w → Bits m),
      Stable h ∧ Works h plan d o) ↔ m ≤ w + d + o
```

In particular, at zero errors all m bits are necessary. If $d+o\ge m$ a constant summary suffices. `bitmap` proves attainment even with bitwise OR as merge. Keep a prefix, pad if necessary, and apply the full-uncertainty decision to the remaining coordinates.

For necessity the formal proof picks a **minimum-size** T with the same summary as the full universe U. If subsets X,Y of T have equal summaries, add $T\setminus X$ to both. This equates T with a set smaller by $g(X,Y)$, forcing that gap to vanish. Reverse X and Y to get equality (`distinguishes`). Lean enumerates Boolean vectors, proves the injection needs at least $|T|$ bits, and proves that every superset of T has the full summary (`interval`, `support_set`). The gap from U to T is at most d+o by the common decision.

**Several stores.** `placement` selects such sets within each store's width **before** quantifying over survivor groups. Suppose histories indistinguishable within a group have directed gap at most d+o. This follows by `common_plan` when their joint summary supports a common decoder. For every W containing all that group's selected sets, Lean proves

$$m\le |W|+d+o.$$

Take their union as W. This gives the necessary coverage inequality for each group at once. The converse construction for multiple stores, the placement optimization and the comparison with unrestricted encoding are [paper arguments and computations](coding.md). The machine proof covers the stated lower implication and the complete single-summary characterization. None verifies that actual stores have incorporated the effects at a common cut.

## Verification

Codex via GromCaptain wrote the proof and performed the local checks. The module imports only [R006](../../formal/AlignmentAtHome/R006.lean), which uses Lean core. With Lean 4.35.0 (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`), from `formal/` build both modules in a fresh directory. If using Elan, select the pinned version there too.

```sh
d=$(mktemp -d)
mkdir "$d/AlignmentAtHome"
cp AlignmentAtHome/R006.lean AlignmentAtHome/R006Recovery.lean "$d/AlignmentAtHome/"
(
  set -e
  cd "$d"
  export LEAN_PATH=.
  for module in R006 R006Recovery
  do
    base=AlignmentAtHome/$module
    lean -DwarningAsError=true -o "$base.olean" "$base.lean"
  done
  echo 'import AlignmentAtHome.R006Recovery' > Check.lean
  for name in lost_reply pair_iff random_pair_iff full_iff random_full_iff \
      distinguishes interval support_set placement common_plan bitmap width_iff
  do
    echo "#check AlignmentAtHome.R006.Recovery.$name" >> Check.lean
  done
  lean -DwarningAsError=true Check.lean
)
```

Both builds and the separate signature check exited 0 without warnings. The hashes use LF line endings.

| Module | SHA-256 |
| --- | --- |
| R006 | `a33d79f96f2049bbe40d310796679852135f05562559b481654480add27e9cad` |
| R006Recovery | `9913aa907fc196d8cd15356e1ce5dd54674437e7f0fb3fdfb9e6327399a14c17` |

The module prints transitive axioms. The local output grouped by dependencies was

| Theorem | Axioms |
| --- | --- |
| `lost_reply`, `distinguishes`, `interval`, `common_plan` | `propext`, `Quot.sound` |
| `pair_iff`, `random_pair_iff`, `full_iff`, `random_full_iff`, `support_set`, `placement`, `bitmap`, `width_iff` | `propext`, `Classical.choice`, `Quot.sound` |

For whole-library replay see the [verification guide](../../formal/README.md) and the PR job. There is no separate reference statement for R006. Review the matching hypothesis and all sources of surviving side information before transferring the proofs to an implementation. The temporal and batch models are separate. No formal reduction verifies a particular ledger protocol, fairness assumption or observation channel.

Original text CC BY 4.0, Lean code Apache-2.0 under the [project terms](../../LICENSE.md).
