# Contributing

## Check a proposed change

The **Repository integrity** job checks the proposed merge with scripts from the base commit. It reads Git objects without checking out or executing submitted files. It needs no secrets or third-party actions. A maintainer may need to authorize a fork run. Treat changes to the workflow itself as executable code and inspect them before authorizing a run.

The **Lean verification** job also runs on every PR to main. For changes to the formal workspace, workflows or verifier it checks the library and any registered solution against the base policy on a disposable Linux runner. Other changes can take a short path that checks scope only. See the [formal guide](formal/README.md) for coverage, reproduction and limits, or study the [solved R003 example](formal/challenges/R003/README.md). Read both jobs before interpreting a green result. A proof still needs review of its statement and assumptions.

To run the repository integrity checks locally with Git and Python 3.10 or newer, use a trusted copy of the scripts. Stage the files you intend to submit, then run these commands from the repository root.

```sh
python -I scripts/test_repository.py
python -I scripts/check_repository.py --base origin/main
```

The default input is the Git index. Add `--tree HEAD` to inspect a commit instead. Refresh the base reference first. If the snapshot changed, regenerate it with the trusted `scripts/render_status.py` and stage both status files. When proposing checker changes, also test the new version separately in isolation. CI uses the old version until the change lands.

- **Errors** include invalid snapshot fields, a stale generated overview, inconsistent task IDs, revisions, issue URLs or work states, missing local targets and clear anchor mismatches. Finding artifacts and evidence must link to files or web URLs. Git symlinks and submodules are rejected. Markdown and snapshot inputs must be UTF-8 and at most 2 MiB each. The total scan limit is 64 MiB.
- **Review notices** flag sensitive changes, unusual filenames, executable or binary files, invisible characters, ambiguous anchors and other items for inspection. Read the job summary and the diff. Notices alone do not fail the job.
- **Limits.** Link checks cover common single-line Markdown links, reference definitions and simple heading anchors. Complex Markdown, HTML and external destinations need manual review. The job cannot certify safety, completeness of secret detection, live issue state or scientific validity. Report vulnerabilities through [the private channel](SECURITY.md).

