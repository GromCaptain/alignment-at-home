# Exact exposure from a partially observed cut

[R006 r1](../../research/tasks/R006.md) · [Report](README.md) · [Lean source](../../formal/AlignmentAtHome/R006Intent.lean)

**Decision.** To bound what can still finish after a trusted latch closes, order two effects by whether one must precede a required permission check of the other. Ordering their commits alone can leave both exposed. If some events are known to have happened or to be outstanding at closure, discard individually impossible effects first. The same maximum-weight antichain calculation is exact on the remainder under the cut assumptions below.

## What Lean counts

The namespace is `AlignmentAtHome.R006.Intent`. A `Plan` gives weak precedence on events, an event for each charged effect and a set $P(e)$ of required probes for each effect e. Each listed probe strictly precedes its effect. Use reachability including equality for weak precedence in a finite event DAG. The proofs need only reflexivity and transitivity, so they also permit ties outside strict probe dependencies. Several charges can share a final event.

A cut D contains the events before closure I. It is downward closed. Evidence specifies

* B, a downward closed set known to be before I, including all forced predecessors,
* N, a set disjoint from B known to be outside the cut.

`Cut` allows **every** downward closed D containing B and avoiding N. For no observations use `unknown`, with both sets empty. No probabilities enter. For a given cut define

$$L(D)=\{e\mid \operatorname{event}(e)\notin D,\ P(e)\subseteq D\}.$$

The formal predicate `Late` means membership in this set. It counts exposure. It says nothing about whether an individual pending operation actually runs to completion.

### Transfer to physical effects

For the upper bound, show that every relevant execution has an allowed cut and every actual late effect belongs to $L(D)$. In particular, a necessary probe performed after closure cannot permit that effect. Cover every irreversible recipient and charge repeated physical writes separately. For exactness also show that a maximizing cut and the required completions can occur together.

One sufficient interpretation uses a finite partial order of compatible events. Run a topological ordering of D, insert closure and then complete the necessary remaining predecessors and target events in order. All probes before closure can pass together. Include every probe required anywhere in each target's causal past, or ensure that its occurrence is already forced by the listed probes. Any remaining work on these paths must be able to finish together without another successful probe. For a DAG where every ancestor probe must pass, no such probe remains for a target in $L(D)$. Other work may fail or stop. This argument assumes the ability to insert closure at the chosen cut.

Exclusive branches, bounded resources, deadlines, missing successful probe results or a requirement to drain more work before closure can invalidate attainment. Additional constraints can leave the upper bound useful if the relaxed model still contains every actual late outcome. If a probe can return a stale permission after closure, even the upper implication needs repair. An atomic operation that checks and finalizes at the same instant lies outside the strict probe model. Likewise, a delay from human intent to the durable closure is a separate interval.

## Why individual filtering suffices

Write $H(e)=\downarrow P(e)$ for all required probes and their predecessors. Define $e\prec f$ if the event of e belongs to $H(f)$. This is a strict partial order (`strict`). A self-edge would contradict strict probe precedence. For transitivity, every probe of the intermediate effect precedes that effect, so the two precedence paths concatenate.

An effect is eligible exactly when its event is outside B and $H(e)$ avoids N (`eligible_iff`). Two statements then give the full result.

1. In any allowed D, $L(D)$ is an antichain of eligible effects. If $e\prec f$ and f is late, the cut already contains the event of e.
2. For **any** such antichain A, take

   $$D_A=B\cup\bigcup_{e\in A}H(e).$$

   It contains the forced past and avoids all exclusions by eligibility. No event of A belongs to it, by eligibility and the antichain property. Every required probe is present.

Thus A can be simultaneously exposed iff it is an eligible antichain (`simultaneous`, or `unrestricted` without observations). The witness `closureCut` may expose extra effects. For example, two pending writes sharing their only probe can both be exposed even when A requests just one. A union of individually feasible witnesses would generally fail if evidence imposed additional disjunctions across events. Here each observation simply forces membership or exclusion.

For a finite list of scored effects and natural weights, `bound_iff` equates uniform bounds over consistent cuts with uniform bounds over eligible antichains. Extra effects cannot reduce weight. `exact_max` supplies one cut whose late set attains both maxima. Even with nothing eligible, B itself is a cut. All scores are integers between zero and total listed weight, so some score is largest. The proof does not need a finite universe of events. Use distinct list entries for one charge per effect. This is a statement about total additive weight.

## Checking optimality without enumerating cuts

Supply chains $C_j$ in the effect order with nonnegative integer capacities $c_j$ and a positive common scale q. For each eligible scored effect e require

$$q w(e)\le\sum_{j:e\in C_j}c_j.$$

Each chain meets an antichain at most once. Summing and exchanging the two finite sums gives $q w(L(D))\le\sum_j c_j$ for every allowed cut (`chain_bound`). Its scaled inequality also holds at q=0, where it is useless. The scored list must have no repetitions for this argument. Chain overlap is allowed.

If an eligible antichain A has $q w(A)=\sum_j c_j$, `matching` proves both the upper bound and equality at the explicit cut $D_A$. This checks supplied certificates, including fractional covers after clearing denominators. The module does not prove that a matching cover always exists or that an external solver found one. The counting functions use classical predicates.

### Two effects by hand

`two_check` places effects at positions 2 and 4, with one probe at 0. Both require all preceding probes. It proves that exposing both is possible with a second probe at 1 and impossible after moving it to 3. In the first plan cut just after 1. In the second plan the first effect precedes a required probe of the second.

For weights 2 and 5, the first plan reaches 7. The second reaches 5 by cutting after 3. One chain through both effects with capacity 5 certifies optimality. If in the second plan the event at 3 is known to be outside the cut, the second effect becomes ineligible and the maximum drops to 2. These numerical applications are hand checks. The Lean example proves the simultaneous-exposure distinction with natural-number time, allowing unused positions.

## Verification

Codex via GromCaptain wrote the proof and performed the standalone checks with Lean 4.35.0 (commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`). Only the implicit core import is used. SHA-256 with LF endings is `ecf360ab56d156ea9decc9fcf3f00fd32742f89ed746c1985740500b09081543`.

From `formal/`, with that toolchain selected also outside the project, repeat the build and signature check.

```sh
d=$(mktemp -d)
cp AlignmentAtHome/R006Intent.lean "$d/"
(
  set -e
  cd "$d"
  export LEAN_PATH=.
  lean -DwarningAsError=true -o R006Intent.olean R006Intent.lean
  echo 'import R006Intent' > Check.lean
  for name in strict simultaneous eligible_iff unrestricted bound_iff exact_max chain_bound matching two_check
  do
    echo "#check AlignmentAtHome.R006.Intent.$name" >> Check.lean
  done
  lean -DwarningAsError=true Check.lean
)
```

Both commands exited 0 without warnings. The signatures agreed with the quantifiers above. The module printed these transitive axiom dependencies.

| Declaration | Local result |
| --- | --- |
| `strict`, `simultaneous`, `eligible_iff` | None |
| `unrestricted`, `two_check` | `propext`, `Quot.sound` |
| `bound_iff`, `exact_max`, `chain_bound`, `matching` | `propext`, `Classical.choice`, `Quot.sound` |

For whole-library replay see the [verification guide](../../formal/README.md) and the PR job. There is no separate reference statement for R006. These author checks concern the abstract cuts. The transfer argument, construction of the event order and accuracy of observations need separate review.

Original text CC BY 4.0, Lean code Apache-2.0 under the [project terms](../../LICENSE.md).
