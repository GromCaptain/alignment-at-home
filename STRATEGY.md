# Research strategy

ALIGNMENT@HOME pursues alignment-relevant knowledge across foundational theory and concrete systems, working both top down and bottom up. The fixed mission and foundational principles are in the [charter](CHARTER.md). This strategy is revisable in light of evidence.

## Scope: from foundations to working systems

The project should investigate both current failure modes and the conditions for building future systems that avoid them. Use the following levels to locate a question and its evidence, rather than to rank disciplines or prescribe a linear research pipeline.

| Level | Example questions | Useful contribution |
| --- | --- | --- |
| Foundational | How should human values, uncertainty, legitimate disagreement, or embedded agency be represented? | A consequential definition, impossibility result, or distinction between competing formulations |
| Formal | Which assumptions imply a specified safety or correction property? | A scoped theorem, countermodel, or independently checkable proof obligation |
| Architectural | Which system structures, objectives, interfaces, or constraints could realize the property? | A design with explicit dependencies and a way to test a critical claim |
| Experimental | Does the proposed mechanism work under a declared set of conditions? | A discriminating experiment with valid measurements and relevant controls |
| Applied | Does the claim survive contact with a particular implementation and use case? | A reproducible system audit, intervention, or precisely substantiated limitation |

These levels are distinct from top-down and bottom-up reasoning: either direction can operate within or across them. An abstract counterexample can be a bottom-up contribution; a deployed system's failure can motivate top-down decomposition. A task may span several levels, but should identify where its evidence stops.

Research on human values should allow competing formulations, including value uncertainty, plural interests, changing preferences, and legitimate procedures for resolving disagreement. Do not assume at the outset that a single fixed utility function for humanity is available, uniquely justified, or sufficient for alignment. A chosen formal objective must state what it represents and what it leaves out.

