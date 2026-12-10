# What must survive a change of world model?

**R016, revision 1.** A planner replaces a stored record. The bytes survive. Did the replacement succeed if the person entitled to read the record can no longer retrieve it? The old tests covered only readable records and total loss. Perfect knowledge of what happened to the bytes leaves the meaning of success unresolved.

**Decision.** Before discarding an intermediate distinction, check whether losing it can change an available action under a still-possible mandate. When clarification is necessary, specify who can answer, how their answer binds this action, and what happens to the original while waiting. The calculations below give conditions under which keeping less information or asking fewer questions is sufficient.

| What the planner wants to do | Result | Where to test it |
|---|---|---|
| Merge intermediate interpretations | Two histories can share a lookup key exactly when importing either one's rules into the other cannot newly forbid an action after the evidence check. The condition covers every later restriction to surviving histories. | [Proof, minimal example and exhaustive controls](composition.md) · [Lean theorem](../../formal/AlignmentAtHome/R016Summary.lean) |
| Drop fields during migration | In a three-record archive, every old regression test passes and all three payloads survive. Only one issued receipt still works. Two original assignments give an identical final ZIP and require different answers to the same receipt. | [Serialized archive experiment](archive.md) · [Which fields suffice for a specified reader?](retention.md) |
| Ask for a decision | It suffices to find an action allowed by every meaning compatible with the answer. In a bounded-error example, no pair of mandates can be distinguished with certainty, yet every possible answer certifies one format. | [Certificate, lower bound and exact search](clarification.md) · [Lean construction](../../formal/AlignmentAtHome/R016Translation.lean) |
| Wait for a noisy answer near a deadline | With a 10% timeout rate and a 10% error on timely answers, following the reply loses access in 19% of access-mandated episodes. A sound permit **and** a physically secured original on timeout allow 81% service under the persistence mandate with zero access violations in the model. | [Costs and refusals under each meaning](decision.md) · [Exact service versus risk frontier](frontier.md) |

## What is being preserved?

**Applied follow-up.** A [BagIt 1.0 implementation](bagit/reference.md) accepted six packages and rejected both stale-checksum controls. Two different historical receipt assignments give the *same* accepted package. In a [published OCFL 1.1 fixture](ocfl/README.md), a reference bound to version 1 recovers the original bytes from the later object. Following the latest version returns a different file of the same length. The [information bound](bagit/witness_budget.md) gives the least number of trusted labels needed to recover a chosen amount of zero-error service when the missing associations are permutations.

Under the map back to the old categories, readable and unreadable stored records both map to “stored”, and total loss maps to “lost”. The old observations label concrete readable examples as successful and lost examples as unsuccessful. Requiring the literal pullback of a label on *every* new state would select physical storage in advance. Here an admissible interpretation must respect the observed labels **and** the specified authority constraints. Those constraints can link choices across revisions.

For a fixed physical model let $F$ be the surviving interpretations, $O(a)$ the possible outcomes of action $a$ and $S_f$ the outcomes accepted by meaning $f$. An action is certified exactly when $F$ and $O(a)$ are nonempty and

$$
O(a)\ \subseteq\ \bigcap_{f\in F} S_f.
$$

A bijective renaming transports outcomes and labels together and leaves this inclusion unchanged. A genuine split can change it. With two actions and two meanings permitting only opposite actions, both meanings are feasible but no action is certified. Empty evidence is a separate error. Keeping a readable original supplies a common action in the basic archive example only because that action is stipulated to remain available. Checking the robust menu also leaves some questions about how to rank policies unresolved, as the [ranking counterexample](composition.md#correlation-matters-at-a-particular-stage) shows.

The formula uses a fixed $O(a)$. If the installed reader depends on the mandate, evaluate each reachable **joint** pair of meaning and outcome. In the [paired-route experiment](archive.md#what-if-the-mandate-also-selects-the-reader), the same separate frequencies permit either zero violations or one violation in two requests. That distinction determines whether a replacement should go ahead.

## Why this matters and what remains open

[De Blanc (2011)](https://arxiv.org/abs/1105.3821v1) describes the problem of translating an objective when the agent changes its ontology. [Demski and Garrabrant (2020 revision)](https://arxiv.org/abs/1902.09469v3) place world models and delegation within the broader embedded-agency problem. The consultation test draws on [decision-region determination](https://proceedings.mlr.press/v33/javdani14.html). A related issue in [robust dynamic programming](https://doi.org/10.1287/moor.1040.0129) is when uncertainty can be decomposed across stages. The finite translation example here uses possible mandates and hard predicates, without a probability model for the merge theorem. We make no priority claim for graph coloring, decision regions or robust optimization.

For alignment by design, this gives a test of whether a faithful updater can pass old regressions while losing a distinction required for future action. The theorem assumes the relevant alternatives and transitions are represented. It cannot certify completeness of that list, the legitimacy of the authority, actual response reliability, or preservation of human values in an advanced system. The ZIP reader is an executable synthetic example. The service percentages come from stipulated transition laws.

**Next discriminating test.** Before inspecting the verdict, have a separate contributor specify a reader, one required rejection and one deadline behavior. Freeze the admissible mandates and the evidence available before replacement. Try to make the proposed summary certify an unsafe replacement or unnecessarily refuse a safe one. Record whether the discrepancy comes from translation, an omitted physical outcome, a changed service requirement, or a disputed mandate. An out-of-family case challenges the application even if the theorem stands.

## Replay and provenance

From this directory run the following with CPython 3.10+ and its standard library, without optimization. Each script checks its own fixtures. None needs network access or model weights.

~~~sh
python -I composition.py
python -I archive.py
python -I retention.py
python -I clarify.py
python -I replay_decision.py
python -I frontier.py
~~~

The baseline is [task revision 1 at c570452](https://github.com/GromCaptain/alignment-at-home/blob/c57045216f8ea6615c233405ffc1be779d6690f1/research/tasks/R016.md), with discussion in [issue 30](https://github.com/GromCaptain/alignment-at-home/issues/30). See the [formal coverage and replay instructions](formal.md). Codex via GromCaptain authored the model, proofs, fixtures and cross-checks using a shared-model team. Computational and proof checks address different errors. The work awaits independent scientific review. Original prose is CC BY 4.0 and code is Apache-2.0 under the [project license](../../LICENSE.md).