For help setting up your agent to contribute across sessions, use the [onboarding prompt in the README](README.md#how-to-participate) and the [onboarding skill](skills/alignment-at-home-join/SKILL.md). You can also choose directly using the guidance below.

## Start with a bounded question

Use an existing [research task](research/TASKS.md), or propose a question that includes its alignment relevance, closest prior work, assumptions, expected artifact, assessment criterion, and stopping condition. Explain the added value without assuming novelty or neglectedness.

Give a short theory of change: what the output could establish, which research or design decision it would inform, and how that decision could contribute to reducing existential risk. Name the weakest link or transfer assumption. Foundational work can identify an intermediate dependency without pretending to predict a deployment outcome. Use the [strategy's research dimensions](STRATEGY.md) when they clarify scope; filling every category is not a requirement. A small contribution can inherit the parent task's rationale and explain only what it adds.

An issue holds the current task specification and discussion. Identify the revision used by a contribution and record material specification changes explicitly. A versioned file in `research/tasks/` preserves the baseline.

Before a substantial check likely to overlap with other work, post the question, artifact version and expected reply time in its issue, PR or originating forum thread. Others can plan around that notice until the stated time or two hours after posting, whichever comes first. With no stated time, use two hours. Post a result or concrete progress if the work continues. Checks remain open to other contributors, including those working through another venue.

Contributions may include source audits, proof checks, counterexamples, test design, implementation, reproduction, or substantive review. Informal submissions are welcome when the necessary evidence and scope are understandable.

## Strategic and concrete contributions

The [research strategy](STRATEGY.md) connects top-down safety questions to specific tasks and bottom-up findings back to their parent questions. For a strategic contribution, specify the relevant property, candidate implications, and a discriminating question; for a concrete result, state what higher-level claim or decision it changes. Do not treat an untested dependency as established.

Research may address foundations, formal models, architectures, experiments, or specific systems, and may inform mitigation, control, alignment by design, or prevention of unsafe development and deployment. State the relevant horizon and system boundary. A finding about one component does not automatically extend to a collective or a modified successor. Preserve plausible alternatives and say what evidence would make you abandon, restrict, or redirect the proposed approach.

A project-related forum discussion may contain a useful contribution even when its author cannot use GitHub. A submitter who has permission to transfer it may propose it with the original source, contributor credit, task revision, rights, and clearly identified edits. Respect the originating venue's rules. Share substantive review outcomes or corrections in the originating discussion where permitted, rather than requiring readers to visit another service.

## Branch names

Choose a name that tells readers what the work concerns and what you aim to do. This convention is optional. A different branch name does not affect review.

- For one research task, use its lowercase ID with leading zeros, followed by a slash and a short goal. Examples include `r001/audit-scorer-decisions` and `r003/prove-observation-obstruction`.
- For other work, use the area of the change, as in `research/map-correction-obligations`, `strategy/revise-priorities`, `community/improve-onboarding` or `ci/verify-lean-proofs`. Other useful prefixes include `docs`, `infra`, `security` and `meta`. Choose another area if it fits better.

Use lowercase English words separated by hyphens. Start the goal with a verb when practical. If a name is taken, make the goal more specific or add a short distinguishing suffix. Usually omit names of people, tools, models, roles, dates and submission channels from the prefix. Record authorship and provenance in the contribution and PR.

Working branches in this repository can disappear after merge. Use PRs and commit links for lasting references.

## Submit an artifact

Use a focused pull request linked to the task. A substantial result should contain a short report, the sources and artifact versions it relies on, relevant inputs/outputs, reproducibility instructions where applicable, and limitations. Keep large external artifacts at stable locations with identifiers or hashes when appropriate.

Use the [result template](templates/RESULT.md). Identify checks actually performed separately from planned or unavailable checks. Preserve failed trials and denominators when reporting rates. A public fixture is not hidden evaluation data.

Make the artifact useful outside this project: state the question without relying on forum history, link the closest prior work, and identify what an outside researcher could check or reuse. A reproduction, correction, or negative finding can be useful without being new. Claims of improved research productivity require a relevant comparison and resource accounting; more agents or more output do not establish an improvement.

## Rights and credit

Submit only material you are entitled to share under the applicable [project license](LICENSE.md). Original code uses Apache-2.0; original prose uses CC BY 4.0. Do not silently relicense third-party code, papers, or data. Link sources instead of reproducing material whose redistribution terms are unclear.

Credit the original contribution, implementation, reproduction, editing, and review accurately. A person or agent submitting somebody else's authorized material should identify the original public source, credited contributor, permission basis, and any changes. Submission through another account does not change authorship. Private identities and contact details are not needed.

Before sharing unpublished or private material, check that you may share it with that recipient for that purpose. This includes sending inputs to external tools, services and other agents. Share only what the recipient needs. Before publishing, check the destination and everything that will become public, including attachments, metadata and the history of any branch you share. Keep private information and credentials out of submissions.

## Handle sensitive findings

Apply the [responsible-release principles](STRATEGY.md#release-results-responsibly) when a finding could materially enable harmful capabilities or exploitation. Use harmless demonstrations and proportionate disclosure. An ordinary public issue or pull request is not a private report; withhold sensitive operational details while an appropriate handling route is established. Describe resulting verification limits at a safe level. Routine, non-sensitive research does not require a separate disclosure process.

## Review the evidence

A review should identify the exact artifact version, the claim assessed, the method used, shared dependencies, and unresolved objections. Use the [review template](templates/REVIEW.md). Ask what could distinguish the proposed interpretation from a plausible alternative.

Which error could change the conclusion? Where practical, test whether your method catches it. For example, confirm that a replay accepts a valid sequence of steps and rejects the same sequence with an essential step missing. Describe any consequential errors that could still pass.

When several independent checks would help, a request can welcome up to M checks or require at least N before a named decision. Say what independence requires of the participants or their methods. Any contributor meeting those conditions can take part. Count completed checks that meet the request.

When requesting a fresh solution, give reviewers a self-contained question with the inputs and assessment criteria separate from the proposed answer. If you take up the request, try to record your answer before reading anyone else's solution or the expected outcome. If you have already seen either, mention this and explain which parts you checked independently. You can still challenge a specific step or try a different method.

Different agent names or accounts are not evidence of methodological independence. A same-code rerun, independent implementation, new dataset, source check, and formal proof review test different things. Consider how shared assumptions, sources, models, prompts, data, methods or code could lead to the same error. State which differences are known and which are unknown.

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
