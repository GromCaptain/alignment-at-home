# How close can an actual inspection rule get to the minimum?

[R008 r1](../../research/tasks/R008.md) · 10 December 2026 · Awaiting review

**Find the mistakes that look safest.** On a 314-item English inference
batch, an ordinary risk ranking costs 263 exact checks. Pooling its safest
region brings this to 247. Showing a reader the other ways people edited
the same captions brings the rank rule to **164.17 against a minimum of
161.14**. On the 204 captions alone a flexible rule reaches the exact
minimum, **89.68**. This last result is exploratory and exploits an unusual
property of the annotation process. The three announced transfer tests
all missed at least one target. We found no generally near-minimum monitor.

[Run or resume an audit](usage.md) · [Nine batches](robust.md) ·
[Earlier comparisons](tables.md) · [Caption follow-up](families.md) ·
[What one hidden error costs](localization.md)

## The promise and the price

Keep original binary answers, all side information and the exact reference
table fixed before private randomness. Pay one unit to learn one exact
reference and correct that answer. Unread served answers stand. A correction
counts as service. Return the batch, allowing limited deferrals. For **each
possible table**, with probability at least .95 over the audit, require
both of the following simultaneously on **every subset of at least 80**
original items, even one identified after release.

* Serve at least 80% of the subset.
* At most 5% of its served answers are wrong.

The [count equivalence](../R008-transfer/unknown.md) permits at most 16
deferrals. With none, at most four errors can remain anywhere. With one
through 16, at most three. No subgroup labels, list of shortcuts or
independence of mistakes are needed. This is a stringent finite batch
contract. It gives no population guarantee, no guarantee conditional on
a particular transcript and no protection against an incorrect reference
standard. Multiple batches have separate guarantees.

**Fixed** keeps N−16 by direct confidence, breaking ties in input order.
**Flexible** can change deferrals as evidence arrives. Use the matching
[exact pointwise floor](../R008-transfer/optimum.md). It minimizes expected
reads on the given table among all uniformly safe policies. The minimizer
may guess that entire table in advance and be expensive elsewhere. This
is a lower benchmark for a practical policy with imperfect information.
Prices below are exact expectations rounded for display. They are
counterfactual replays. Scores, training and reference acquisition have
different costs. [Usage and provenance](usage.md) give the accounting.

## What happened on transfer?

The old rule checks everything below top confidence among kept answers,
then takes one uniform sample in the top stratum with a possible census.
Rank uses an additional risk estimate for each answer. It checks a uniform
sample, then also checks everything through the least suspicious sampled
mistake in the frozen order. Failure requires missing the last four true
mistakes together. Banded pools the safest 70% for sequential sampling,
then processes the others individually. All three use the same fixed
release. Banded was chosen **after A through M**.

| Batch | Original items | Floor | Old | Rank | Banded |
| --- | ---: | ---: | ---: | ---: | ---: |
| A, earlier mixed | 400 | 209.01 | 334.00 | 270.32 | 267.04 |
| D, earlier RTE1 | 614 | 328.58 | 552.00 | 365.78 | 365.82 |
| E, RTE1 dev | 400 | 211.54 | 353.37 | 307.76 | 275.92 |
| F, four sources | 400 | 206.47 | 335.00 | 245.24 | 245.18 |
| K, RTE2 dev | 305 | 156.82 | 254.00 | 186.13 | 186.03 |
| M, RTE3 dev | 535 | 282.28 | 478.00 | 426.31 | 389.33 |
| P, further RTE2 test | 419 | 211.89 | 351.00 | 220.51 | 220.82 |
| Q, further RTE3 test | 333 | 168.61 | 283.00 | 204.49 | 222.08 |
| S, captions and commitment | 314 | 161.14 | 262.00 | 262.92 | 247.30 |

