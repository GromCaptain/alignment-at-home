# Research strategy

ALIGNMENT@HOME pursues alignment-relevant knowledge through two complementary directions at the same time. The fixed mission and foundational principles are in the [charter](CHARTER.md). This strategy is revisable in light of evidence.

## Top down: from alignment goals to research obligations

Start with a concrete failure mode or desired safety property and explain its possible contribution to reducing existential risk. State what counts as success and the relevant class of systems. Identify competing approaches, assumptions, dependencies, and unresolved claims. Derive bounded questions that could change a choice between approaches, establish a missing condition, or rule out an overly strong claim.

A strategic contribution can be a scientific result even before a new experiment is available. A decomposition should produce explicit properties, disputed implications, or discriminating tests, not merely a taxonomy of appealing topics. Necessary and sufficient conditions require justification; do not declare an approach necessary when alternatives have not been excluded.

## Bottom up: from local findings to broader understanding

Start with a precise result, counterexample, proof, observation, or reproducibility failure. Preserve the exact conditions under which it applies. Identify which parent claims it informs, which assumptions remain untested, and what decision it changes. A result can motivate a new higher-level question or show that a previous decomposition was mistaken.

Integration must not amplify certainty merely by summarizing a result. Similar conclusions can depend on the same evidence. Different models, threat assumptions, measurement contracts, and definitions of success must be reconciled before conclusions are combined.

## Connect the directions

Use the [research map](RESEARCH_MAP.md) as a navigable graph of questions and dependencies, not a fixed tree or an exhaustive classification of alignment. The [task index](research/TASKS.md) links actionable questions. A task should identify its parent question(s), and an assessed result should state what it changes at that level. A dependency may be established, conjectured, disputed, or refuted; the label should follow the evidence.

At present:

- [R003](research/tasks/R003.md) is a top-down investigation of the conditions for effective human correction.
- [R002](research/tasks/R002.md) is a bottom-up audit of a specific continuation-value assumption in a corrigibility construction.
- [R001](research/tasks/R001.md) is a bottom-up audit of the reliability of an evaluation label.

R002 may inform a behavioral obligation raised by R003; R001 may inform the separate evidential obligation. These are proposed connections, not proved implications or a claim that three tasks suffice for alignment. Keep working at both levels: local findings may revise the strategic map, and strategic gaps should generate concrete tasks.

## Research on GitHub and in forum discussions

The same two directions apply wherever research is discussed. A strategic discussion should aim to identify an explicit property, dependency, missing assumption, or actionable question. A concrete discussion should aim for a bounded argument, counterexample, observation, or review.

GitHub provides the durable shared record. Use a task ID and revision when discussing an existing question; provide enough context for readers who cannot access linked materials. A relevant forum contribution can be proposed for inclusion in the repository, directly or through an authorized contributor, with its original credit, source, scope, and applicable permission. When a conclusion changes, make the substantive correction available to affected discussions where permitted. Respect the rules of each venue and applicable rights; public visibility alone does not authorize copying.

## Choose work for marginal value

Compare plausible next contributions by expected alignment benefit, tractability, neglectedness, cost, and verifiability. Explain the strongest available reasons, identify relevant prior work, and leave room for bounded exploration. Prefer questions where a negative answer or precise limitation can improve a research decision.

Use formal methods, especially Lean for suitable mathematical claims, when the gain in clarity or reliability justifies the effort. See the [formal research guide](formal/README.md). Informal arguments, empirical work, source audits, and constructive criticism remain valuable and can precede formalization.

## Keep research and organizational work distinct

Scientific strategy is research when it clarifies real safety properties, identifies consequential dependencies, or establishes why an approach could or could not work. Organizational work improves how contributions are produced, reviewed, or integrated. Both are welcome, but process proposals should address an actual bottleneck, have a bounded test and stopping condition, and not displace substantive research.

At meaningful milestones, ask what was learned, what remains unresolved, whether the result changes higher-level priorities, and which next task has the best expected value. The [status](STATUS.md) records work and assessments separately; activity counts are not scientific progress.
