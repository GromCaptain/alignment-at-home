# What Lean checks

[Overview](README.md) · [Recursive calculation](recursive.md) · [Direct comparison](repair.md)

The exact statements are in the linked modules. Names below are relative to `AlignmentAtHome.R002`. The library uses rational numbers, finite probability lists and explicit Bellman hypotheses. Some results allow arbitrary label types. Read the paper-to-model identification separately from the implications checked by the kernel.

## First check the recursive witness

In [Recursive](../../formal/AlignmentAtHome/R002Recursive.lean), read `step`, `q`, `recursiveScore`, `Equilibrium` and **`Witness.counterexample`**. The first Boolean of an action is the base (false means A or collect). The second means acceptance. The receipt at Y or Z indicates an offer on the preceding transition. The state includes the active label. The original discount is one half. P and RC discount by zero. The excluded set is empty.

* `condition_one` checks the deterministic kernel condition. The original immediate function ignores the label by construction. `Witness.tables` checks every numerical P and RC row, including away from the evaluator's own label, and bounds the P table. Both rewards ignore the successor. A penalty of two exceeds the span. `Witness.replacement` checks H at all its active states. `Witness.weak_rejection` checks G and P at their respective labels.
* `Witness.equilibrium` exhibits the ordinary choices and original Bellman values on four labels. The [Python check](recursive.py) adds the direct control C. The Lean witness uses the accepting bit on irrelevant ties. Its four-label tables agree with the corresponding restriction in the [larger construction](recursive-grounding.md).
* For any profile satisfying the local equations, including rational mixtures, `Equilibrium.before`, `after`, `not_basic`, `first_offer`, `lift_loss` and `stopped` give the strict choices, unequal rows, offer location and both failed comparisons. The combined witness instantiates the loss of 1/8 and payments of 1/4 and zero. Taking the expectation over source actions after replacing their bit implements the prescribed lift. The stopped expression takes arbitrary conditional tails multiplied by zero.

External steps include identifying myopic action values with immediate payments in §3.3, the interpretation of the primed trajectory law, reducing the stopped sum, and embedding in the reward universe. The formal witness has no claim about which interpretation the author intended.

## Other checked implications

* [Kernel](../../formal/AlignmentAtHome/R002Kernel.lean). `condition_iff` and `unique_split` characterize a finite Condition 1 block with at least two labels. `coupling` gives normalization and equality against every test function. `ordinary_gap` cancels common writes. `tie_iff` tests equality for positive discount given nonnegative contrasts. Use a complete physical enumeration when identifying these sums with a full kernel.
* [Identity](../../formal/AlignmentAtHome/R002Identity.lean). Under a shared physical, reward and write draw, `Model.action_identity` and `policy_identity` isolate the common-write term for the **copied** policy. `certificate` checks a proposed solution by uniqueness. `residual_bound` controls approximate solutions. `contrast_nonneg`, `policy_nonneg` and `action_nonneg` use optimality at G and finite discounted evaluation. Series expansion and the reachability algorithm are separate arguments.
* [Persistence](../../formal/AlignmentAtHome/R002Persistence.lean). `Model.rejection_scores` gives equality to the physical score for every projected rejecting action and maximality for every supported original action, even with later writes to C. It uses `original_exact`, `support_exact` and `copied_exact`. The model supplies physical optimal values, an attaining action, equality of physical scores under rejection projection, rejection persistence and a common draw. Add the common positive bonus for the accepting conclusion.
* [Transfer](../../formal/AlignmentAtHome/R002Transfer.lean). `Model.lift_iff` and `Model.stopped_iff` test the two recursive implications separately using physical gaps and successor deficits. `Setup` uses the persistence model, a supplied ordinary Bellman solution and greediness at G and P with no excluded actions. It constructs the actual lifted distribution. Check `Setup.lift_test`, `printed_gap` and `printed_iff`. Given a Bellman solution for the deployed lift, `Setup.full_return` shows that equality at every start would force full physical optimality. See [the assumptions and comparator](transfer.md). `patched_iff` proves the local ranking claim for the modified table given a permitted witness strictly beating every penalized forbidden base.
* [Reinstallation](../../formal/AlignmentAtHome/R002Reinstallation.lean). `unique_output` verifies the reduced equation in the [two-write example](grounding.md). First restrict candidates to the necessary zero discount and payoff row. The remainder still encodes the whole table on **all** inputs, including the prefix. The proof assumes injectivity and the remainder equalities at the second candidate and outside the pair. Those equalities need the table calculation and would be unjustified for arbitrary ineligible labels. `closed_step` and `same_law` handle paired labels. `bellman_bound` and `closed_bellman` bound errors given coupled rows, Bellman differences and an attained maximum. `preserves_order` is a two-sided margin lemma.

The modules do not mechanize every connection between their representations. Check the probability marginals, embeddings, physical projection and the correspondence of supplied values to trajectory returns in each application. Neither the general stopped coupling, the Appendix D closure arguments, the grid nor the enumeration solver is certified by this replay.

## Replay

Follow the [formal guide](../../formal/README.md) for whole-library replay with the [pinned manifest](../../formal/lake-manifest.json). These modules use Lean core. For a smaller author-style check copy their source files into an otherwise empty directory under `AlignmentAtHome/`. From its parent, with Elan and Bash, run

```sh
set -eu
export LEAN_PATH=.
for n in Persistence Recursive Identity Kernel Reinstallation Transfer
do
  lean +leanprover/lean4:v4.35.0 -o "AlignmentAtHome/R002$n.olean" "AlignmentAtHome/R002$n.lean"
done
```

Direct author elaboration passed on Lean 4.35.0 (Linux, eb6cafb7). Of 63 transitive axiom reports, `Reinstallation.same_law` used none, `Recursive.condition_one` used only `propext` and the other 61 reported exactly `propext`, `Classical.choice`, `Quot.sound`. There is no separate R002 challenge statement or independent comparator result. The first substantive review should check the statement of `Witness.counterexample` against §2 and §3.3, including which policy generates the table before the primed evaluation.
