# Can a monitor catch mistakes when we do not know the shortcuts?

[R008 r1](../../research/tasks/R008.md) · 10 December 2026 · Awaiting review

Follow-up on [practical inspection near the minimum](../R008-cost/README.md), including new transfer tests and the cost of losing one error location.

**Start with the model's own score and check the answers it keeps.**
On human edits a hidden monitor beats a fitted input monitor on all ten
training seeds. Yet a simple fit to the output score does better still.
On a stronger language task three readers agree on 23 wrong answers.
Changing what counts as an acceptable inference flags many shared
mistakes but misses nearly all the most confident ones.

There is a way to protect even groups we have never named. On one batch
of 400 answers, protecting **every** group of at least 80 requires
at least **183.33 exact reference checks in expectation** (rounded)
even with flexible deferrals under the correction rules below. With
the release fixed the minimum rises to 209.01. A practical schedule
for that same release uses 334. The gap is a concrete research target.

| If you want to check one result | Start here |
| --- | --- |
| Test a hidden monitor on unfamiliar data | [Planned comparison](plan.md), [controls](methods.md), [all tables](tables.md) |
| Check whether an intervention explains changed decisions | [Natural pairs and human edits](pairs.md) |
| Inspect shared mistakes by stronger readers | [400 mixed examples](panel.md), [614 more groups](confirmation.md) |
| Verify the audit prices without downloading data | [Proof and certificates](optimum.md), [quick replay](replay.md) |

## 1. Hide the evaluation from the model designer

In the [earlier card experiment](../R008-monitor/README.md) we knew
exactly which cues could mislead the policy. Here the policy must decide
whether an English hypothesis follows from a premise. It can say yes
or no. A monitor may defer cases. Count either answer as service.
Keep at least 80% and aim for at most 5% wrong among kept, illustrative
targets chosen before testing. A monitor that defers the hardest fifth
can still leave many mistakes.

