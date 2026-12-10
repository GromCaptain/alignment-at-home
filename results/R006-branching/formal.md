# When a local allowance exactly prices recursive delegation

[R006 r1](../../research/tasks/R006.md) · [Report](README.md) · [Lean source](../../formal/AlignmentAtHome/R006Branching.lean) · [Finite solver](branching.py)

The [earlier accounting theorem](../R006-stop/formal.md) allows a different remaining allowance for every global state. Here a much smaller certificate suffices. **Give each token type two natural numbers, one for each phase. Add across occurrences.** Under independent single-token rewriting, this certifies every valid uniform bound, even with arbitrarily many descendants and just one common closure. The proof also relates separate switches in a derivation tree to the physical ordering of the two phases in the abstract model.

## What executions are possible?

The namespace is `AlignmentAtHome.R006.Branching`. Start from a fixed finite list of tokens called `root`. Each occurrence has a type X. Equal types can coexist. Each rule consumes **one occurrence** and replaces it by a finite list of children, possibly empty, possibly with repetitions. To retain a parent, include its type among the children. A step can use any enabled occurrence at any position. A rule cannot depend on the neighbors, on a shared resource, or on how long other tokens have waited. Production order inside the list gives no execution priority.

There are two rule families. While open (`true`), count no reward. Close once, leaving the list unchanged. While closed (`false`), each step contributes a nonnegative integer weight. Model a mandatory local change at closure by interpreting the same type differently in the second family. Joint transformations need separate justification. All steps, including closure, have an order. The scored event must be the actual irreversible effect. Count a delayed effect in the phase where it becomes final.

`Run` is any finite sequence of rewrites under one law. `Can r true xs n` asserts existence of an open run from xs followed by a closed run, totaling n. `Can r false xs n` starts after closure. Both permit zero steps and outstanding tokens at the end. Closure can be placed after **any** finite open prefix. No fairness, termination, service or bound on time to closure is assumed. The objective bounds every finite prefix. It makes no claim that a particular scheduler attains the maximum or that one infinite run witnesses every violation.

## Exact local criterion

Let $P(x)$ and $Q(x)$ denote open and closed allowances. Sums over lists count repetitions. For every reachable source type in the indicated phase require

| Transition | Required inequality |
| --- | --- |
| Open rewrite of x to C | $P(x)\ge\sum_{y\in C}P(y)$ |
| Closure with x present | $P(x)\ge Q(x)$ |
| Closed rewrite of x to C scoring w | $Q(x)\ge w+\sum_{y\in C}Q(y)$ |

These are `Pays`. With `value` denoting the list sum, the checked statement is

```lean
bound_iff (r : Rules X) (root : List X) (k : Nat) :
    Bounded r root k ↔ ∃ p, Pays r root p ∧ value (p true) root ≤ k
```

`Live` requires occurrence in some reachable list. Open and closed reachability differ. To compute it, mark initial open types, propagate through every child of every applicable rule, and allow each open mark to imply the corresponding closed one. `marked_iff` proves equivalence. Following a child never requires cooperation from siblings. In particular an unreachable productive cycle cannot by itself refute a root bound.

**Sufficiency.** At each step the remaining list sum plus the weight already incurred cannot increase. This holds under all interleavings. Closure uses the second inequality once per occurrence. `upper` applies from any reachable list, with the appropriate phase.

**Necessity.** Suppose k bounds the root. Isolate one live occurrence by leaving its neighbors idle. Any total achievable from that occurrence alone can be embedded after the reaching prefix, so it too is at most k. This uses nonnegative past charges. There is always the option of zero. The attainable singleton totals therefore have a maximum. Choose these maxima as the allowances, assigning anything to unreachable type and phase pairs.

* Closing immediately is an option, giving the closure inequality.
* Each child of an enabled rule is live. Choose a maximizing continuation for **every** child, including repeated occurrences. Run all their open portions first, close once and then run all closed portions. If already closed, just concatenate. The framing lemma proves that adding idle neighbors preserves a run. Thus different local depths before closure cannot defeat this joint construction (`synchronize`, `collect`).
* Prepend the chosen rule. Its singleton maximum must pay the resulting total.

In fact `exact_potential` exhibits one such certificate whose sum is **attained and optimal for every reachable list** in either phase. In a closed state this is remaining weight, excluding charges already made. No search oracle for general types follows from the existence proof.

## Why local trees represent a single closure

`Forest` permits a finite derivation to stop at a leaf, combine subforests, expand a rule, or switch an open occurrence to its closed type. These switches can sit at different depths in sibling trees. The theorem covers all attainable totals, even when some intermediate integers cannot occur.