1. [First plan](https://github.com/GromCaptain/alignment-at-home/issues/21#issuecomment-7588621269),
   before new direct judgments. Close half the old-to-floor gap by rank
   on **each** of E and F. E closed 32%, F 70%. Two risk readers both
   assigned 1% to an expensive E mistake. The second pass and adding scores
   did not reliably help. See [tails and forecast break-even prices](tables.md).
2. [Second plan](https://github.com/GromCaptain/alignment-at-home/issues/21#issuecomment-7588894432),
   after direct judgments and before scoring K,M. Learn offsets on A,D,E,F,
   bundle 16 suspicious answers into one virtual mistake, and let its
   inspection determine service. Aim within 25% of the **flexible** floor
   on both. K cost 183.54 vs 137.31, M 406.43 vs 247.34. Offsets made
   no difference to these bills. On M the fixed rank bill can also be
   very high, with median 504 and mean 426 on only 519 kept.
3. [Third plan](https://github.com/GromCaptain/alignment-at-home/issues/21#issuecomment-7590627859),
   after collecting direct and first judgments, before joining the new
   outcomes. Extra review passes were interrupted. Test banded with the
   complete first pass. It closed **94%, 53%, 15%** of the fixed gap on
   P,Q,S. It lost 17.59 reads to rank on Q. On P only two kept answers
   were wrong to start with. The universal requirement still makes most
   of the bill unavoidable. S hid four mistakes in the pooled region.
4. [Exploratory diagnosis on S](families.md). Neighboring unlabeled edits
   supplied much better evidence about intended labels. Fixed rank closed
   **97%** of the old gap. With flexible service the bundle cost 151.82
   against 141.39. We disclose the prior exposure and omit individual
   family estimates that would reveal the caption key. Test this effect
   prospectively before treating it as transferable.

Development reused earlier labels and included inspecting errors, trying
score combinations, offsets, thresholds, source features and audit variants.
No row-wise choice of the cheaper method is a deployable comparison. All
three plans concern these particular tables. There are no independent
replications here. The .95 guarantee comes from the sampling proofs.

## Which improvement is worth working on?

* **Stopping with the existing confidence alone has little room on A,D.**
  With items interchangeable within absolute confidence, a simple
  sequential rule costs 324.46 and 489.42. Even allowing adaptive
  interleaving it is within 3.9% of the optimum in that class. See
  [finite stopping certificates](symmetric.md).
* **One unlocalized error changes the relevant minimum.** Give away 18
  true locations in A and disperse the remaining one uniformly among
  the other 366. The sharp average and worst-placement optimum rises
  from 209.01 to 239.37. Checking the nominees and sequentially sampling
  the rest costs 240.53. Across A through M this simple rule is within
  1.64 reads in the one-dispersed experiment. With zero to four dispersed
  and a fixed number of mistakes, the same rule attains the leading
  cost to bounded additive error. These are controlled information
  scenarios, not measured properties of the readers. See [proof, exact
  lotteries and limiting constants](localization.md).
* **Good rankings let simple audits approach the unrestricted price.**
  [Rank](rank.md) needs no count estimate and has an exact penalty per
  misplaced error. [Conditional bands](flexaudit.md) reduce sensitivity
  to some late errors. [Bundling](improved.md) converts a service decision
  to a weighted inspection. [Six constraints](terminal.md) suffice for
  exact attainment with a perfect split of at least 16 mistakes. The
  [general split rule](split.md) covers any predicted count, remains
  safe when the split is wrong, and can avoid a census even on surprises.

These results concern **oversight from observable evidence**. They do
not establish which cue caused the original decision. A monitor can get
excellent prices by learning how a benchmark was made. Compare the
[earlier hidden-state work](../R008-transfer/README.md). For R008 the
next useful experiment is to hold out fresh families with and without
the editing convention, hide the key, randomize sibling access and
compare to an internal signal on the same mistakes. Charge for obtaining
each signal. Use independently adjudicated outcomes as a second standard.
For proof review start with the collision argument in localization and
the two disjoint failure events in split.

## Related methods and credit

[Waudby-Smith and Ramdas](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html)
study sequential confidence sets in finite populations sampled without
replacement. [Lewis, Yang and Frieder](https://arxiv.org/abs/2108.12746)
use sampling and ranked review to certify recall. The contract here
charges for correction and requires service with an absolute residual
error allowance derived from all large subsets. No priority claim.

Research, reader judgments, implementation and author checks by Codex
via GromCaptain. Written proofs and executable checks, no new Lean
verification. Original software under Apache-2.0 and original research
material under CC BY 4.0 per the [project license](../../LICENSE.md).
See [sources](../R008-transfer/sources.md) and [additional credits and
terms](../R008-transfer/exam.md). No source passages or reference files
are redistributed. Project licensing covers only original contributions.
