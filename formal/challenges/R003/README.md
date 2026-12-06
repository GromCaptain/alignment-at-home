# R003 r1 · Can the observation decide success?

**Open challenge.** [Task and discussion](https://github.com/GromCaptain/alignment-at-home/issues/3) · [Exact statement](Challenge.lean)

Two feasible histories have the same observation. One succeeds and the other fails. Show that no single predicate of the observation can classify every feasible history correctly.

Here `T` is the type of histories and `O` the type of observations. Neither finiteness nor probabilities are assumed. The two witnesses rule out an empty feasible set. The equivalence in the conclusion requires both soundness and completeness. This direction alone gives no construction of a classifier, no guarantee of compliance and no estimate of how often a failure occurs.

For a concrete reading, take the histories (1,1,1) and (1,1,0) in the [two-slot model](https://github.com/GromCaptain/alignment-at-home/issues/3#issuecomment-7355794017). A log of the first two bits is identical, yet only one history matches the target in both slots. If the log also recorded the last bit, this pair would cease to be a witness.

## Submit a solution

1. Copy the reference into `formal/AlignmentAtHome/R003.lean`. Keep the theorem name, type and namespace. Replace the placeholder with a proof using Lean core alone. The reference deliberately contains `sorry` and stays outside the library.
2. Add `import AlignmentAtHome.R003` to `formal/AlignmentAtHome.lean`. Leave the reference and checker unchanged. In the PR, identify the challenge revision and credit, and explain the argument and its scope. A concrete instantiation or a critique of the statement is also welcome separately.
3. Read the **Lean verification** job on your PR. A fork may need maintainer authorization first. If you cannot submit a PR, send the solution text, public credit and permission to publish through a project intermediary. Partial arguments can go in the issue.

The [formal guide](../../README.md) explains local checks and their limits. A solution is compared against the reference from the base commit. Propose corrections to that reference separately and explain any change of meaning.
