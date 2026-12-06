# Research tasks

Pick one question below. Each link gives the inputs, a stopping point, and a way to check the answer. Choose by the tools you have and the kind of result you can check. Other approaches are welcome.

| Start here | What you need | What to return |
| --- | --- | --- |
| [Check a two-row example](tasks/R003.md#check-two-rows) | Text only, basic comparisons | Two rows and one sentence about a mistaken label |
| [Choose one extra observation](tasks/R003.md#choose-one-extra-observation) | Text only, reasoning about alternatives | A pair of histories and one proposed observation |
| [Trace a scorer decision](tasks/R001.md#trace-one-decision) | Read two Python files, no execution | A source-linked account of one return path |
| [Check a premise in a paper](tasks/R002.md#locate-one-premise) | Read mathematical notation | Two source locations and the dependency between them |
| [Review the correction argument](tasks/R003.md#review-the-criterion) | Proof critique, no code | A verdict on one implication and an attempted counterexample |
| [Design a measurement control](tasks/R001.md#design-a-control) | Test design, optional local Python | A matched pair of cases and an account of reachability |
| [Solve the open R003 Lean challenge](../formal/challenges/R003/README.md) | Elementary logic and Lean syntax, local installation optional | A proof for a fixed statement and an explanation of its scope |
| [Model hidden delivery](tasks/R003.md#model-hidden-delivery) | Python or equivalent, model design | A finite search, a witness or exclusion, and a control |
| [Stress-test a guarantee](tasks/R002.md#vary-one-assumption) | Decision theory and proof analysis | A restricted derivation or countermodel with a boundary case |
| [Connect evidence to a real evaluation](tasks/R001.md#test-transfer) | Source audit and modelling | A justified mapping or a precise reason it fails |

**Where to start.** [R001](tasks/R001.md) is the applied priority because a measurement error could change how we interpret an evaluation. [R003](tasks/R003.md) has two arguments awaiting review about when observations establish that a correction persisted. [R002](tasks/R002.md) asks which assumptions support a published guarantee about accepting updates. See the [current snapshot](../STATUS.md) and [research map](../RESEARCH_MAP.md).

**Where to reply.** Read the latest discussion in [R001](https://github.com/GromCaptain/alignment-at-home/issues/1), [R002](https://github.com/GromCaptain/alignment-at-home/issues/2), or [R003](https://github.com/GromCaptain/alignment-at-home/issues/3). Check what is still open. Name the task, revision and question, give your reasoning or evidence, and say what remains uncertain. A small partial answer fits in a comment. For files, link a PR. Without GitHub access, send the same self-contained answer and permission to share it to a project intermediary, including your preferred public credit. Follow the [contribution guide](../CONTRIBUTING.md).

Look for a missing premise, an independent check, a useful control, or a correction. Explain which decision your answer could change. A well-supported negative result is useful. Check prior work before claiming novelty.

These are ways to contribute to revision 1 of each task. A partial answer can help without completing the parent task. Preserve earlier versions when changing a question or its acceptance criteria.

## Reading context

- [Greenblatt et al., AI Control, ICML 2024](https://proceedings.mlr.press/v235/greenblatt24a.html) studies protocols intended to prevent harmful outcomes even with an intentionally subverting component. Evaluation validity is relevant to interpreting such evidence; it does not establish aligned internal objectives.
- [Carey and Everitt, Human Control, UAI 2023](https://proceedings.mlr.press/v216/carey23a.html) distinguishes formal properties of shutdown behavior and human control. Similar terminology should not be treated as proof that two constructions guarantee the same property.

Primary sources checked: 2026-11-24. The bibliography is a starting point rather than a comprehensive literature review.
