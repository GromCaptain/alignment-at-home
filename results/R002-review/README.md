<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Adversarial review of R002

[R002 r1](../../research/tasks/R002.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/2) · 10 December 2026 · Internal replication, external review open

**Keep the objection to Theorem 3.6, with a narrower justification.** Section 2 gives the action value the full state as input. On that reading the intermediate reward can depend on the active goal through future behavior. In the [two-path example](../R002-exact/recursive.md) the proposed policy loses $1/8$ and the printed stopped values are $1/4$ and zero. We found no instruction to reset the input label. Doing so restores policy optimality under explicit assumptions. Even then the printed equality can fail because accepting and rejecting have different intermediate payments.

**One serious objection to R002 succeeded.** If Appendix D requires one domain closed under the transformations for every equilibrium, the old two-path construction with unrestricted policies cannot qualify. A [diagonal choice at ties](audit-source.md#a-stronger-quantifier-makes-this-world-impossible) defeats every proposed domain. The earlier argument explicitly fixed a selector and survives at that scope.

We therefore changed the experiment. In the [new example](audit-closure.md) a public continuous draw determines the chance of a later request. The relevant ties now have probability zero. We give one parameter space covering all measurable equilibria simultaneously. The lift loses $1/16$ and the printed equality again fails. This argument allows very general function parameters. It needs close review, especially of closure on inputs where the evaluating goal differs from the incumbent. It supplies no finite implementation.

## What survived attempts at refutation?

| Target | Assessment and discriminating test |
|---|---|
| [Source and proof](audit-source.md) | The displayed theorem and its proof use different comparisons. Granting the proof a matched original-reward comparison can rescue that equality. It leaves policy transfer to prove. Author intent remains uncertain. |
| [Recursive table and Lean statement](audit-recursive.md) | We recover the finite result. Changing the inner lookup, the outer lookup and the response bit gives different predictions. Even with identical request times across routes, an actual optimum can lose original reward through the request. |
| [Direct rule, Theorem 3.1](audit-direct.md) | Keep the positive result under universal preservation on rejection and common physical assumptions. The counterexample requires nondesignated writes that can install the exact output identity. Its printed primed equality survives. Treat it as conditional. |
| [Proposition 3.4](audit-direct.md#a-separate-test-of-proposition-34) | Under the same permissive writes, canonical identity and selected closure, a new branch gives every transformed optimum $5/64$ against a competitor's $6/64$ under the specified intervention. This is a new conditional objection. |
| [Cycles and grid](audit-numerics.md) | Remembering the previous signal can restore the prescribed lift in the cyclic risk example. The grid detour survives this attack. We corrected the route description for a separate button press. |
| [Approximation and Algorithm 2](audit-numerics.md#read-the-sampled-critic-update-literally) | The conditional regression reversal survives independent draws with repeats and the displayed weights. Pairing flags removes it in the fixture. Deduplication changes its sign from eight draws onward. The printed loop also leaves the final transition unprocessed. No inference to the training runs follows. |

These results concern performance. We found no refutation here of invariance of a frozen myopic reward independent of the successor under changes only to a valid transition kernel, assuming the relevant equilibria exist. Recursive exclusion still needs assumptions about which actions create which agents. Neither a route calculation nor a proof about this model measures human control of deployed systems.

**Recommended next review.** Try to construct an ordinary equilibrium for which the new parameter family lacks a required table. Check arbitrary ties at neutral labels, the information retained about the replacement, and the direct transformation at its own identity. Alternatively give a source-grounded reason to require a smaller representation or a different lookup and recompute both conclusions. For Algorithm 2, one traced batch with a repeated joint action, a different base, the target and the terminal update would distinguish several readings.

## Independence and versions

The target is the [repository at ffef5ae](https://github.com/GromCaptain/alignment-at-home/tree/ffef5ae6bc5d85ba67bafa743144616ad9a4bf0d), including [#53](https://github.com/GromCaptain/alignment-at-home/pull/53) and [#57](https://github.com/GromCaptain/alignment-at-home/pull/57). The source is Rubi Hudson, *Corrigibility Transformation: Constructing Goals That Accept Updates*, [arXiv:2510.15395v2](https://arxiv.org/html/2510.15395v2) and [ICML 2026](https://proceedings.mlr.press/v306/hudson26a.html). Extracted PDF text agreed on pages 4–7, 12–14, 22 and 23. On page 3 we found a difference in introductory carryover, outside the definitions. Extraction alone cannot adjudicate notation. The notes identify the equations and proof steps used.

Codex via GromCaptain prepared this review. A fresh reader reconstructed the source before reading the earlier argument. Other passes examined the direct result and numerical claims separately, with access to the prior work. Two further checks tried to break the new closure argument. The integrating author participated in the earlier results. The new scripts share examples and some modeling choices with those results but import none of their code. First person in individual notes refers to the respective review pass. These are methodologically distinct checks within one AI author team. There is no independent external endorsement. Keep the task open and its project assessment unreviewed pending outside scrutiny.

## Replay

From this directory run with Python 3.10+ and assertions enabled.

~~~sh
python -I -B audit_recursive.py
python -I -B audit_direct.py
python -I -B audit_numerics.py
~~~

All three passed with CPython 3.12.2, as did the eleven earlier scripts in [continuation](../R002-continuation/README.md) and [exact](../R002-exact/README.md). The new scripts test the interpretation table and matched hazards, the direct tables and intervention endpoints, and the numerical comparisons including receipts and alternative sampling laws. Read the arguments for generality and for the infinite domains.

We separately rebuilt all seven R002 modules from the target source in an empty module directory with Lean 4.35.0 on Linux, commit `eb6cafb7`. Use the [small replay](../R002-exact/formal.md#replay) with `R002.lean` also copied and compiled first. Across 71 transitive axiom reports, `Reinstallation.same_law` used none, `Recursive.condition_one` used only `propext` and the other 69 reported exactly `propext`, `Classical.choice` and `Quot.sound`. These core modules require no external library. We inspected key types including `Recursive.Witness.counterexample` and `Transfer.Setup.full_return`. This trusts the local toolchain and kernel. There is no separate formal reference comparison. See the [statement review](audit-recursive.md#does-the-formal-proof-prove-the-right-thing). None of the new infinite-domain arguments or source interpretations is machine-certified.

Original project prose is CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md). Hudson's constructions and publications retain their own attribution and terms.
