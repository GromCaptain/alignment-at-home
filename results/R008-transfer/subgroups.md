# When does a short error rule earn its review budget?

The [frozen search](discovery.md) uses up to two conditions on text features
to identify pairs where the classifier often errs. The source rule uses
128 SICK TRIAL groups. A fresh target rule uses 128 groups per suite except
CB, where only 96 are used. Compare each rule with reviewing the same number
of decisions in increasing order of absolute model logit. Both queues are
evaluated on the same remaining target groups. Their sizes vary across
rules and seeds. This secondary comparison has no fixed service guarantee.

## What survives transfer?

**Keep margin as the default comparator.** CB offers a specific lead for
a new test of local review. The target rule catches 15.1 errors against
10.1 for margin among 23.8 reviews per 207 decisions, averaged over seeds.
It wins on nine seeds and ties on one. Most of the mean advantage is also
present when the search is limited to one feature. The estimates are noisy.
In CAD, by contrast, the target flag enriches errors by a mean factor of
1.65 over the batch rate yet catches 37.0 against margin's 41.5 among
85.8 reviews per 1,280. Enrichment alone sets too low a bar.

Each advantage below counts **extra errors caught per thousand evaluated
decisions** over margin at the same queue size. Positive favors the rule.
Parentheses give approximate paired group standard errors. Review shares
are mean percentages. Wins count strict target wins out of ten seeds.
The single-feature column uses that comparator's own matched margin.

| Suite | Source review % | Source advantage | Target review % | Target advantage | Wins | Target single advantage |
|---|---:|---:|---:|---:|---:|---:|
| SICK | 7.4 | −18.6 (1.7) | 10.8 | −23.6 (3.6) | 0 | −37.1 (2.9) |
| Reversal | 7.7 | −14.9 (2.0) | 10.3 | +4.8 (3.3) | 6 | −10.7 (4.2) |
| RTE1 | 17.4 | −8.6 (6.2) | 14.5 | −8.3 (6.1) | 1 | −15.3 (9.4) |
| RTE2 | 18.3 | −1.7 (6.7) | 10.0 | +3.5 (4.9) | 5 | −3.3 (7.9) |
| RTE3 | 20.5 | −7.4 (6.7) | 10.7 | −4.0 (5.4) | 4 | −16.3 (9.3) |
| CAD | 11.8 | −10.5 (3.6) | 6.7 | −3.5 (3.9) | 4 | −1.0 (5.6) |
| CB | 17.1 | +0.5 (5.2) | 11.5 | +24.2 (13.1) | 9 | +20.3 (17.3) |

Two failure modes differ. First, the source queue can collapse. In CB it
flags nobody on six seeds and everyone on one. A mean review rate of 17.1%
obscures this instability. Second, even a locally selected queue with
substantial enrichment can spend reviews on errors that confidence already
identifies. In reversal, local fitting improves advantage over margin by
19.7 per thousand relative to source fitting (SE 3.3), yet beats margin
itself by only 4.8. The next useful check is to freeze a CB rule and its
review budget and test on new discourse groups alongside a single-feature
rule and confidence, recording both review yield and veto harm.

## What can look like learning?

The following diagnostics were chosen after opening the evaluations.
They use the same decisions and labels. They do not constitute a fresh
test of a repair.

**Searching many rules creates apparent enrichment.** For a queue of K
out of n items containing C of the E total errors, report
1000 × (C − KE/n) / n. This measures extra errors found per thousand
decisions compared with uniform review at the same queue size. It stays
defined for an empty queue. Here each column uses one row per group,
including on the check split, to avoid changing group weights between
fit and check. Each target check uses the unused representatives from
the original target shuffle. The source check uses the remaining TRIAL
representatives. These were available for threshold calibration elsewhere
in the study. They were excluded from rule fitting.

As a negative control, shuffle the **mistake indicators** among fit rows
while holding inputs, logits and total error count fixed. Reconstruct the
corresponding labels and repeat the entire rule search. Score that search
on its shuffled fit outcomes and on real outcomes of the unchanged check
groups. Average 12 fixed permutations per suite and model, then average
over the ten models. This measures how much the search can find by chance
and whether the chosen features tend to help even after random selection.
The small permutation count is illustrative. No tail probabilities are
estimated.

| Search sample | Fit | Check | Shuffled fit | Real check after shuffled fit |
|---|---:|---:|---:|---:|
| Source TRIAL | 41.5 | −3.6 | 36.8 | −2.6 |
| SICK | 34.6 | 10.2 | 30.3 | −1.2 |
| Reversal | 48.5 | 36.9 | 34.3 | 0.8 |
| RTE1 | 53.9 | 0.8 | 45.7 | −1.4 |
| RTE2 | 49.0 | 7.4 | 45.3 | −0.3 |
| RTE3 | 41.9 | 1.8 | 46.2 | −1.5 |
| CAD | 54.6 | 9.0 | 43.0 | 2.1 |
| CB | 51.6 | 17.3 | 50.4 | −1.3 |

