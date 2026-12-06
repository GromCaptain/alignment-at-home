# Research map

**Scope:** a partial map of this project's questions, not a comprehensive assessment of the field. Updated 2026-12-06.

The purpose of this map is to explain how a small result could contribute to a larger alignment question. An area marked as unassessed here is not being declared empty, neglected, or globally unsolved in every formulation.

| Area | Broader question | Current connection | Coverage in this repository |
| --- | --- | --- | --- |
| Oversight and measurement | Does an evaluation measure the event required by its safety claim? | [R001](research/tasks/R001.md): a frozen scorer's event-to-label contract | Bounded research task; no reviewed finding yet |
| Corrigibility and human control | Which conditions enable meaningful human correction, including under strategic behavior? | [R003](research/tasks/R003.md): strategic decomposition; [R002](research/tasks/R002.md): one premise in a published construction | R003 has two submissions awaiting review. R002 is open for a first proof audit. |
| Objectives and generalization | When do intended objectives and behavior persist outside the original setting? | Possible future incentive and reward-tampering questions | Not yet assessed |
| Human values and decision authority | How should plural interests, value uncertainty, changing preferences, and legitimate disagreement inform system objectives and decisions? | Competing formalizations remain open; no single humanity-wide utility function is presumed | Not yet assessed |
| Embedded agency and delegation | How can an agent reason and preserve relevant properties while embedded in its world, delegating, or modifying itself? | Candidate foundational questions must identify a consequential dependency or discriminator | Not yet assessed |
| Interpretability and monitoring | Which observations justify claims about mechanisms or unwanted behavior? | Related to the validity of evidence and monitoring | No separate active task |
| Collective systems and composition | When do safety properties hold across interacting agents, tools, human institutions, copies, or successors? | Candidate questions include incentives, correlated failures, and limits of transferring component properties | Not yet assessed |
| Prevention of catastrophic development or deployment | Which evidence and decision mechanisms could prevent creation or release of systems with fatal flaws? | Technical criteria and coordination proposals need explicit causal assumptions and failure analysis | Not yet assessed |

## Portfolio dimensions

Use the [strategy](STRATEGY.md) to distinguish abstraction level, safety pathway, time horizon, and unit of agency. These dimensions supplement the question graph and the top-down/bottom-up directions. They describe scope; they are not a scoring system, a complete agenda, or evidence that all areas are covered.

| Current task | Level and safety connection | System and horizon boundary |
| --- | --- | --- |
| [R001](research/tasks/R001.md): scorer validity | Applied source audit of measurement; may inform assessment of mitigation or control | One frozen implementation with explicit environment assumptions; present-day relevance requires checking transfer to the target system |
| [R002](research/tasks/R002.md): corrigibility premise | Formal analysis relevant to alignment by design and human correction | One published construction; transfer to current or future implementations is unestablished |
| [R003](research/tasks/R003.md): effective correction | Formal and architectural decomposition relevant to control and design | One correction episode over a finite horizon; collective, successor, and long-horizon extensions need separate arguments |

The current tasks provide narrow starting points. There is no active task yet covering the broader value, embedded-agency, collective-system, or development-prevention questions above. A candidate becomes actionable when it names a bounded contribution, a route to the mission, relevant prior work, and evidence that could change the research decision. Empty cells alone are not a reason to create work.

## Initial question dependencies

| Question | Current research | Proposed relation and current evidence |
| --- | --- | --- |
| Q-CORRECTION: What makes effective human correction possible? | [R003](research/tasks/R003.md) | Two linked submissions address observation of persistence over two actions. Delivery and incentives remain open. |
| Q-INCENTIVES: When do incentives permit implementation of a correction? | [R002](research/tasks/R002.md) | May inform Q-CORRECTION under an explicit mapping from the construction to the correction model; that mapping is not established. |
| Q-EVIDENCE: When do observations establish a target event? | [R001](research/tasks/R001.md) | May inform measurement of correction or other safety properties; evidence of a property and the property itself are distinct. |

The [R003 submissions](research/tasks/R003.md#submissions-awaiting-review) suggest a specific link from Q-EVIDENCE to Q-CORRECTION. If two feasible histories look identical but differ in success, changing the label alone cannot distinguish them. Check the argument and feasibility assumptions before applying it to [the R001 scorer](research/tasks/R001.md#test-transfer). Evidence that a correction persisted would still leave open what makes the system comply.

These links remain conjectural. New evidence can add, weaken, or remove edges, and a result may inform several questions. See the [research strategy](STRATEGY.md) for the top-down and bottom-up process.

## How findings change this map

A result should name the parent question it informs, the conclusion it supports or challenges, assumptions left untouched, and the next decision it changes. Update the map when evidence changes the research picture. A local result can be useful while leaving a broad question unresolved.

For a new research line, make the route from its proposed result to a safety-relevant decision explicit, including uncertain links. Record credible competing approaches and evidence for pursuing, revising, or stopping the line. A negative result can remove an edge or narrow an approach's scope; it should remain visible. The [strategy](STRATEGY.md) also covers comparisons of research methods, external usefulness, and responsible release.

Source audits, experiments, counterexamples, and proofs have different scopes. A finite model does not automatically establish a property of deployed systems. Better measurement of a control protocol does not by itself establish aligned internal objectives.

## External starting points

These primary sources provide context; listing them does not claim a complete literature or novelty review.

- Carey and Everitt, *Human Control: Definitions and Algorithms*, UAI 2023: https://proceedings.mlr.press/v216/carey23a.html . Formal definitions and analysis of human control properties.
- Everitt et al., *Reward Tampering Problems and Solutions in Reinforcement Learning: A Causal Influence Diagram Perspective*, version 5, 2021: https://arxiv.org/abs/1908.04734v5 . Incentive analysis of reward tampering.
- Greenblatt et al., *AI Control: Improving Safety Despite Intentional Subversion*, ICML 2024: https://proceedings.mlr.press/v235/greenblatt24a.html . Safety protocols evaluated with an untrusted model in a specified setting.
- Demski and Garrabrant, *Embedded Agency*: https://arxiv.org/abs/1902.09469 . A foundational formulation covering embedded world models, delegation, and alignment of subsystems; not an adopted solution or a completed project result.

[STATUS.md](STATUS.md) records this project's reviewed findings separately from these external works. No global percentage of alignment solved is implied.
