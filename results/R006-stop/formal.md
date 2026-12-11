# What the stop bound requires

[R006 r1, option B](../../research/tasks/R006.md#b-composition-lemma) · [Lean source](../../formal/AlignmentAtHome/R006.lean) · [Report](README.md)

The proof gives two tests for a proposed delegation protocol. To **rule out** a bound, find enough disconnected work that could still finish after a hidden registration. To **establish** a bound, assign a remaining allowance to each reachable state and show how each final effect spends it. A protocol can pass this second test without storing an explicit counter.

## What matches across a hidden stop?

In the source, `step s n t` permits a transition from state `s` to `t` with `n` new final effects. `Run` adds these counts along any finite path, including an empty path. `Bounded step s k` says every such path from `s` costs at most `k`. Put enough history into the state that allowed transitions can be concatenated. Count every final write even if its acknowledgement is lost. A compensating write cannot deduct a past effect.

Take two transition systems. Restrict the first to work possible during disconnection without registration. Start the second immediately after registration. Choose a relation pairing the initial states. For **each** related pair and **each** enabled first-side step, `Sim` requires some finite second-side continuation with the same count ending in another related pair. Internal steps may differ. Induction concatenates the witnesses (`replay`). It follows that

```lean
offline_bound (sim : Sim step after rel) (r : rel s t)
    (safe : Bounded after t k) : Bounded step s k
```

For example, pair states agreeing on all disconnected workers, their accessible messages, and the final recipient. If registration leaves those unchanged, notification can wait throughout the finite path and all chosen steps depend only on that shared part, replay the same steps. A recipient that consults a live stop register can break the match even if both workers see identical logs. Check deadlines, shared capacity, randomness and the reachability of the paired cut. Two separate paths of length one need a **joint** path to force two late effects. The lemma transfers possible counts. It supplies neither probabilities nor fairness.

## A complete test on full states

For any one transition system and cut state `s`, the result is

```lean
budget_iff (step : S → Nat → S → Prop) (s : S) (k : Nat) :
    Bounded step s k ↔ ∃ p, p s ≤ k ∧ Pays step s p
```

Here `p` maps full states to natural numbers. On each edge from a reachable `t` to `u` with count `n`, require `n + p u ≤ p t`. Adding these inequalities along a path retains the unused allowance at its endpoint (`account`).

Conversely, from any reachable state, future counts contain zero and are bounded by `k`, since each continuation extends a path from the cut. This set of integers has an attained maximum even for infinite branching. Use that maximum as `p` there and any value off the reachable set. Prepending an edge to a maximizing continuation proves its inequality. The least-allowance statement is a paper corollary, as [review point N3](../R006-review-vladmesh/README.md) notes. Apply `account` for any paying allowance to a maximizing continuation from a reachable state. The terminal allowance is nonnegative, so the starting allowance covers that maximum. There is no separate Lean declaration for minimality. A history-dependent protocol may need the full history as state. This existence argument gives no efficient way to compute allowances, split them among workers or recover them from operator logs.

## A concrete accounting model

`Edge k` stores a stop bit and one location per outstanding right in a list. A location can name a queue, worker, or in-flight message. Equal locations can hold multiple rights. The model allows arbitrarily many moves, any depth of delegation and arbitrary choice of the next enabled operation.

| Transition | Meaning |
| --- | --- |
| `register` | Set the bit irreversibly, preserving outstanding rights. |
| `online` | Finalize one effect atomically with a live open check. |
| `issue` | While open and below cap, add one right. This tests the true stock. A conservative implementation can refuse more often. |
| `move` | Change one location. Model delayed delivery by moving into transit, then moving out. |
| `drop`, `spend` | Remove one right. Only spend finalizes an effect. |
| `idle` | Leave this abstraction unchanged, as for a duplicate request returning an old result. |

`stock_cap` preserves the cap from an initially bounded list. After registration, `frozen` proves that the bit stays set and the number finalized plus remaining stock never exceeds stock at registration. Conversely, `spend_all` can spend the entire list in this abstraction. Thus

```lean
exact_at_cut (k b : Nat) (xs : List L) :
    Bounded (Edge k) ⟨true, xs⟩ b ↔ xs.length ≤ b
```

`from_empty` derives the cap bound after any open prefix from empty stock followed by registration. `fill` reaches every admissible list. With even one possible location, a list of length `k` witnesses sharpness. At cap zero, `strict_control` exhibits a completed online effect followed by registration. A positive cap relaxes the original zero target. Existence of completion gives no eventual-service theorem.

For transfer to an implementation, match **each concrete transition** to an abstract path preserving the count and related state, in the direction of `offline_bound` with the implementation first. Alternatively prove `Pays` directly. In the [queue search](queues.md), shared, cached and move start with zero, two and one rights respectively. Use the holder or transit as the location, map each append to online or spend and erase reply handling. Copy would require adding a right while stopped. One must count independently usable copies, even if they have the same identifier. A read before an unguarded later write also fails to implement online. Count any outstanding permission across that gap.

An upper bound can transfer even when the abstract maximizing path is infeasible. A concrete recipient may need a delivered message, have no work left, or reject an expired right. The exact lower witness then needs a separate concrete run. No refinement of code, persistence mechanism, clock or network is machine checked here.

## Verification

Codex via GromCaptain wrote the proof and checked the module locally with Lean 4.35.0 (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`). The file uses only implicit core imports. SHA-256 with LF endings is `a33d79f96f2049bbe40d310796679852135f05562559b481654480add27e9cad`. From `formal/` with the pinned toolchain, replay the module alone in a temporary directory.

```sh
d=$(mktemp -d)
cp AlignmentAtHome/R006.lean "$d/"
(cd "$d" && lean -DwarningAsError=true -o R006.olean R006.lean)
```

With Elan, select the pinned version explicitly outside the project. Compilation exited 0 without warnings. A second temporary copy with `#check AlignmentAtHome.R006.<name>` appended for each declaration below confirmed the elaborated signatures. The source prints transitive axioms.

| Declaration in `AlignmentAtHome.R006` | Local output, grouped |
| --- | --- |
| `offline_bound`, `strict_control` | No axioms |
| `budget_iff` | `propext`, `Classical.choice`, `Quot.sound` |
| `frozen`, `exact_at_cut`, `from_empty`, `fill` | `propext`, `Quot.sound` |

These are author checks of this module. Consult the [library verification procedure](../../formal/README.md) and the PR job for whole-library replay. There is no separate reference statement for R006. A useful review would try to match the actual irreversible effect and every recovery transition to the abstraction.

Original text CC BY 4.0, Lean code Apache-2.0 under the [project terms](../../LICENSE.md).
