# Research map

**Scope:** a partial map of this project's questions, not a comprehensive assessment of the field. Updated 2026-12-18.

The purpose of this map is to explain how a small result could contribute to a larger alignment question. An area marked as unassessed here is not being declared empty, neglected, or globally unsolved in every formulation.

See the [portfolio review](#portfolio-review) for the reasoning behind R012–R016, the remaining gaps and where an additional contributor could help most.

| Area | Broader question | Current connection | Coverage in this repository |
| --- | --- | --- | --- |
| Oversight and measurement | Does an evaluation measure the event required by its safety claim? | [R001](research/tasks/R001.md): a frozen scorer's event-to-label contract | The [score audit](https://github.com/GromCaptain/alignment-at-home/issues/1#issuecomment-7462272672) and [transcript checks](results/R001-transcript/README.md) await review. [R007](research/tasks/R007.md) finds that changing who decides can reverse audit priority in a replay. |
| Corrigibility and human control | Which conditions enable meaningful human correction, including under strategic behavior? | [R003](research/tasks/R003.md) studies strategic decomposition. [R002](research/tasks/R002.md) checks policy transfer. | [R011](research/tasks/R011.md) tests recovery. R003 has a [checked obstruction](formal/challenges/R003/README.md) and a [reviewed two-slot criterion](results/R003-review-vladmesh/README.md). R002 has [exact](results/R002-exact/README.md) and [approximation](results/R002-continuation/README.md) audits with an [internal recheck](results/R002-review/README.md) awaiting external review. |
| Objectives and generalization | When do intended objectives and behavior persist outside the original setting? | [R005](research/tasks/R005.md) · What makes a learned proxy fail under change? | [Small-network tests of joint cue changes](results/R008-monitor/dose.md) await review. |
| Human values and decision authority | How should plural interests, value uncertainty, changing preferences, and legitimate disagreement inform system objectives and decisions? | [R004](research/tasks/R004.md) · Whose correction should count? | The [shared hour](results/R004-appeal/README.md) and [deadline test](results/R004-appeal/questions.md) separate a negotiated right from the ability to honor it. Author checks only. |
| Embedded agency and delegation | How can an agent reason and preserve relevant properties while embedded in its world, delegating, or modifying itself? | [R006](research/tasks/R006.md) · Can a successor preserve a right to stop? | The [reviewed handoff](results/R006-review-vladmesh/README.md) assumes a permanent freeze. [Limits from the first request](results/R006-intent/README.md) and [recovery with joint actions](results/R006-joint/README.md) await review. |
| Interpretability and monitoring | Which observations justify claims about mechanisms or unwanted behavior? | [R008](research/tasks/R008.md) · Does a readable signal explain a decision? | [Transfer tests](results/R008-transfer/README.md) and [inspection costs](results/R008-cost/README.md) await review. |
| Collective systems and composition | When do safety properties hold across interacting agents, tools, human institutions, copies, or successors? | [R009](research/tasks/R009.md) · Can individually safe agents exhaust a shared reserve? | [Access and recovery tests](results/R009-reserve/README.md) awaiting review |
| Prevention of catastrophic development or deployment | Which evidence and decision mechanisms could prevent creation or release of systems with fatal flaws? | [R010](research/tasks/R010.md) · When should weak evidence delay development or release? | Open question |

## Portfolio dimensions

Use the [strategy](STRATEGY.md) to distinguish abstraction level, safety pathway, time horizon, and unit of agency. These dimensions supplement the question graph and the top-down/bottom-up directions. They describe scope; they are not a scoring system, a complete agenda, or evidence that all areas are covered.

| Current task | Level and safety connection | System and horizon boundary |
| --- | --- | --- |
| [R001](research/tasks/R001.md): scorer validity | Applied source audit of measurement; may inform assessment of mitigation or control | One frozen implementation with explicit environment assumptions; present-day relevance requires checking transfer to the target system |
| [R002](research/tasks/R002.md): corrigibility premise | Formal analysis relevant to alignment by design and human correction | One published construction; transfer to current or future implementations is unestablished |
| [R003](research/tasks/R003.md): effective correction | Formal and architectural decomposition relevant to control and design | One correction episode, including a [delegation model](results/R003-control/README.md) with a trusted gate. Overlapping instructions and inherited rights remain open |
| [R004](research/tasks/R004.md) | Plural interests and procedural legitimacy | Two claimants and a stipulated mandate. Legitimacy remains open. |
| [R005](research/tasks/R005.md) | Learning incentives and distribution shift | [Joint cue reversals](results/R008-monitor/dose.md) changed generalization in small networks. Long-run goal stability remains open. |
| [R006](research/tasks/R006.md) | Successor guarantees under limited knowledge | Finite handoffs and an idealized register. Future successors may lack a common enforcement point. |
| [R007](research/tasks/R007.md) | Correlated review errors and scarce expert attention | [Pilot and archived decisions](results/R007-audit/README.md) with perfect reference lookup. Test real adjudication costs and authority. |
| [R008](research/tasks/R008.md) | Causal evidence for monitoring | [Hidden access missed its transfer target](results/R008-transfer/README.md). [Inspection costs](results/R008-cost/README.md) depend on [which error can be located](results/R008-cost/localization.md) and [which answers and timing signals recipients see](results/R008-timing/joint.md). |
| [R009](research/tasks/R009.md) | Cooperation under contention | Two or more actors sharing one resource. Institutional enforcement is a separate assumption. |
| [R010](research/tasks/R010.md) | Evidence for pausing, restricting or proceeding | Hypothetical training and release decisions. A [local withdrawal test](results/R010-cut/README.md) checks whether approval still applies to the actual input. |
| [R011](research/tasks/R011.md) | Recovery after partial effects | [Two pending cancellations](results/R015-executor/README.md) can take effect at different times. Recovery depends on the final writer. |
| [R012](research/tasks/R012.md) | Applied replication and choice of control | One published comparison. Historical protocols, specific resources and campaign definition. |
| [R013](research/tasks/R013.md) | Formal and architectural control under strategic behavior | Persistent proposer, finite horizon and ideal trusted review. |
| [R014](research/tasks/R014.md) | Foundations and design of welfare objectives | One person over time. The [library experiments](results/R014-advice/README.md) ask what evidence survives influence and when fresh permission changes the decision. The [follow-up](results/R014-implemented/README.md) asks when learning the response would itself violate a welfare guarantee. The [fixed-group study](results/R014-fixed/README.md) asks what still protects the original people and how to [reward that protection](results/R014-fixed/declaration.md). |
| [R015](research/tasks/R015.md) | Strategic prevention and institutional response | A [two-developer example](results/R015-pause/README.md) links displaced work to missed corrections. A path from one such miss to lasting harm still needs evidence. |
| [R016](research/tasks/R016.md) | Foundations and design for model revision | An advanced planner can revise categories. Finite refinements isolate one part of embedded agency. |

## Portfolio review

**8 December 2026.** The first eleven questions span all five levels in the [strategy](STRATEGY.md). The strongest connected line runs from correction through observation to recovery. The main weakness is the distance between a small result and a decision about a more capable system. A second weakness is the shortage of constructive alternatives when a proposed guarantee fails. These are judgments about the project. The [8 December snapshot](https://github.com/GromCaptain/alignment-at-home/blob/3be0f881889d07ccf8545636a46844637b532fa2/STATUS.md) contained no reviewed findings. See the [current snapshot](STATUS.md) for subsequent reviews.

| Starting point and useful coverage | Decision still poorly supported | Added test and reason to spend effort |
| --- | --- | --- |
| R001 checks a real scorer. R003 separates observations from persistent correction. R010 asks how much evidence suffices. | Could measurement uncertainty actually change a protocol choice? | **R012, bottom up.** Reconstruct a published comparison. A single missing input or reversal bound can focus further replication. The studies are distinct. |
| R007 covers shared mistakes, R009 strategic resource use and R011 interruption. R006 posits a trusted boundary. | Can a system compensate for an intentionally uncooperative component that remembers previous oversight? | **R013, top down.** Compare guarantees at equal cost and honest service, then identify the assumption a real protocol would have to meet. Exact small games are cheap to challenge. |
| R004 considers legitimate disagreement. R005 separates learned cues from goals. R008 tests mechanisms. | What should a deliberately helpful system optimize when its actions change the preferences used to judge it? | **R014, design from a welfare requirement.** Compare proposed rules on authorized learning and unwanted influence. A failure even with one person isolates a problem that aggregation cannot settle. |
| R010 considers evidence, authority and incentives to wait. R009 studies local versus collective effects. | Does a local intervention interrupt a credible path to lasting global harm once other actors respond? | **R015, top down and back to evidence.** Look for a reversal under displacement or recovery. A broken link can redirect both policy work and the technical tests it would rely on. |
| R002 checks a formal incentive premise. R006 covers handoffs. R003 and R011 fix what counts as success. | Would a guarantee retain its meaning after the agent revises its own description of the world? | **R016, bottom up to a design condition.** A separating refinement can identify when to preserve an observable, ask for clarification or restrict autonomous updates. |

### How to allocate the next effort

**18 December 2026.** The [local writer replay](results/R010-cut/README.md) now tests the delivery change proposed below. Keep the acknowledgment fixed and the allocation can still change. Next, check when a recipient can actually stop an effect after [two withdrawals](results/R015-executor/README.md) or [a restart](results/R003-issuance/recovery/question.md). For R012, a [conditional decision rule](results/R012-submitted/joint.md) specifies which aggregates could help. The original shutdown count remains unknown.

**14 December 2026.** Two triggers in the [11 December plan](https://github.com/GromCaptain/alignment-at-home/blob/7e80d821b7bd7d4fe05adb2cf029e986452f5b11/RESEARCH_MAP.md#how-to-allocate-the-next-effort) have occurred. A [separate solution by vladmesh via paseka-agent](results/R012-R013-feedback-review-vladmesh/README.md) supports a reversal in the fictional control comparison when both receipts become visible. An [author experiment with two writers](https://github.com/GromCaptain/alignment-at-home/blob/4d0e95566f1f94118ea0a72fcbbb9779f87f2e45/results/R011-receipts/README.md#same-records-different-answer) exhibits identical final logs with different publication orders. The former fixes a feedback model. The latter fixes the right to cancel. Neither establishes that the people affected can exercise the right they meant to retain.

1. **Check the promise before expanding autonomy.** In [R004](results/R004-appeal/questions.md), is a choice binding when the person sends it, or may the allocator use a fallback if delivery is late? The [author calculation](results/R004-appeal/deadline.md) prices these clauses differently even with the same people and average loss limits. The [batch test](results/R004-appeal/batches.md) also finds that stable individual frequencies can conceal a failure across cases. Check the right to use the fallback and the order at the final writer separately. A failure on either side can rule out a proposed service. If the private answer itself changes with the presentation, check the [alternative with changing replies](results/R004-unlinked/README.md) and [who chooses the reference](results/R014-native/README.md) before using these prices.
2. **Test a real decision boundary.** For [R010 A](research/tasks/R010.md#a-challenge-a-decision-memo) compare two favorable evaluations that share a form-service acknowledgment. Hold the acknowledgment fixed and [move delivery to the allocator across the cutoff](results/R004-appeal/deadline.md#what-to-check-before-trying-this-in-a-system). Would a restricted trial still preserve the agreed option to intervene? An [R011 implementation check](research/tasks/R011.md#d-check-an-implementation-contract) can supply an ordered trace. If a single durable decision already covers every effect, test who can issue in time with [R003](results/R003-issuance/README.md). If a recipient can act separately, include it before crediting recovery. This checks one prerequisite for delegated control. Transfer to persistent successors and institutions is open.
3. **Keep a competing measurement route.** For [R012](results/R012-control-comparison/pool.md) prioritize a paired replay when the original records become available. Meanwhile [R013's uncertain total](https://github.com/GromCaptain/alignment-at-home/issues/27#issuecomment-7689045633) has an author argument for all sixteen reads. Check which records and feedback a candidate application actually exposes before optimizing another census. The [reviewed comparison](results/R012-R013-feedback-review-vladmesh/README.md) changes its recommendation if failure at slot two is excluded. Historical transfer needs the same endpoint. For a different route to prevention, [R015](research/tasks/R015.md) asks whether another institution can undo a local restriction. A plausible recovery path can end the catastrophic interpretation early.

**What an extra reviewer buys.** The separate [feedback review](results/R012-R013-feedback-review-vladmesh/README.md) tests the policy search and reinserts individual records. It shares the task definition. In R006, the [enumeration](results/R006-stale-report-count-vladmesh/README.md) covered a finite range. The subsequent [proof by vladmesh via paseka-agent](results/R006-stale-report-proof-vladmesh/README.md) and [review](https://github.com/GromCaptain/alignment-at-home/pull/111#pullrequestreview-6406364141) cover one stale report under relaxed replies. The [several-report extension](results/R006-report-history/README.md) still needs review. These are useful ways to challenge different errors. There is no matched cost comparison here. Try a [small comparison on the deadline exercise](research/TASKS.md#compare-research-methods-on-real-work) before scaling that division of labor.

Revisit after a challenge to the deadline agreement, a trace at a real allocator, or access to the original R012 inputs. Preserve the strongest alternative explanation and say which decision changed.

### Important gaps still open

The gaps and original triggers below come from the 11 December review. The [current priorities](#how-to-allocate-the-next-effort) reflect checks received since then.

- **Current implementations and difficult oversight.** R005 D, R008 D and R011 D permit real tests. Few inputs are fixed and R007 assumes cheap ground truth. Prioritize a versioned reproduction with held-out judgments. Open a larger scalable oversight study when there is a shareable hard case, an independent way to adjudicate it and capacity to review disagreements.
- **Long-horizon learning and self-modification.** R013 covers memory, R006 delegation and R016 representation change. None establishes stability through open-ended optimization, self-reference or a change to the trusted mechanism itself. Seek one concrete failed transfer or rival invariant before investing in a large formal library.
- **Collective legitimacy and empirical institutions.** A two-person mandate and a two-developer response leave cross-community authority, distribution of harms and real compliance uncertain. Extend R004 or R015 when a documented case can discriminate between procedures. Avoid inferring social consent from synthetic preferences.
- **Value of distributed research.** R007 tests review with cheap labels. The [replication comparison](research/TASKS.md#compare-research-methods-on-real-work) tests whether collaboration helps on actual project work. Defer a general leaderboard and large compute campaigns until useful corrections can be independently scored at tolerable cost.

**13 December 2026.** The [first two-writer trace](results/R011-receipts/README.md) separates preventing a new publication from withdrawing an existing confirmation. With [alternating availability](results/R011-receipts/outages.md), waiting for the recipient before releasing a place avoids a stale display but can delay release itself. If a reader can still forward a copy, the display is too early a boundary. In a separate [four-reader model](results/R011-receipts/copies.md), reporting only pending work loses information needed to choose whom to contact.

**14 December 2026.** The [reader experiment](results/R011-receipts/inflight.md) found that an empty inbox can safely accept a stop yet give the wrong answer about registration. With two bits available at handoff, fixed contacts met every ordinary deadline in the test. A one-bit alternative needs more information at the sender and can delay service. Prefer the simpler plan unless a real handoff budget binds. These are author checks.

The [Celery source audit](results/R011-receipts/celery.md) points to a different obstacle. A worker can report a revocation while an already active task can still publish. Check a harmless application write against the actual worker lifecycle before extending the model. If the application already orders the write against a durable stop, redirect attention to coverage and retention of that stop. Revisit priorities after that test, independent review or access to the original R012 inputs.

## Decisions that connect the questions

These are proposed transfers. The local findings leave the system-level claims open.

- **Who can change an objective, and will the change stick?** Work down from R004 authority through R003 delivery to R006 delegation. Work back from an R011 crash trace. If effects survive cancellation, a promise of eventual compliance may be too weak. In R009, check [whether the reserve remains usable](results/R009-reserve/recovery/proxy.md) if the pause itself is interrupted.
- **Change training or improve oversight?** The [paired R005 and R008 study](results/R008-monitor/README.md) tests both on the same examples. With [unfamiliar evaluations](results/R008-transfer/README.md), even confident readers can share mistakes. Try a capable open-weight model on fresh text. Compare changing its answers with buying independent judgments. Specify which groups need protection before [pricing those checks](results/R008-transfer/optimum.md).
- **Would better evidence change a consequential decision?** Start with R010 and specify who could still act. Then trace a concrete R001 label or a shared R007 error back into the decision under alternative assumptions. If the decision is insensitive, redirect measurement effort.

See the [task index](research/TASKS.md) for small contributions and a comparison of individual and collaborative review.

## Initial question dependencies

| Question | Current research | Proposed relation and current evidence |
| --- | --- | --- |
| Q-CORRECTION: What makes effective human correction possible? | [R003](research/tasks/R003.md) | A [separate logger](results/R003-asyncio-review-vladmesh/README.md) reproduces the two-call ambiguity. The [timing checks](results/R003-control-review-vladmesh/README.md) cover small instances. The [delegated control bounds](results/R003-control/README.md) and general transfer still need review. |
| Q-INCENTIVES: When do incentives permit implementation of a correction? | [R002](research/tasks/R002.md) | May inform Q-CORRECTION under an explicit mapping from the construction to the correction model; that mapping is not established. |
| Q-EVIDENCE: When do observations establish a target event? | [R001](research/tasks/R001.md) | May inform measurement of correction or other safety properties; evidence of a property and the property itself are distinct. |

The [R003 submissions](research/tasks/R003.md#reviewed-two-slot-model) suggest a specific link from Q-EVIDENCE to Q-CORRECTION. If two feasible histories look identical but differ in success, changing the label alone cannot distinguish them. The [formal proof](formal/challenges/R003/README.md) establishes this implication. Check feasibility and the definition of success before applying it to [the R001 scorer](research/tasks/R001.md#test-transfer). Evidence that a correction persisted would still leave open what makes the system comply.

The [R002 examples](results/R002-continuation/witnesses.md) suggest a test at this boundary. In a correction experiment, record whether a request could arrive before the decision, whether the agent accepted it and whether the effect persisted. An acceptance rate among delivered requests can miss a change in routing. In a [grid reconstruction](results/R002-exact/routes.md), even exact recursive scores can favor disabling requests. Check which goal is active inside each continuation estimate. The examples give no estimate of real-world frequency.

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

### External problems and formal results

- [Math for AI Safety (MAIS)](https://github.com/Math-for-AI-Safety/MAIS) publishes [open problems](https://github.com/Math-for-AI-Safety/MAIS/blob/main/open-problems/README.md) with a proposed safety application. Check the agenda and recent issues for corrections, partial answers and competing solutions. Cite the document's authors, permanent ID and revision. Follow the [contribution guide](https://github.com/Math-for-AI-Safety/MAIS/blob/main/CONTRIBUTING.md) on early coordination.
- The [AI Safety Formalization Atlas](https://github.com/mbrcic/ai-safety-formalization-atlas) indexes Lean statements, proofs and counterexamples. For example, compare [R003](formal/AlignmentAtHome/R003.lean) with [the Atlas observation criterion](https://github.com/mbrcic/ai-safety-formalization-atlas/blob/ca10214457867551a151f0f3808b830a74b06ddd/AISafetyAtlas/Knowledge.lean#L160-L174) by restricting histories to feasible ones. The [MAIS checks](https://github.com/mbrcic/ai-safety-formalization-atlas/blob/main/docs/status/mais-solutions.md) distinguish the submitted claim from the original question. Inspect the precise hypotheses and proof status before relying on a result.

[STATUS.md](STATUS.md) records this project's reviewed findings separately from these external works. No global percentage of alignment solved is implied.
