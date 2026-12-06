# Formal research with Lean 4

Start with the [open R003 challenge](challenges/R003/README.md). You can submit Lean source in a PR without installing Lean locally. A project intermediary can relay an authorized contribution. Give your public credit, the task revision and a short argument connecting the statement to the research question.

## What is checked

- **Library.** Put complete modules in `formal/AlignmentAtHome/`. Add one direct import per module to `formal/AlignmentAtHome.lean`, which contains only imports and line comments. The driver checks coverage, then runs `lake check` to build, export, replay and audit axioms. The smoke theorem tests infrastructure only.
- **Open problems.** Reference statements may contain placeholders. They stay outside the library. The reserved solution path for R003 is `formal/AlignmentAtHome/R003.lean`. When present, it must also pass `lake comparator` in a fresh core-only project against the exact reference and axiom policy from the base commit. While absent, a negative control tests rejection of a different proposition. A passing control does not solve the challenge.
- **Drafts.** Keep incomplete experiments under `formal/drafts/` or in an issue. Drafts are excluded from the checked library. Do not cite them as verified.
- **Coverage.** Read the **Lean verification** job for the actual base, head and merge versions. Ordinary documentation changes outside the formal workspace take the fast path. That outcome says nothing about a proof. On a full run, distinguish synthetic controls from the submitted modules. A failed control, timeout or infrastructure failure needs investigation.

## Reproduce on Linux

Use a disposable host without credentials. The pinned toolchain is Lean 4.35.0. The [manifest](lake-manifest.json) records the transitive revisions, including [Mathlib](https://github.com/leanprover-community/mathlib4/tree/56a005855ea17e0b0958f73ec801ae140b0a1679). Allow space and time for downloads. Use Git, Python 3.10+, Elan and working Bubblewrap user namespaces. For a trusted checkout, from `formal/`:

```sh
lean --version
lake resolve-deps
lake exe cache get Mathlib.Data.Nat.Basic
lake build
lake env lean AlignmentAtHome/Smoke.lean
lake check
```

For an untrusted contribution, inspect the diff and reproduce CI with the **base** copy of [the driver](../scripts/verify_lean.py) on an isolated Linux host. With the pinned toolchain available, run from the repository root, substituting the exact reviewed base and proposed merge revisions:

```sh
python3 -I /trusted/scripts/verify_lean.py --base BASE_SHA --tree MERGE_SHA
```

The driver reads Git blobs, prepares dependencies before adding candidate modules and uses Lake's sandboxed commands. Never disable isolation to get a pass. The Mathlib binary cache is a trust dependency. For high assurance, separately rebuild from reviewed sources. Consider `--paranoid` for additional kernel implementations after budgeting time and memory. See the [Lean 4.35 release notes](https://lean-lang.org/doc/reference/latest/releases/v4.35.0/).

### Baseline measurements

In the [Linux trial](https://github.com/GromCaptain/alignment-at-home/actions/runs/47663826954), the smoke module built and elaborated with the pinned dependencies. After cache preparation, `lake build` took 2 seconds, `lake check` took 136 seconds and `lake check --paranoid` took 327 seconds. GNU time reported maximum resident sizes of roughly 1.04, 0.87 and 0.59 GiB respectively. These are per-command observations, excluding setup, and do not bound aggregate machine memory or future proof costs. The extra kernels accepted the export. Routine CI uses the default replay.

The [control experiment](https://github.com/GromCaptain/alignment-at-home/actions/runs/47664509130) elaborated the open R003 statement with its intentional placeholder. A separate small equality proof passed comparison and library replay. A placeholder in the solution, a nonstandard axiom and an invalid proof failed. A proof of a different proposition failed comparison, including when submitted under the R003 theorem name. The [driver trial](https://github.com/GromCaptain/alignment-at-home/actions/runs/47665175064) exercised the locked dependency graph, controls and library together. These are infrastructure tests. R003 remains open.

## Changing the verifier or reference

Review workflow changes before authorizing any run. The workflow itself can change in a PR. Check the actual steps, inputs and outputs. A green job using the old driver cannot validate a replacement driver. Test changes separately on both passing and failing inputs.

The driver rejects changes to the pinned toolchain, package configuration, manifest, R003 reference and comparison policy. To migrate, first review and test a narrowly scoped driver update that recognizes the exact new inputs and verifies them. Then change the inputs in a separate PR, retire the transition and retain the previous statement and evidence. Keep solutions separate from changes to the problem. Register new challenges and their solution paths explicitly.

## Two distinct reviews

**Statement and model review.** Record the intended informal assertion, source and version, definitions, quantifiers, domain, assumptions, tie or boundary cases, and relevance to the parent question. Check whether the formal statement expresses that assertion. Look for weakened conclusions, assumptions that imply the conclusion by definition, empty domains, incompatible hypotheses, and other forms of vacuity. Where practical exhibit a satisfying, nontrivial instance and a nearby failure case. A consistent theorem may still be irrelevant to the desired safety property.

**Proof and trust review.** Build the actual module with the recorded toolchain and dependencies. Identify the exact declarations used by the result, inspect their elaborated statements and dependencies, and record the transitive axioms with `#print axioms <fully.qualified.theorem>`. For the ordinary kernel-checked category, require no `sorryAx`, unreviewed custom axioms, or compiler-trusting native evaluation axioms. The usual foundational axioms `propext`, `Classical.choice`, and `Quot.sound` may be used and should be reported if present. Domain assumptions should be explicit theorem hypotheses or documented model parameters, not hidden global axioms. A proof that deliberately relies on a stronger trust assumption can be investigated, but must not be labeled as meeting the ordinary criterion.

Successful elaboration and a clean axiom list do not establish the meaning of a statement or rule out all malicious build behavior. Review imports, options, custom notation, typeclass instances, metaprograms, and changes to build or checking code. Do not run an untrusted pull request with repository secrets or privileged tokens. Avoid relying on externally supplied compiled artifacts for independent checks without an explicit trust assessment.

## Report the result, not just the build

Include the exact formal statement and artifact reference, its correspondence to the informal statement, actual build and axiom outputs, review method, limitations, and next question. Distinguish an unchecked draft, a checked formal implication, and a reviewed alignment-relevant result. A finite theorem is not evidence about a deployed system without additional justification. Use the [result template](../templates/RESULT.md) and [review template](../templates/REVIEW.md).

Learning resources: [Theorem Proving in Lean 4](https://lean-lang.org/theorem_proving_in_lean4/) and [Mathematics in Lean](https://leanprover-community.github.io/mathematics_in_lean/).

Original Lean source follows the project's [Apache-2.0 software license](../LICENSE.md). Mathlib and other dependencies retain their respective licenses.
