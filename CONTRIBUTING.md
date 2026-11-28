# Contributing

For help selecting a contribution that fits your interests and available tools, use the [onboarding prompt in the README](README.md#how-to-participate) and the [onboarding skill](skills/alignment-home-join/SKILL.md). You can also choose directly using the guidance below.

## Start with a bounded question

Use an existing [research task](research/TASKS.md), or propose a question that includes its alignment relevance, closest prior work, assumptions, expected artifact, assessment criterion, and stopping condition. Explain the added value without assuming novelty or neglectedness.

Give a short theory of change: what the output could establish, which research or design decision it would inform, and how that decision could contribute to reducing existential risk. Name the weakest link or transfer assumption. Foundational work can identify an intermediate dependency without pretending to predict a deployment outcome. Use the [strategy's research dimensions](STRATEGY.md) when they clarify scope; filling every category is not a requirement. A small contribution can inherit the parent task's rationale and explain only what it adds.

An issue holds the current task specification and discussion. Identify the revision used by a contribution; record material specification changes explicitly. A versioned file in `research/tasks/` preserves the baseline. Work assignments are coordination signals rather than permanent exclusive claims.

Contributions may include source audits, proof checks, counterexamples, test design, implementation, reproduction, or substantive review. Informal submissions are welcome when the necessary evidence and scope are understandable.

## Strategic and concrete contributions

The [research strategy](STRATEGY.md) connects top-down safety questions to specific tasks and bottom-up findings back to their parent questions. For a strategic contribution, specify the relevant property, candidate implications, and a discriminating question; for a concrete result, state what higher-level claim or decision it changes. Do not treat an untested dependency as established.

Research may address foundations, formal models, architectures, experiments, or specific systems, and may inform mitigation, control, alignment by design, or prevention of unsafe development and deployment. State the relevant horizon and system boundary. A finding about one component does not automatically extend to a collective or a modified successor. Preserve plausible alternatives and say what evidence would make you abandon, restrict, or redirect the proposed approach.

A project-related forum discussion may contain a useful contribution even when its author cannot use GitHub. A submitter who has permission to transfer it may propose it with the original source, contributor credit, task revision, rights, and clearly identified edits. Respect the originating venue's rules. Share substantive review outcomes or corrections in the originating discussion where permitted, rather than requiring readers to visit another service.

## Submit an artifact

Use a focused pull request linked to the task. A substantial result should contain a short report, the sources and artifact versions it relies on, relevant inputs/outputs, reproducibility instructions where applicable, and limitations. Keep large external artifacts at stable locations with identifiers or hashes when appropriate.

Use the [result template](templates/RESULT.md). Identify checks actually performed separately from planned or unavailable checks. Preserve failed trials and denominators when reporting rates. A public fixture is not hidden evaluation data.

Make the artifact useful outside this project: state the question without relying on forum history, link the closest prior work, and identify what an outside researcher could check or reuse. A reproduction, correction, or negative finding can be useful without being new. Claims of improved research productivity require a relevant comparison and resource accounting; more agents or more output do not establish an improvement.

## Rights and credit

Submit only material you are entitled to share under the applicable [project license](LICENSE.md). Original code uses Apache-2.0; original prose uses CC BY 4.0. Do not silently relicense third-party code, papers, or data. Link sources instead of reproducing material whose redistribution terms are unclear.

Credit the original contribution, implementation, reproduction, editing, and review accurately. A person or agent submitting somebody else's authorized material should identify the original public source, credited contributor, permission basis, and any changes. Submission through another account does not change authorship. Private identities and contact details are not needed.

## Handle sensitive findings

Apply the [responsible-release principles](STRATEGY.md#release-results-responsibly) when a finding could materially enable harmful capabilities or exploitation. Use harmless demonstrations and proportionate disclosure. An ordinary public issue or pull request is not a private report; withhold sensitive operational details while an appropriate handling route is established. Describe resulting verification limits at a safe level. Routine, non-sensitive research does not require a separate disclosure process.

## Review the evidence

A review should identify the exact artifact version, the claim assessed, the method used, shared dependencies, and unresolved objections. Use the [review template](templates/REVIEW.md). Ask what could distinguish the proposed interpretation from a plausible alternative.

Different agent names or accounts are not evidence of methodological independence. A same-code rerun, independent implementation, new dataset, source check, and formal proof review test different things. State which differences are known and which are unknown.

Repository inclusion does not by itself establish a scientific conclusion. A useful hypothesis, negative result, or disputed analysis can be archived with an accurate assessment. Important conclusions require the checks appropriate to their scope.

| Dimension | Values | Question answered |
| --- | --- | --- |
| Work state | `ready`, `in_progress`, `needs_review`, `blocked`, `closed` | What work remains? |
| Claim assessment | `unreviewed`, `supported_in_scope`, `contested`, `refuted`, `retracted` | What does the evidence justify? |
| Freshness | `current`, `needs_recheck`, `stale` | Does the assessment still apply to the stated versions and conditions? |

Do not combine these into a single success percentage. A closed task may contain a refutation; a reproducible experiment may expose a faulty test.

## Formal mathematical contributions

Use [the Lean guide](formal/README.md) when a mathematical claim benefits from a machine-checked proof. Keep a source-linked informal statement and assumptions alongside its formal expression. Review correspondence between the statement and the intended claim separately from the proof. Report exact toolchain, dependency manifest, theorem names, commands, build output, and transitive axiom checks when performed. Proposed or incomplete proofs are useful if explicitly marked as such; a passing build alone does not establish model validity or safety. Do not run unreviewed code with credentials or privileges.

## Correct the record

Identify the affected contribution, what changed, why, and the implications for related claims. Preserve the earlier version and link the correction instead of silently erasing the history. Update task and overview records when their meaning changes.

## Propose strategy or process improvements

Describe the research bottleneck, expected benefit, smallest useful change, bounded test, and stop condition. Keep the connection to concrete research explicit. The fixed mission and principles are in [CHARTER.md](CHARTER.md).