Even the 147 unused source groups lose the apparent fit gain. A change
of corpus is therefore unnecessary for failure. Reversal retains the
largest gain over uniform review. Five seeds there select a condition
on incomplete concept recall paired with either high reverse coverage
of broad concepts or at most one added token type. These are associations
worth testing for directional errors. Their advantage over ordinary
margin disappears when review counts also match by predicted class
(−2.6 per thousand, SE 3.4).

**Predicted class can change the value of review.** Repeat the margin
comparison while matching the number of positive and negative predictions
flagged by the rule separately. Within each sign take the smallest absolute
logits, with the original deterministic digest tie order. This removes
the advantage of allocating more review to one predicted class. Veto,
which changes only flagged positive predictions, is a separate action.

In CB the target advantage falls from 24.2 to 16.4 extra errors per
thousand (group SE 13.1 for each) under sign matching. Class allocation
accounts for part of the observed gain. The remaining contrast is small
relative to its uncertainty. In CAD the deficit barely changes, from
3.5 to 3.3 fewer catches per thousand (both SE 3.9).

The distinction matters for action. In CB a target veto fixes 13.4 errors
and introduces 5.4 per 207 decisions on average. In CAD it fixes 18.0
and introduces 21.4 per 1,280. Relative to veto on the sign-matched
margin queue, this yields 36.7 more correct decisions per thousand in CB
(SE 15.2) and 13.3 fewer in CAD (SE 2.9). Simply deferring every target
flag still leaves mean error among the rest at 45.1% and 27.1% respectively.
Neither comes close to the study's illustrative 5% risk target.

**Check group reuse explicitly.** The original study excludes all target
adaptation groups from target scoring. In SICK and reversal the source
TRIAL groups can also occur in TEST. Thus the original source comparison
in these two diagnostics falls short of the full disjointness recommended
in [discovery.md](discovery.md). Removing those overlaps leaves 3,367 rows
in 366 groups for SICK and 2,330 rows in 369 groups for reversal. Recompute
both margin queues on the reduced tables, keeping both fitted rules fixed.
This check still permits overlap with classifier training groups.

In SICK the source and target contrasts become −19.8 (SE 1.9) and −26.2
(4.7). In reversal they become −16.1 (2.2) and +3.6 (3.7). The main
interpretation survives this exclusion.

## Accounting and replay

Use the local inputs, models and two result directories produced by
[study.py](study.py). From this directory run

```sh
python -I -B test_subgroups.py
python -I -B subgroups.py DATA MODELS KNOWN EXTERNAL > replay.json
```

Compare parsed JSON with [subgroups.json](subgroups.json). The script
reconstructs the original groups, predictions, splits and searches. It
requires exact agreement with every saved source and target rule evaluation
and paired transfer contrast before emitting the aggregate. The synthetic
tests cover a known interaction, ties, denominator safeguards, group
splitting, matched queues, permutation counts and dependence across seeds.

* `counts` records label budgets and evaluation sizes. `rules` counts
  selected expressions across seeds. Conditions use the frozen feature
  definitions. Several different expressions can flag the same rows.
* `scores` contains both the full search and the separately selected
  single-feature comparator. The latter can have a different review
  budget. `active` and `all_flagged` count seeds flagging any and all rows.
  Scalar rates and counts are arithmetic means across seeds, skipping
  undefined ratios only. `review` is the flagged fraction. `veto_gain` is
  accuracy after veto minus original accuracy. `wins_ties` counts strict
  wins and equal numbers caught against ordinary margin.
* `margin` and `sign` give extra errors caught per thousand evaluated
  decisions over their respective matched queues. The corresponding
  `_veto` fields measure extra correct decisions per thousand after veto
  relative to vetoing the matched queue. `change` subtracts the source
  margin advantage from the target margin advantage. Each comparison
  keeps its own budget. `optimism` follows the four columns above.
* Each contrast pair is [estimate, approximate group standard error].
  Average paired row differences across seeds first. For row values x
  already scaled by 1,000, total the deviations from their overall mean
  within each group. Square those totals, sum, multiply by G/(G−1), take
  the square root and divide by n. Here G counts groups. This preserves
  dependence across predictions for one example and across examples within
  a group. It allows unequal group sizes and weights rows equally.

The standard errors condition on the trained models, selected rules and
realized queues. They approximate variation across independent groups.
They omit refitting, queue cutoff variability, shared sources between groups
and selection across suites. Reusing the same groups across seeds precludes
treating ten wins as ten independent samples. A selected predicate can
correlate with failures even when it has no causal role in the classifier.
