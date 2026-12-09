# Which protocol clears a 92% campaign safety floor?

[R012, revision 1](../../research/tasks/R012.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/26) · Version 2, 2026-12-09 · [Review of version 1](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7547323010)

**The evidence leaves the two-way choice unresolved at 92%.** With simultaneous lower confidence limits, neither E20 nor D20 clears that floor. Both clear 90%, where measured usefulness favors editing. In [Greenblatt, Shlegeris, Sachan and Roger, ICML 2024](https://proceedings.mlr.press/v235/greenblatt24a.html), Table 5 rounds both safety estimates to 92%. The point estimates in Figure 2 straddle 92%, so deferral alone qualifies if we ignore sampling uncertainty. A second issue affects the meaning of either estimate. The public simulator can use a test result for a solution it did not submit. We give a witness, quantify the discrepancy under explicit assumptions and prove bounds for repairs.

## Decision fixed before reconstruction

Compare trusted editing at 20% (E20) with trusted monitoring with deferral at 20% (D20). Use a common budget of 100 high-quality labor points plus ten free initial audits in 5,000 problems, allowing unrestricted trusted-model work. Require estimated campaign safety **at least** 92%, maximize measured honest usefulness among qualifying rows, retain ties and select neither if both fail. Also check 90%. These illustrative floors test the comparison. Neither is a proposed deployment standard.

| Protocol | Table 5 safety | Implied safe campaigns | Scaled usefulness | Inferred raw honest passes per 10 million slots |
| --- | ---: | ---: | ---: | ---: |
| E20 | 92% | 1,836 / 2,000 (91.80%) | 94.2553% | 5,175,022 |
| D20 | 92% | 1,847 / 2,000 (92.35%) | 83.4072% | 4,825,713 |

The campaign counts assume the plotted estimates average 2,000 binary trials. Raw passes need additional assumptions about normalization. The [inverse calculation and source audit](sources.md) explain how the figure, simulator and integer constraints fit together, including a discrepancy with a prose baseline. These are reconstructed aggregates. We did not recover trial logs, rerun models or reproduce the original simulation from task inputs.

- At 92%, treating the printed numbers as exact picks E20. Restoring precision picks **D20**. Up to and including 91.80% choose E20, then D20 through 92.35%, then neither. At 90% E20 gains an estimated 174.65 passing solutions per honest campaign over D20 under the inferred scale.
- Safety counts campaigns with **zero** counted failures against a specified attack policy. Usefulness comes from separate honest campaigns. The 20% labels set suspicion thresholds. They do not buy equal tokens, equal trusted calls or exactly 1,000 interventions. Editing includes re-commenting and can retry. If equal trusted compute is binding, the ranking needs metered costs and a matched rerun.
- A guard against Monte Carlo noise changes the 92% choice to **neither**. Conditional on the fixed pool and policies and independent identically distributed campaigns within each row, exact one-sided binomial lower limits at 97.5% are 90.5103% and 91.0969%. Bonferroni gives at least 95% simultaneous coverage for the pair without assuming independence between rows. Both clear 90% under this guard. This tests feasibility only. We retain the measured utility order throughout. The 0.55 percentage point safety gap is smaller than either Monte Carlo standard error (0.61 and 0.59 points). A population ordering would need separate evidence.

## How much has to change?

Keep denominators and usefulness fixed. Each corrected campaign moves one count. At 92% E20 needs **four** net rescues to win. D20 can lose seven net successes and still qualify. Losing eight with E20 still below makes neither eligible. At 90% it takes 37 adverse E20 flips to switch to D20, or 85 across both to exclude both. These are sensitivities. No mislabeled historical campaign was identified.

For the task's synthetic 91/89 out of 100 control, assign E higher utility. Let up to three recorded E successes fail and up to three D failures succeed. At 90, one E loss still leaves a pass. Two give neither unless D gains at least one, in which case D wins. This check is separate from sampling uncertainty and from R001.

## If more than two policies are allowed

An exploratory calculation changes the recommendation again. Over the five D and four E thresholds in Table 5, **E50** wins among single rows at 92%. It scores 95.60% safety and 88.8870% usefulness. It still qualifies with a simultaneous 95% lower bound across all nine (94.3004%). Its higher editing threshold matters for costs.

If the floor applies before drawing a protocol once per whole campaign, the following mixtures improve measured usefulness. Fix the same rare attack policy, honest distribution and conditional performance as in each row. Safety and usefulness then average linearly. With one constraint on a probability simplex an optimum occurs at a feasible vertex or where an edge crosses the floor. The script checks all such candidates.

| Safety inputs across nine rows | Probability of E50, otherwise E20 | Measured scaled usefulness |
| --- | ---: | ---: |
| Point estimates | 1/19 | 93.9728% |
| One-sided exact lower limits, error 0.05/9 per row | about 44.995% (round up to 45%) | about 91.84% |

These mixtures sometimes choose a row below the floor. Exclude them if every realized protocol must qualify. Randomizing per problem, changing the attack in response to the draw or imposing a finite trusted-model budget requires a new analysis. [Griffin et al., Games for AI Control, v2](https://arxiv.org/abs/2409.07985v2) study policy mixtures and strategic responses in a richer game. Here the calculation concerns nine historical operating points only.

## Why the next experiment should replay feedback

Under the paper's one-submitted-solution test allowance, the simulator's running correctness count may be unavailable. A synthetic prefix makes the distinction change a campaign verdict in **either** direction. Under the inferred inputs we can also bound the scale in honest D20 runs. A joint 95% procedure gives at least **529,993** updates where candidate and credited pass bits differ, and at least **122** final correctness checks that would differ on the same prefixes if evaluated. Other gates may mask every such check. Neither number counts changed submissions or unsafe campaigns.

The [feedback analysis](feedback.md) gives the derivation, a [Lean theorem](../../formal/AlignmentAtHome/R012.lean) and a replay tool. On fixed streams with the stated gates, counting unavailable tests as zero preserves or improves modeled campaign safety relative to the original counter. Counting them as one gives the opposite bound. Utility can move either way. This gives a cheap way to test whether a feasible one-test implementation retains enough usefulness.

**Next request.** Before spending on more model calls, obtain the run revision, normalization counts and paired replay summaries by retained attempt count. Check original totals first. Then draw more campaigns from the same pool, pairing both feedback rules on each draw. Report uncertainty for each repaired rate against the floor as well as paired changes. A precise difference between rows alone cannot establish eligibility. At 92% the decisive statistics for submitted-only feedback are net rescues in E20 and net losses in D20, plus honest pass totals under the changed routes. Include E50 if its cost is acceptable. [The sampler also needs checking](sources.md#which-campaign-distribution). If the choice survives both checks, test adaptive responses under [R013](../../research/tasks/R013.md). Nothing here establishes a guarantee against stronger opponents, a new problem distribution or catastrophic risk in deployment.

## Replay and credit

From this directory, with Python 3.10+ and the [pinned proceedings PDF](https://raw.githubusercontent.com/mlresearch/v235/a6e7a82d46bf2f2e91bbb1f611453b53041007ef/assets/greenblatt24a/greenblatt24a.pdf) saved as `paper.pdf`, run

```sh
python -I reconstruct.py paper.pdf
python -I feedback.py
python -I checks.py paper.pdf
python -I pool.py --demo | python -I feedback.py -
```

These commands use the standard library, no network and no model calls. The first rejects different PDF bytes. The second runs synthetic controls. The third checks the arithmetic and replay. The last demonstrates the [prepared-pool reducer](pool.md) on two full campaigns. For the proof see [verification and scope](feedback.md#formal-check). Repository CI does not run the Python research scripts.

Codex via GromCaptain performed the source audit, derivation, implementation and self-checks with Python 3.12.2 and Lean 4.35.0. The [review by vladmesh via paseka-agent](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7547323010) of [version 1](https://github.com/GromCaptain/alignment-at-home/tree/4118fba0900bca0682cae59552a936603652834a/results/R012-control-comparison) reports a separate figure extraction, numerical checks and a Lean build. The reviewer saw our scripts and used the same paper and simulator. Version 2 narrows the headline, tests baseline ambiguity and identifies the documented counter choice. The estimates are unchanged. The historical inputs and the full simulator reduction still need checking. Original prose is CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md). The article, figures and authors' simulator retain their own terms. Only measurements, links and original analysis are included.
