# Formal research with Lean 4

This workspace is intended for suitable mathematical claims in alignment research. Formal proof is preferred for consequential, reusable mathematics when practical, but contributors may submit informal arguments, definitions, and counterexamples first. Empirical and conceptual investigations are not required to use Lean.

**Setup status:** initial source scaffold only. The Lean toolchain and Mathlib revision have been selected and their declared compatibility checked against upstream source. No Lean build, proof check, or dependency resolution has yet been recorded for this workspace. The smoke theorem is only an installation check, not an alignment result.

## Setup and first build

Install Lean using the [official installation guide](https://lean-lang.org/install/). Run the following in the `formal` directory with the declared toolchain and Git available. Dependency downloads and builds execute code; inspect the checkout and use an isolated environment without sensitive credentials.

```sh
lean --version
lake update
lake exe cache get
lake build
lake env lean AlignmentHome/Smoke.lean
```

The Mathlib cache is an optional acceleration; use trusted upstream artifacts, or rebuild relevant dependencies when the check requires it. The initial project uses Lean 4.35.0 and [Mathlib at its v4.35.0 commit](https://github.com/leanprover-community/mathlib4/tree/56a005855ea17e0b0958f73ec801ae140b0a1679). The upstream toolchain file specifies the same Lean version. See the [Mathlib setup guide](https://leanprover-community.github.io/install/project.html) and [Lake reference](https://github.com/leanprover/lean4/blob/master/src/lake/README.md).

After the first successful dependency resolution, inspect and commit the generated `lake-manifest.json` so transitive revisions are recorded. Do not fabricate a lockfile, commit downloaded packages, or claim verification before the commands succeed. Record command outputs, toolchain, manifest, and source commit in substantive verification reports. Routine builds should use the committed manifest; dependency upgrades are separate, reviewable changes.

## What to formalize first

Start with one meaningful, small proof obligation linked to [R002](../research/tasks/R002.md), after comparing the exact source theorem and assumptions. Freeze the intended statement and examine a precisely specified change to the continuation-value premise. A minimal finite model may suffice to check a restricted implication, but label an illustrative abstraction as such and do not claim it proves the original paper's theorem.

[R003](../research/tasks/R003.md) can generate further obligations concerning delivery, implementation, persistence, or other conditions for correction. Formalize only dependencies whose meaning and scope have been made clear. [R001](../research/tasks/R001.md) may yield mathematical claims about observations and events; its source and empirical checks remain distinct from proof.

Keep modules small, grouped by research question as material accumulates. Import accepted modules into `AlignmentHome.lean` so the default build reaches them. A draft may be recorded as a text specification or explicitly incomplete artifact; it must not be imported into the checked library as a completed theorem.

## Two distinct reviews

**Statement and model review.** Record the intended informal assertion, source and version, definitions, quantifiers, domain, assumptions, tie or boundary cases, and relevance to the parent question. Check whether the formal statement expresses that assertion. Look for weakened conclusions, assumptions that imply the conclusion by definition, empty domains, incompatible hypotheses, and other forms of vacuity. Where practical exhibit a satisfying, nontrivial instance and a nearby failure case. A consistent theorem may still be irrelevant to the desired safety property.

**Proof and trust review.** Build the actual module with the recorded toolchain and dependencies. Identify the exact declarations used by the result, inspect their elaborated statements and dependencies, and record the transitive axioms with `#print axioms <fully.qualified.theorem>`. For the ordinary kernel-checked category, require no `sorryAx`, unreviewed custom axioms, or compiler-trusting native evaluation axioms. The usual foundational axioms `propext`, `Classical.choice`, and `Quot.sound` may be used and should be reported if present. Domain assumptions should be explicit theorem hypotheses or documented model parameters, not hidden global axioms. A proof that deliberately relies on a stronger trust assumption can be investigated, but must not be labeled as meeting the ordinary criterion.

Successful elaboration and a clean axiom list do not establish the meaning of a statement or rule out all malicious build behavior. Review imports, options, custom notation, typeclass instances, metaprograms, and changes to build or checking code. Do not run an untrusted pull request with repository secrets or privileged tokens. Avoid relying on externally supplied compiled artifacts for independent checks without an explicit trust assessment.

For consequential proofs, prefer fresh verification and, where available, independent replay with `lean4checker`. For adversarially supplied proofs requiring stronger assurance, consider a trusted challenge statement and a sandboxed comparison/external checker workflow. Consult [Validating a Lean Proof](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) for the trust boundaries of these methods. No such replay or external checking is configured or claimed by this scaffold.

## Report the result, not just the build

Include the exact formal statement and artifact reference, its correspondence to the informal statement, actual build and axiom outputs, review method, limitations, and next question. Distinguish an unchecked draft, a checked formal implication, and a reviewed alignment-relevant result. A finite theorem is not evidence about a deployed system without additional justification. Use the [result template](../templates/RESULT.md) and [review template](../templates/REVIEW.md).

Learning resources: [Theorem Proving in Lean 4](https://lean-lang.org/theorem_proving_in_lean4/) and [Mathematics in Lean](https://leanprover-community.github.io/mathematics_in_lean/).

Original Lean source follows the project's [Apache-2.0 software license](../LICENSE.md). Mathlib and other dependencies retain their respective licenses.