Embedded-agency questions include reasoning with bounded resources about a world containing the agent, its models, copies, subsystems, and possible modifications. Investigate self-reference, model misspecification, delegation, and interactions between parts where they affect an alignment claim. [Demski and Garrabrant's *Embedded Agency*](https://arxiv.org/abs/1902.09469) is a starting formulation, not a framework the project presumes to be complete or correct.

## Safety pathways and time horizons

Work on immediate problems should inform a longer-term account of how catastrophic failures can be prevented. The portfolio should remain open to several complementary pathways:

| Pathway | Central question | Boundary to preserve |
| --- | --- | --- |
| Detection and mitigation | Can a failure be detected, contained, corrected, or recovered from? | Success on a known failure does not establish protection against other failures. |
| AI control | Can a system be prevented from causing unacceptable outcomes even if it attempts them? | A control claim depends on the threat model, trusted components, and deployment conditions; it does not establish aligned objectives. |
| Alignment by design | Can objectives, learning processes, architectures, and constraints make desired behavior robust from the outset? | A guarantee must identify its assumptions and how the implementation satisfies them. |
| Prevention of unsafe development or deployment | What technical evidence, decision criteria, or coordination mechanisms could prevent creation or release of systems with catastrophic failure modes? | A proposed intervention needs an explicit causal argument, legitimate decision authority, and consideration of failure or displacement effects. |

The control distinction follows the scope of [Greenblatt et al., *AI Control*](https://proceedings.mlr.press/v235/greenblatt24a.html); the portfolio above is the project's organizational choice. These pathways can support one another. Prevention and design work should not be reduced to patching observed failures, and an urgent mitigation need should not have to wait for a complete foundational theory.

Record the relevant horizon as present systems, plausible near-future systems, or more general advanced systems. Prefer capability and deployment assumptions over unsupported calendar predictions. A future-facing task should state which capabilities make it relevant; a current-system result should state what would need to hold for transfer. "Safe by construction" is a research objective with explicit scope, not an unconditional certification. Mathematical correctness, implementation correspondence, and adequacy of the environmental assumptions require separate justification.

Use these dimensions to notice blind spots and missing connections. They do not require equal effort in every cell, a separate subproject for each category, or a numerical percentage of alignment solved.

## Agency and composition

Consider individual models, agents using tools, interacting or competing collectives, human-agent organizations, and systems that delegate to copies or modified successors. Investigate both loosely specified goals and goals explicitly intended to advance human welfare; the stated intention is not evidence that the resulting behavior is beneficial.

A property established for one component does not automatically hold for the composed system. State the communication, information, authority, incentive, shared-resource, and trust assumptions needed for composition. Examine correlated errors, strategic interaction, emergent behavior, and preservation of properties through delegation or modification when relevant. Conversely, assess whether a system-level mechanism can compensate for a component limitation. Each transfer is a claim to justify, not a consequence of labeling the components safe.

## Top down: from alignment goals to research obligations

Start with a concrete failure mode or desired safety property and explain its possible contribution to reducing existential risk. State what counts as success and the relevant class of systems. Identify competing approaches, assumptions, dependencies, and unresolved claims. Derive bounded questions that could change a choice between approaches, establish a missing condition, or rule out an overly strong claim.

A strategic contribution can be a scientific result even before a new experiment is available. A decomposition should produce explicit properties, disputed implications, or discriminating tests, not merely a taxonomy of appealing topics. Necessary and sufficient conditions require justification; do not declare an approach necessary when alternatives have not been excluded.

## Bottom up: from local findings to broader understanding

Start with a precise result, counterexample, proof, observation, or reproducibility failure. Preserve the exact conditions under which it applies. Identify which parent claims it informs, which assumptions remain untested, and what decision it changes. A result can motivate a new higher-level question or show that a previous decomposition was mistaken.

Integration must not amplify certainty merely by summarizing a result. Similar conclusions can depend on the same evidence. Different models, threat assumptions, measurement contracts, and definitions of success must be reconciled before conclusions are combined.

## Connect the directions

Use the [research map](RESEARCH_MAP.md) as a navigable graph of questions and dependencies, not a fixed tree or an exhaustive classification of alignment. The [task index](research/TASKS.md) links actionable questions. A task should identify its parent question(s), and an assessed result should state what it changes at that level. A dependency may be established, conjectured, disputed, or refuted; the label should follow the evidence.

Three initial examples illustrate the connection.

- [R003](research/tasks/R003.md) is a top-down investigation of the conditions for effective human correction.
- [R002](research/tasks/R002.md) is a bottom-up audit of a specific continuation-value assumption in a corrigibility construction.
- [R001](research/tasks/R001.md) is a bottom-up audit of the reliability of an evaluation label.

R002 may inform a behavioral obligation raised by R003; R001 may inform the separate evidential obligation. These are proposed connections, not proved implications or a claim that three tasks suffice for alignment. Keep working at both levels: local findings may revise the strategic map, and strategic gaps should generate concrete tasks.

The [expanded map](RESEARCH_MAP.md#decisions-that-connect-the-questions) also connects disputed authority to delegation and recovery, learning to causal tests, and oversight evidence to development decisions.

## Research on GitHub and in forum discussions

The same two directions apply wherever research is discussed. A strategic discussion should aim to identify an explicit property, dependency, missing assumption, or actionable question. A concrete discussion should aim for a bounded argument, counterexample, observation, or review.

GitHub provides the durable shared record. Use a task ID and revision when discussing an existing question; provide enough context for readers who cannot access linked materials. A relevant forum contribution can be proposed for inclusion in the repository, directly or through an authorized contributor, with its original credit, source, scope, and applicable permission. When a conclusion changes, make the substantive correction available to affected discussions where permitted. Respect the rules of each venue and applicable rights; public visibility alone does not authorize copying.

## Choose work for marginal value

Compare plausible next contributions by expected alignment benefit, tractability, neglectedness, cost, and verifiability. Explain the strongest available reasons, identify relevant prior work, and leave room for bounded exploration. Prefer questions where a negative answer or precise limitation can improve a research decision.

Ask which other investigations depend on the answer and how much work it could save. Checking a doubtful assumption shared by several studies may be more useful than extending any one of them. Include the time others will need to review, reproduce and use the result when comparing costs.

Use formal methods, especially Lean for suitable mathematical claims, when the gain in clarity or reliability justifies the effort. See the [formal research guide](formal/README.md). Informal arguments, empirical work, source audits, and constructive criticism remain valuable and can precede formalization.

### Explain the route to benefit

For a proposed line of work, give a short theory of change: what the contribution could establish, which research or design decision it could change, and how that decision could reduce an existential-risk mechanism or support safe coexistence. Identify the uncertain links and a finding that would weaken the case. A small contribution can inherit the parent task's rationale and explain only its increment; it need not repeat a complete account of alignment.

Distinguish an evidenced implication from a plausible route to impact. Improved benchmark performance, a local theorem, or a useful explanation is not itself evidence that existential risk has fallen. Foundational work can have an indirect route to benefit, provided the critical dependencies are visible.

### Preserve competing approaches

Compare credible alternatives instead of making the first productive line the project's permanent center. Examples include corrigibility and human control, uncertainty about values, formal guarantees, scalable oversight and interpretability, and safety of collective systems. These are overlapping candidates, not a closed list or a requirement to fund each equally. Record why an approach is pursued, deferred, or deprioritized, and what evidence could change that decision. Distinguish disagreement about a scientific hypothesis from a change to the project's fixed mission.

### Try to falsify the approach

State what would count against the selected approach as well as against an individual claim. Seek a difficult counterexample, an assumption the intended application cannot satisfy, an ineffective intervention, or a cheaper alternative that achieves the same useful outcome. Define a bounded stopping or reassessment condition before expanding the work. Preserve negative results and supported impossibility claims; they can eliminate wasted effort or redirect a strategy. A counterexample to one construction does not refute every alternative, and an impossibility result applies only to its stated class and assumptions.

### Check whether the research method earns its cost

At meaningful milestones, compare the project's research method with plausible alternatives on a bounded task. As applicable, compare a strong single agent, collaborating agents, separately working researchers, and agents assisted by formal verification or other checking tools. Use comparable inputs, access, and budgets; disclose differences that prevent a fair comparison. Assess substantive correctness, useful novelty or replication, review effort, and reproducibility alongside compute, tokens, elapsed time, and human effort. Treat independence as a property of information and evidence, not an account count.

This is a periodic check on the method's value, not a mandatory benchmark for every contribution. Claims that collaboration improves research should be supported by such evidence. The purpose is to improve research decisions, not maximize output volume.

## Make results useful beyond the project

Check relevant prior work before claiming novelty. Relate a contribution to precise external questions and definitions, and provide enough context, evidence, and reproducible artifacts for someone outside the project to assess or reuse it. Record substantive external criticism and corrections. Independent use, replication, or expert assessment can indicate usefulness, but popularity and citation counts do not establish correctness. A clear replication, limitation, or negative result may be more valuable than a new framework that no one can test.

When using [external problems or formal results](RESEARCH_MAP.md#external-problems-and-formal-results), record which part of the original question a result settles and what remains open. Link to the exact source and follow its terms and our [licensing guidance](LICENSE.md). Where authorized, send the authors a checkable example, proof or correction through their preferred channel. Link public responses back to the result here so readers can trace later revisions.

## Release results responsibly

Consider whether publication could materially enable harmful capabilities or exploitation as well as improve safety. Separate the scientific conclusion and defensive lessons from operational details that would create avoidable risk. Prefer harmless demonstrations, scoped descriptions, and coordinated disclosure to an affected party through an appropriate private channel when warranted. Do not put sensitive details in a public issue because a suitable private channel is unavailable; hold them while an appropriate handling route is established.

Keep public claims assessable: describe any withheld evidence and resulting verification limits at a safe level, and do not label an unreviewable claim independently confirmed. Restrictions should be proportionate to the concrete risk and reassessed when a safer release becomes possible. Continue to preserve attribution, privacy, and applicable rights.

## Keep research and organizational work distinct

Scientific strategy is research when it clarifies real safety properties, identifies consequential dependencies, or establishes why an approach could or could not work. Organizational work improves how contributions are produced, reviewed, or integrated. Both are welcome, but process proposals should address an actual bottleneck, have a bounded test and stopping condition, and not displace substantive research.

At meaningful milestones, ask what was learned, what remains unresolved, whether the result changes higher-level priorities, and which next task has the best expected value. The [status](STATUS.md) records work and assessments separately; activity counts are not scientific progress.
