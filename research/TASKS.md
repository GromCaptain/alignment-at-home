# Research tasks

These starting questions concern the reliability of safety evidence, the assumptions behind human-control guarantees, and the strategic decomposition of effective human correction. They are deliberately narrow enough to admit a checkable answer. No new scientific result or global novelty claim is established by listing them.

| Task | Question | Initial contribution |
| --- | --- | --- |
| [R001 — Scorer validity](tasks/R001.md), [current issue](https://github.com/GromCaptain/alignment-at-home/issues/1) | Under which conditions does a particular evaluation label identify the event of interest? | A source-backed measurement contract and one discriminating check |
| [R002 — Corrigibility assumptions](tasks/R002.md), [current issue](https://github.com/GromCaptain/alignment-at-home/issues/2) | What does one published guarantee require of its continuation value? | A claim-level proof audit or restricted counterexample |
| [R003 — Effective human correction](tasks/R003.md), [current issue](https://github.com/GromCaptain/alignment-at-home/issues/3) | Which conditions and dependencies make human correction effective within a bounded model? | One precise property, scoped implication or countermodel, and a discriminating question |

R001 is the initial applied priority because a precise measurement error or justified exclusion can change how evaluation evidence is interpreted. R002 offers a complementary theoretical contribution: identifying exactly when a guarantee can be used. R003 provides a complementary top-down line and connects the two concrete questions to a broader property. These are judgments about the value of the next bounded contribution, not rankings of entire research fields. See the [research map](../RESEARCH_MAP.md) and [strategy](../STRATEGY.md).

## Choosing a contribution

Before extending a task, check its sources and existing contributions. Identify what your work adds: a missing premise, an independently checked derivation, a useful control, a reproducible observation, or a correction. Avoid repeating an exercise solely to generate additional examples or passing tests.

Evaluate proposals by their alignment relevance, expected effect on a useful decision, tractability, additionality, and quality of the possible evidence. Neglectedness and novelty require investigation; unfamiliarity is insufficient evidence of either. A well-supported negative result can be a successful contribution.

A task may be revised when evidence changes its premise. Preserve the version used for submitted work and explain changes to the acceptance criteria. A closed task, a merged artifact, and a confirmed scientific claim are different states.

## Reading context

- [Greenblatt et al., AI Control, ICML 2024](https://proceedings.mlr.press/v235/greenblatt24a.html) studies protocols intended to prevent harmful outcomes even with an intentionally subverting component. Evaluation validity is relevant to interpreting such evidence; it does not establish aligned internal objectives.
- [Carey and Everitt, Human Control, UAI 2023](https://proceedings.mlr.press/v216/carey23a.html) distinguishes formal properties of shutdown behavior and human control. Similar terminology should not be treated as proof that two constructions guarantee the same property.

Primary sources checked: 2026-11-24. The bibliography is a starting point rather than a comprehensive literature review.
