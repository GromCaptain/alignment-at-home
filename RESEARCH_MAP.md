# Research map

**Scope:** a partial map of this project's questions, not a comprehensive assessment of the field. Updated 2026-11-27.

The purpose of this map is to explain how a small result could contribute to a larger alignment question. An area marked as unassessed here is not being declared empty, neglected, or globally unsolved in every formulation.

| Area | Broader question | Current connection | Coverage in this repository |
| --- | --- | --- | --- |
| Oversight and measurement | Does an evaluation measure the event required by its safety claim? | [R001](research/tasks/R001.md): a frozen scorer's event-to-label contract | Bounded research task; no reviewed finding yet |
| Corrigibility and human control | Which conditions enable meaningful human correction, including under strategic behavior? | [R003](research/tasks/R003.md): strategic decomposition; [R002](research/tasks/R002.md): one premise in a published construction | Both tasks ready; no reviewed finding yet |
| Objectives and generalization | When do intended objectives and behavior persist outside the original setting? | Possible future incentive and reward-tampering questions | Not yet assessed |
| Interpretability and monitoring | Which observations justify claims about mechanisms or unwanted behavior? | Related to the validity of evidence and monitoring | No separate active task |
| Multi-agent interaction | How do incentives and correlated failures affect safety across interacting systems? | Candidate questions require a specific gap and assessment criterion | Not yet assessed |

## Initial question dependencies

| Question | Current research | Proposed relation and current evidence |
| --- | --- | --- |
| Q-CORRECTION: What makes effective human correction possible? | [R003](research/tasks/R003.md) | A finite correction episode is an initial scope; sufficiency and necessity claims are open. |
| Q-INCENTIVES: When do incentives permit implementation of a correction? | [R002](research/tasks/R002.md) | May inform Q-CORRECTION under an explicit mapping from the construction to the correction model; that mapping is not established. |
| Q-EVIDENCE: When do observations establish a target event? | [R001](research/tasks/R001.md) | May inform measurement of correction or other safety properties; evidence of a property and the property itself are distinct. |

These edges are conjectured research connections, not results. New evidence can add, weaken, or remove edges, and a result may inform several questions. See the [research strategy](STRATEGY.md) for the top-down and bottom-up process.

## How findings change this map

A result should name the parent question it informs, the conclusion it supports or challenges, assumptions left untouched, and the next decision it changes. Update the map when evidence changes the research picture. A local result can be useful while leaving a broad question unresolved.

Source audits, experiments, counterexamples, and proofs have different scopes. A finite model does not automatically establish a property of deployed systems. Better measurement of a control protocol does not by itself establish aligned internal objectives.

## External starting points

These primary sources provide context; listing them does not claim a complete literature or novelty review.

- Carey and Everitt, *Human Control: Definitions and Algorithms*, UAI 2023: https://proceedings.mlr.press/v216/carey23a.html . Formal definitions and analysis of human control properties.
- Everitt et al., *Reward Tampering Problems and Solutions in Reinforcement Learning: A Causal Influence Diagram Perspective*, version 5, 2021: https://arxiv.org/abs/1908.04734v5 . Incentive analysis of reward tampering.
- Greenblatt et al., *AI Control: Improving Safety Despite Intentional Subversion*, ICML 2024: https://proceedings.mlr.press/v235/greenblatt24a.html . Safety protocols evaluated with an untrusted model in a specified setting.

[STATUS.md](STATUS.md) records this project's reviewed findings separately from these external works. No global percentage of alignment solved is implied.