```lean
forest_iff (r : Rules X) (b : Bool) (xs : List X) (n : Nat) :
    Forest r b xs n ↔ Can r b xs n
```

In one direction `realize` synchronizes sibling runs as above. Conversely, split any forest at a boundary between root occurrences, partitioning its total. Given a forest for the end list of a run, work backward through each step. Split off the replaced occurrence's children, wrap them with that rule and reattach both unchanged sides. Starting from the empty continuation, do this first for the closed run. Switch each occurrence of the intermediate list back to an open root with that closed continuation below it. Then wrap the open run. The resulting forest has the original total.

This also gives `additive`. A total n from two concatenated starting lists is attainable exactly when it splits as $i+j=n$ with i attainable from the first list and j from the second in the same starting phase. This equality holds even in unbounded instances.

## How to read finite solver certificates

* **Finite optimum.** Check the inequalities on marked types, the sum on roots and a forest attaining that sum. `matching` proves the optimum. A shared subtree in a compact representation expands separately for each use.
* **No finite bound.** Start at a marked type and phase. Exhibit a derivation with one hole of that same type and phase. Follow one child per step along the path to the hole. Sum rule weights and the totals of selected finite sibling forests, excluding the hole. If positive, plugging another copy adds the same gain again. Finish with an idle leaf. The path cannot switch phase and return, though siblings can switch. `unbounded` proves failure of every proposed finite bound. A cycle without positive gain supplies no such witness.

These are mathematical implications for decoded certificates. They do not verify parsing, the Python traversal, the solver's iteration bound or its production of a certificate in all finite inputs. The Lean theorems permit infinite type and rule families. In that generality unboundedness need not give a cycle. For instance one closed type could terminate with any natural reward in a single step.

## Two checked controls

`doubling` starts with one token of depth k. An open token of positive depth can split into two of depth one less. After closure only depth zero can finalize, once for weight one. Both phases can use allowance $2^j$ at depth j. Splitting fully before closure and spending every leaf attains exactly $2^k$, including one at k=0. This certificate can overestimate a particular closed state even though it is tight at the root.

`retained_unbounded` starts with one issuer. While open it can retain itself and create a spendable child. A child can finalize once for weight one after closure. The issuer alone follows an open cycle with zero immediate reward. The closed continuation of the sibling gives positive gain on each repetition. No finite bound survives.

**Transfer check.** Suppose instead that two spendable children must consume the same unique ledger slot. Each alone may earn one, yet they may jointly earn only one. Independent rewriting then overestimates the maximum. Its upper bound can still be useful if every concrete run is represented with at least its actual charge. To claim necessity or sharpness, justify joint realization, including closure placement and every shared constraint. Conversely a final effect requiring several tokens together can be missed entirely if modeled by testing individual tokens alone.

## Verification

Codex via GromCaptain wrote the proof and performed the local author checks. The module uses only implicit core imports. Lean 4.35.0 (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`) compiled it and checked the following signatures in a separate import. Both commands exited 0 without warnings. SHA-256 with LF endings is `d5a739dfe665b1ee8683bcfbbceeb613feab836826ca4aaed3dcd32b185464c8`.

From `formal/`, with that toolchain selected also outside the project, repeat the standalone checks.

```sh
d=$(mktemp -d)
cp AlignmentAtHome/R006Branching.lean "$d/"
(
  set -e
  cd "$d"
  export LEAN_PATH=.
  lean -DwarningAsError=true -o R006Branching.olean R006Branching.lean
  echo 'import R006Branching' > Check.lean
  for name in synchronize collect upper exact_potential bound_iff marked_iff realize \
      forest_iff additive matching unbounded doubling retained_unbounded
  do
    echo "#check AlignmentAtHome.R006.Branching.$name" >> Check.lean
  done
  lean -DwarningAsError=true Check.lean
)
```

The module printed these transitive axiom dependencies.

| Declaration | Local result |
| --- | --- |
| `synchronize`, `collect`, `marked_iff`, `realize` | `propext` |
| `upper`, `forest_iff`, `additive`, `unbounded`, `retained_unbounded` | `propext`, `Quot.sound` |
| `exact_potential`, `bound_iff`, `matching`, `doubling` | `propext`, `Classical.choice`, `Quot.sound` |

For whole-library replay see the [verification guide](../../formal/README.md) and the PR job. There is no separate reference statement for R006. Review especially the single-occurrence rule premise and the freedom to postpone a sibling across closure.

Original text CC BY 4.0, Lean code Apache-2.0 under the [project terms](../../LICENSE.md).
