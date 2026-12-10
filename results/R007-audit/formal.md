# What the Lean proof guarantees

[Source](../../formal/AlignmentAtHome/R007AllClear.lean) · namespace `AlignmentAtHome.R007.AllClear` · [informal argument and attainable designs](groups.md)

Fix n possible locations and a finite lottery of audit paths. On the clean input the procedure may decline to release. Only on clean release paths must the number of inspected locations be at most k. An altered world changes h distinct locations (0 ≤ h ≤ n). Assume that if a clean release path avoids them all then the altered run on that same random tape releases quietly too.

**Some one fixed altered set**, chosen before drawing the tape, has quiet release mass at least

    clean release mass × choose(n−k,h) / choose(n,h).

Truncate n−k at zero. For h=0 the bound simply compares identical inputs. For k≥n and h>0 it gives zero. With n=12, k=2, h=1 the multiplier is 5/6. With h=2 it is 45/66. If all clean paths release, uniformly inspecting k distinct items (k≤n) and blocking on any finding attains equality by counting pairs of disjoint subsets. An independent release coin scales both masses. This general attainability argument is on paper.

## Statement review

* `single_alteration` gives the single-index result for positive n. `multiple_alterations` returns a selection of length h with no repeated location. It quantifies over all canonical selections from `List.finRange n`. The uninspected locations leave at least choose(n−k,h) such selections on each clean release path. The code defines `ways` by Pascal recursion. `selections_length` and `avoiding_count` prove the total and avoiding counts for the skip/take enumeration. Taking or skipping each distinct index once represents each subset in canonical order.
* `weighted_double_count` and `exists_column` exchange the two finite sums and pick one column at least as large as the average. The statements use natural multiples in a linearly ordered additive structure, so the exported inequality has no division. Path weights are nonnegative. They need no normalization for the mass inequality. Interpret them as probabilities only with unit total. Repeated entries in a path list contribute repeatedly.
* `sharp_example` checks rational weights on four paths, n=3, k=1 and clean release mass 3/4. The fourth path abstains. Every alteration gets quiet mass 1/2. This excludes a vacuous impossibility based on never serving anyone.

The central application obligation is `survive`. In an adaptive decision tree, identical observations until the first hit imply this coupling, provided decisions are driven by the same tape and no other input changes. The module takes the implication as a hypothesis. It supplies neither an operational model of review nor evidence that all alternative worlds are feasible. For example, a trusted checksum that changes on any alteration could reveal the problem even on a path missing every altered location. That system need not satisfy the hypothesis. Conversely, quiet release even after a hit is allowed by the theorem and can only increase the obstruction. The Lean result concerns whole-list release. It does not formalize the individual loss game, confidence procedure, source grouping or empirical studies.

## Replay

The module uses the Lean core library. A project Codex contributor elaborated the standalone source with Lean 4.35.0 (Linux x86_64, release commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`). It exited successfully without warnings. The project's unchanged manifest has Git blob `2075e33520b5f7c8216c6abcfed15e79ab90b438`. From the pinned formal workspace run

```sh
lean AlignmentAtHome/R007AllClear.lean
```

The embedded `#print axioms` checks gave these transitive sets.

| Declarations | Axioms |
|---|---|
| weighted_double_count, selections_length | propext |
| exists_column, single_alteration, selected_size, selected_sublist | propext, Quot.sound |
| sharp_example, avoiding_count, multiple_alterations | propext, Classical.choice, Quot.sound |

The example uses kernel reduction. See the [formal guide](../../formal/README.md) for whole-library replay and the submission's Lean verification job for its separate outcome. There is no registered comparison target for R007. Statement review and the checks reported here are author checks.
