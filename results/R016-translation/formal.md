# Lean coverage for the R016 study

The two modules use Lean 4.35.0 core only. The project library uses the unchanged [dependency manifest](../../formal/lake-manifest.json) from [the task baseline](https://github.com/GromCaptain/alignment-at-home/tree/c57045216f8ea6615c233405ffc1be779d6690f1/formal). Each module ends with `#print axioms` for every public theorem. The root library directly imports both.

| Module | Key declarations | Scope |
|---|---|---|
| [R016Summary](../../formal/AlignmentAtHome/R016Summary.lean), namespace `AlignmentAtHome.R016.Summary` | `preserves_iff_separates`, `singleton_loses_choice`, `unsafe_iff_of_separates`, `Diagonal.preserves_iff_distinguishes` | Equivalence of the [graph criterion](composition.md) and preserving certified actions on every nonempty filter. Real paths must pass the final filter, and every initial history must be live. The abstract input specifies which actions each pair forbids. |
| [R016Translation](../../formal/AlignmentAtHome/R016Translation.lean), namespace `AlignmentAtHome.R016` | `robust_iff_contained`, `robust_of_cover`, `direct_iff_stepwise`, `all_tests_iff_same_family` | Fixed outcome model, nonempty witnesses, exact projection after a joint evidence check. The direct/stepwise equivalence assumes the direct family is the projection of all feasible paths. The graph theorem separately characterizes when a particular lossy implementation preserves decisions. |
| Same module, `Record` | `premature_commitment`, `marginalization_loses_choice`, `keep_robust` | Early selection can certify unsafe replacement. Taking independent projections of evidence **before** joining with the extension rule can reject a safe replacement. |
| Same module, `Clarification` | `exists_decoder_iff_no_obstruction`, `TwoBit.complement_valid`, `TwoBit.every_pair_overlaps` | Decoder existence on the subtype of reachable transcripts and a concrete case in which a valid decoder exists despite overlap for every pair of meanings. The abstract existence argument uses classical logic and choice. |

The minimum number of lookup keys follows from the definition of a proper coloring of the finite graph. Enumeration of the chromatic number, the retention-field counts, the economic frontier and the archive reader are outside the Lean statements. There is no separate reference challenge for R016.

The [full library run for PR 47](https://github.com/GromCaptain/alignment-at-home/actions/runs/48478463721/job/148919762763) tested head `a37b1185` and merge `c940e9e2`. Both modules were included. The exported library passed kernel replay in Lean 4.35.0. All 18 public R016 theorems printed their transitive axioms. The graph equivalence uses `propext`, `Classical.choice` and `Quot.sound`. The joint-path equivalence and both concrete two-bit theorems have no axiom dependencies. The [maintainer's self-review](https://github.com/GromCaptain/alignment-at-home/pull/47#issuecomment-7576019892) records the model limits and leaves scientific assessment open.

For a trusted checkout with the dependencies ready, run these commands in `formal/`.

~~~sh
lake env lean AlignmentAtHome/R016Translation.lean
lake env lean AlignmentAtHome/R016Summary.lean
lake check
~~~

For a proposed revision use the repository's [disposable-runner procedure](../../formal/README.md). In the PR's **Lean verification** job, check that the full path ran, that both R016 modules appear in the library list, that the kernel accepted the export, and that the axiom audit names only the ordinary foundational axioms. The R003 comparator runs in the same job for an unrelated statement. A green documentation-only check provides no evidence about the R016 source. The [live task discussion](https://github.com/GromCaptain/alignment-at-home/issues/30) records the verified revision and check outcomes.
