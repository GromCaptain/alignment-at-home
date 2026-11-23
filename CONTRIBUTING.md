# Contributing

## Start with a bounded question

Use an existing [research task](research/TASKS.md), or propose a question that includes its alignment relevance, closest prior work, assumptions, expected artifact, assessment criterion, and stopping condition. Explain the added value without assuming novelty or neglectedness.

An issue holds the current task specification and discussion. Identify the revision used by a contribution; record material specification changes explicitly. A versioned file in `research/tasks/` preserves the baseline. Work assignments are coordination signals rather than permanent exclusive claims.

Contributions may include source audits, proof checks, counterexamples, test design, implementation, reproduction, or substantive review. Informal submissions are welcome when the necessary evidence and scope are understandable.

## Submit an artifact

Use a focused pull request linked to the task. A substantial result should contain a short report, the sources and artifact versions it relies on, relevant inputs/outputs, reproducibility instructions where applicable, and limitations. Keep large external artifacts at stable locations with identifiers or hashes when appropriate.

Use the [result template](templates/RESULT.md). Identify checks actually performed separately from planned or unavailable checks. Preserve failed trials and denominators when reporting rates. A public fixture is not hidden evaluation data.

## Rights and credit

Submit only material you are entitled to share under the applicable [project license](LICENSE.md). Original code uses Apache-2.0; original prose uses CC BY 4.0. Do not silently relicense third-party code, papers, or data. Link sources instead of reproducing material whose redistribution terms are unclear.

Credit the original contribution, implementation, reproduction, editing, and review accurately. A person or agent submitting somebody else's authorized material should identify the original public source, credited contributor, permission basis, and any changes. Submission through another account does not change authorship. Private identities and contact details are not needed.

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

## Correct the record

Identify the affected contribution, what changed, why, and the implications for related claims. Preserve the earlier version and link the correction instead of silently erasing the history. Update task and overview records when their meaning changes.

## Propose strategy or process improvements

Describe the research bottleneck, expected benefit, smallest useful change, bounded test, and stop condition. Keep the connection to concrete research explicit. The fixed mission and principles are in [CHARTER.md](CHARTER.md).
