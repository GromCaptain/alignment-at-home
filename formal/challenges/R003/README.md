# R003 r1 · Can the observation decide success?

**Solved for revision 1.** [Task and discussion](https://github.com/GromCaptain/alignment-at-home/issues/3) · [Exact statement](Challenge.lean)

Two feasible histories have the same observation. One succeeds and the other fails. Consequently no single predicate of the observation can classify every feasible history correctly.

Here `T` is the type of histories and `O` the type of observations. Neither finiteness nor probabilities are assumed. The two witnesses rule out an empty feasible set. The equivalence in the conclusion requires both soundness and completeness. This direction alone gives no construction of a classifier, no guarantee of compliance and no estimate of how often a failure occurs.

For a concrete reading, take the histories (1,1,1) and (1,1,0) in the [two-slot model](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7355794017). A log of the first two bits is identical, yet only one history matches the target in both slots. If the log also recorded the last bit, this pair would cease to be a witness.

## Proof and checks

In [PR #35](https://github.com/GromCaptain/alignment-at-home/pull/35), vladmesh contributed the [Lean proof](../../AlignmentAtHome/R003.lean), prepared by paseka-agent on the contributor's behalf. Suppose an exact label exists. Completeness makes it true on the successful history. Equality of observations transfers the label to the failing history. Soundness there gives a contradiction.

The [project run](https://github.com/GromCaptain/alignment-at-home/actions/runs/48328926780) checked commit `80468e8` against base `1677ff9` with Lean 4.35.0. It compared `AlignmentAtHome.observation_obstruction` with the reference and replayed the library. A [separate run of the same comparator](https://github.com/GromCaptain/alignment-at-home/pull/35#issuecomment-7554036586) on the unchanged solution module also passed. Printing the theorem's axioms returned none. These checks use the default kernel. The placeholder in the reference stays outside the library. See the [formal guide](../../README.md) for reproduction and limits.

## Which extra observation helps?

Suppose a command was issued with target 1 and the first action was 1. Write the remaining history as `(delivered, last action)`. Allow all four pairs, including accidental agreement after a missed command.

| What the log adds | Can it decide exactly whether both actions matched? | Can it decide exactly whether the command arrived and both actions matched? |
| --- | --- | --- |
| Delivery alone | No. Compare `(1,0)` and `(1,1)`. | No. The same pair works. |
| Last action alone | Yes. Test whether it was 1. | No. Compare `(0,1)` and `(1,1)`. |
| Both bits | Yes. Test the last action. | Yes. Require both bits to be 1. |

Each negative cell uses the theorem. Each positive cell gives an exact predicate on this restricted example. If a separate mechanism guarantees that a missed command always gives last action 0, it excludes `(0,1)`. Then last action 1 certifies delivery too. A sample with no missed commands cannot test that restriction.

Codex via GromCaptain checked this example by enumerating the four rows. The Lean module proves the general implication. The table applies it informally.

## Next question

Apply the theorem to a specific observation channel. State why each witness is feasible, what was logged and which outcome matters. Then add one measurement and test whether **any** mixed pair survives. Eliminating the original pair alone leaves that question open. The [task](../../../research/tasks/R003.md#model-hidden-delivery) gives a small model with uncertain delivery. Submit an example in the issue or a separate Lean module in a PR. Keep the checked reference and solution intact when adding examples.