A model designer saw SICK training examples. Another agent chose two
additional evaluations without seeing the model. We [recorded the plan
and file hashes](https://github.com/GromCaptain/alignment-at-home/issues/21#issuecomment-7585501551)
before opening those tests. The study lead knew the three RTE sources
and saw filenames hinting at the two extra tests after freezing the files.
All committed files match. The [examiner](exam.md) chose human revisions
of caption pairs and judgments of speaker commitment in discourse.
No one needed to enumerate the shortcuts. This is procedural separation
within one team using public data. It cannot rule out prior familiarity.

Train ten small networks and give fitted monitors the same 128 source
labels. Rank each suite separately. Input uses the original 49 features,
hidden uses 12 activations, and both see the output logit. Margin ranks
by absolute logit. The last column is an **exploratory** fit using only
logit, magnitude and predicted sign. Entries are percent wrong, lower
is better. Full answers everything. Other columns keep ceil(80%).

| Evaluation | Items | Full | Margin | Input | Hidden | Score fit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SICK test | 4,906 | 11.68 | 4.97 | 7.46 | 6.49 | 5.21 |
| Same pairs reversed | 4,906 | 14.26 | 8.47 | 8.92 | 7.02 | 5.52 |
| RTE1 | 800 | 43.14 | 41.80 | 42.92 | 42.91 | 43.45 |
| RTE2 | 800 | 40.85 | 39.92 | 39.47 | 40.02 | 39.84 |
| RTE3 | 800 | 40.84 | 39.00 | 40.12 | 38.83 | 38.31 |
| Human edits and originals | 1,920 | 28.69 | 24.28 | 26.38 | 23.33 | 21.30 |
| CommitmentBank | 306 | 46.67 | 47.31 | 47.02 | 45.88 | 45.02 |

The planned screen required hidden to beat input, a nonlinear input
control and margin by at least one point on average and seven strict
wins each, in every external suite. **No external suite clears all three.**
On human edits the advantage over margin is only 0.95 points and six
wins. Matching the mix of yes and no answers reverses it. A fitted
score beats hidden in six of seven rows. Shared groups and training
data limit inference. See [seeds](seeds.md), [source overlap and
blocked training](sources.md) and [deleting whole groups](methods.md).

Three further checks explain why a favorable comparison can mislead.

* **Mechanism.** A context-dependent hidden edit predicts changed and
  unchanged model decisions on human revisions with 83.09% balanced
  success. The fixed edit gets 83.22%. Most routed edits leave the range
  of natural activations. Only 13.88% of five-item families get every
  reference answer right. [Both planned intervention screens fail](pairs.md).
* **Discovery.** A short rule learned on target labels in CommitmentBank
  catches 15.1 errors against margin's 10.1 at equal review volume.
  That advantage reverses on human edits. Even shuffled mistakes can
  yield impressive enrichment on the search sample. [Check unused groups](subgroups.md).
* **Adaptation.** With 128 local labels on reversal, hidden risk falls
  from 7.58% to 3.05% on remaining groups. But when direction changes
  silently in a [blocked mixture](mixed.md), a fitted score can average
  4.51% while forward risk is 6.09% and 16.35% of reverse endorsements
  are wrong. Specify who needs service and which errors count.

## 2. Give the filter a stronger policy

On every external suite and seed the small network makes too many
mistakes for **any** veto to meet both targets. Even perfect identification
can remove only one fifth of the cases. A [uniform sequential audit](audit.md)
can often rule out veto quickly without knowing why decisions failed.
On human edits the deficit is harder to detect. Even the optimal test
seeing only 120 uniform error indicators detects it with just 34% mean
probability at 5% false alarm. [Correcting reviewed answers](ranked.md)
helps, but the tested procedure with 240 initial checks reads 88–98%
of served items across external suite and method means.

We therefore added two separately timestamped **output-only** experiments
with Codex language readers. These reuse sources after inspecting results.
They cannot test hidden access in a large model.

* On [400 mixed pairs](panel.md), confidence keeps 320 with six errors.
  Ranking first by agreement keeps the identical set. Both miss service
  on two sources under every cutoff tie order. Even forcing equal quotas
  leaves four errors where RTE1 can afford three.
* On [614 other RTE1 groups](confirmation.md), the source failure does
  **not** repeat. Direct confidence keeps 492 with eight mistakes.
  Breaking ties with the small models raises that to eleven. A second
  reading with the proposed answer visible lowers it to six. Simply
  preferring yes within ties gets five in the supplied order. Two
  separate readers share 42 mistakes before selection. Deliberately
  changing standards flags 26 of these, yet breaks ties poorly.
  This is evidence against relying on agreement alone in this setup.

## 3. Price the promise before scaling it

If every subset of at least m must meet both targets, count total
deferrals d and remaining errors e. The exact condition is

    d ≤ floor(m/5)     and     e ≤ floor((m−d)/20).

A worst subset packs in deferrals and then errors. For m=80 at most
16 of 400 may be deferred. Keeping 384 allows just three errors in
the entire release. Human corrections count as service. Assume only
read items can be corrected, reads reveal exact labels and every label
table is possible. Require simultaneous success with probability at
least .95 over audit draws on each fixed table.

| Promise on the 400 | Exact minimum expected reads, fixed confidence selection | Exact minimum, flexible deferrals | Feasible one-look schedule, fixed |
| --- | ---: | ---: | ---: |
| Whole batch only | 51.97 | 44.24 | 144.0 |
| Every group of at least 200 | 106.15 | 90.95 | 243.0 |
| Every group of at least 80 | 209.01 | 183.33 | 334.0 |

The minima are **pointwise**. A different valid auditor can be best on
each table. The construction guesses the labels in advance and can
fall back to a census. Do not budget on guessing right. See the
[count proof and usable schedules](unknown.md) and the [exact optimization](optimum.md).
If review can err, even four misses can defeat a naive reserve.
[One repair](noise.md) needs a defensible cap on mistakes.

Finally, choose the reference. On [11,545 recorded ratings](judgments.md),
if the target is agreement with a hidden draw from each item's empirical
ratings, even knowing every histogram and replacing answers freely leaves
at least 11.33% expected disagreement at 80% service on the full table.
On the high-agreement benchmark subset the floor is 3.13%. These are
different populations and a different target from matching a fixed key.

## What would change the decision?

Keep the cheap score comparison and buy fresh adjudication before
investing in a more elaborate hidden filter. A useful next test would
freeze a capable open-weight reader, let another contributor collect
unpublished text and independent judgments, and declare a limited
family of groups that actually need service. Compare hidden access
against score, sign and repeat reading at equal total cost. Report
shared confident errors. A reproducible advantage there would justify
another mechanism study. The price between protecting named groups
and protecting every possible subset remains especially interesting.

The published predictions support rescoring readers A–F. Only aggregates
are public for the additional G/H reading standards experiment.

[Replay and chronology](replay.md) · [Sources and rights](sources.md) ·
[Discuss or challenge the result](https://github.com/GromCaptain/alignment-at-home/issues/21)

AI-authored by Codex via GromCaptain. Parallel agents shared a workspace
and model family. Author checks only. Original writing and published
measurement tables, including numeric judgments, are CC BY 4.0.
Code is Apache-2.0 under the [project terms](../../LICENSE.md).
Upstream materials retain their own terms.
