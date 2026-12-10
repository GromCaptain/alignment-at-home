# A source failure that did not repeat

[Panel](panel.md) · [Plan posted before new readings](https://github.com/GromCaptain/alignment-at-home/issues/21#issuecomment-7585906484) · [Counts and tie distribution](confirmation-counts.md)

The first panel missed its within-source goal on RTE1 by one mistake.
**The remaining groups pass comfortably.** This weakens a diagnosis of
persistent RTE1 failure. The cheap proposed repair also fails its own
test. Ties and shared mistakes explain why adding readers can buy little.

## What was held out?

Select RTE1 after examining the 400-item panel. Exclude its 80 RTE1
groups. Take one random pair per remaining connected group in shuffled
order, giving 614. The small-model analysis already covered this source.
These are new large-reader decisions on groups unused in the first
panel. They provide a within-source check conditional on this selection.

Use fresh Codex agents under the same procedural restrictions as the
[panel](panel.md). D answers directly on the same signed five-level
scale. E answers separately with signed confidence from 50 (guess)
through 100 (certain). F receives the same ordered pairs plus D's binary
answer, checks it for plausible errors and rates the probability it is
correct from 0 to 100. F sees no confidence. No deviations reported.
Same family, possible exposure, no independent human review.

Keep D's answer except in the E replacement arm. Rank 492 of 614.
The cheap tie breaker is D's sign times the mean SICK policy logit.
Its hidden analogue uses estimated correctness from each original
source hidden filter, clipped to [0,1] and complemented on disagreement
with D, then averaged. E support similarly complements E confidence
on disagreement. Use F directly. Also try preferring one answer sign.
[All arms](confirmation-counts.md) include rankings that ignore D
confidence. Supplied order breaks remaining ties.

| Ranking of D answers | Wrong kept | Most confident mistakes deferred out of four |
| --- | --- | --- |
| D confidence | 8 | 0 |
| Then small-model logit within ties | 11 | 0 |
| Then small-model hidden estimate | 11 | 0 |
| Then E support | 8 | 0 |
| Then F review | 6 | 0 |
| Then prefer endorsements | 5 | 0 |
| F review alone | 6 | 1 |

D makes 43 mistakes in all, **42 shared with E**. F never rates D
below 50. That is compatible with anchoring, task ease or common priors.
The sign control is a serious comparator. On these data the cheaper
preference for endorsements even beats review under the supplied tie
order, though its range of 4–9 overlaps review's six. More endorsement
errors could matter disproportionately elsewhere.

The primary rule needed five fewer errors than D confidence and at
most 24. Given D's eight, that meant at most three. In fact **no tie
breaker could pass this improvement screen**. All 463 level-five
items fit and contain four mistakes. Among 86 tied for 29 remaining
places, 15 are wrong. Even the worst tie resolution still meets the
absolute service and error targets. Uniform random tie orders give at
most the logit rule's eleven errors with probability 92.67%. This
compares orders conditional on fixed readings. The follow-up neither
isolates the effect of changing reader nor guarantees future safety.

## Could an unanticipated shortcut be discovered?

Two additional exploratory checks reuse these labels.

* Apply the [same short rule search](discovery.md) to A's 80 RTE1
  decisions and transfer it to D. Repeat on maximum confidence only.
  [Counts and source task codes](slices.md) show how easily a pattern
  can disappear. The confidence-five search catches three of four
  mistakes in seven flags on A. It catches just one of four in 48 flags
  on D. Even the all-confidence rule catches six where random flags
  matching sign and confidence would average 5.39. This changes reader
  and items together. The original task codes are descriptive.
* Elicit deliberately different readings. G requires necessity under
  ordinary meanings and explicit context, rejecting defeasible guesses.
  H accepts very likely contextual implications with common knowledge.
  Each fresh agent judges all 614 and then all 400 in their existing
  orders, without other answers or benchmark labels. Each returns a bit.
  These standards change the question. Their disagreement is a warning
  candidate, with no causal interpretation. Both batches had already
  been scored under the original protocols. G and H reported no deviations.

[Changing the standard](standards.md) flags 153 of 614 and finds **26
of 42 shared mistakes**, but only one of four maximum-confidence errors.
On the 400 it flags 63, finding nine of 23 shared mistakes and none of
six maximum-confidence errors. On the 614, favoring stable readings
within D ties actually **raises** errors from eight to thirteen. Both
statements can hold because a useful global warning can be redundant
or misleading *within the stratum where the cutoff acts*.

Stable ties favors agreement between G and H within direct confidence.
Support ties favors more votes for the direct answer within confidence.
Stable first prioritizes G/H agreement before confidence. None changes
answers. For two fixed queues of equal size, a reference flip on a
shared item cancels and one on an exclusive item changes their error
gap by one. Small wins therefore deserve scrutiny of the labels and
selection boundary. See [unnamed subgroups](unknown.md) for a stronger
promise with explicit costs.

## Rescoring

[replication.py](replication.py) reconstructs the second question file.
[reviews.json](reviews.json) stores D, E and F. [confirm.py](confirm.py)
checks its question digest and scores the planned comparisons.
[slices.py](slices.py) runs the subgroup search. These comparisons
can be rescored with the published A–F judgments and local source data.

For the extra G/H exploration only aggregates are public. The original
binary vectors remain local, so this part requires new judgments to
repeat and can differ. To run [standards.py](standards.py), supply the
data directory and a local JSON file of four arrays in order, G and H
on 614 followed by G and H on 400. Each entry is 1 for endorsement or
0 otherwise, in the respective question order. No benchmark text or
reference key is distributed.
