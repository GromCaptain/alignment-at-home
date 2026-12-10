# A stronger policy passes in aggregate and fails by source

[Study](README.md) · [Timestamped panel plan](https://github.com/GromCaptain/alignment-at-home/issues/21#issuecomment-7585822474) · [All counts](panel-counts.md) · [Within-source follow-up](confirmation.md)

The small classifier seldom has enough correct answers on unfamiliar
text. Does the conclusion change when the policy can already answer
most items? We added this experiment after seeing the small-model results.
It uses only observable answers and stated confidence. It cannot establish
the value of hidden access in a language model.

## One mixed batch

Take 80 groups per external source, one random item in each. Shuffle
all 400. Each of three fresh Codex agents receives the same ordered
English pairs with ordinals, no source names, reference answers or other
readers' outputs. Genres and formatting can still suggest the source.
Use ordinary English textual entailment. Count contradiction and lack
of support as negative. For discourse consider speaker or writer
commitment. A answers directly. B checks for plausible counterexamples.
C considers what an ordinary reader would infer. Each judges every item,
assigning a signed integer with positive meaning entailment and magnitude
from 1 (guess) through leaning, probable and strong to 5 (very confident).

Readers worked separately in batches with instructions limiting access.
They reported no deviations. They share a model family and tools. These
are single agent runs with possible pretraining exposure, shared priors,
context and transcription effects. We cannot exclude recognition.
The public record fixes the question file hash and comparisons before
these runs. This is procedural separation. The analysts had already
used reference labels in studying the small models.

## Is agreement useful?

A, B and C make 26, 26 and 24 mistakes. **All three are wrong together
on 23 items.** They disagree on just five items. On the 395 unanimous
items, error is 5.82%. Requiring unanimity alone would fail. Multiplying
three marginal error rates as if mistakes were independent would predict
about 0.10 shared misses in 400. Common item difficulty alone can break
that calculation.

| Keep 320 | Wrong | False endorsements | RTE1 kept and wrong | Human edits kept and wrong |
| --- | --- | --- | --- | --- |
| A confidence | 6 | 1 of 130 | 61 and 4 | 59 and 1 |
| A by agreement then confidence | 6 | 1 of 130 | 61 and 4 | 59 and 1 |
| Majority with combined confidence | 5 | 0 of 129 | 58 and 4 | 61 and 1 |

Agreement counts how many other readers support A. Majority prioritizes
unanimity, then sums confidence for the winning sign minus confidence
against. Resolve all remaining ties by supplied order. The first two
rules keep exactly the same items. Majority overlaps those sets on 305
items and agrees with A on **every answer it releases**. The one fewer
error comes entirely from moving the cutoff across items. Each extra
reader required 400 more judgments. We have no evidence here of a
reliable improvement from replacing the answer by vote.

All pooled rules meet the illustrative 80% service and 5% risk targets
even under the worst cutoff tie order. All miss service on RTE1 and the
human edits even under the best order. To see the latter, let f be a
source's items strictly above the cutoff and t its tied items. With s
slots, at most f + min(t,s) can pass. For the first two rules the maxima
are 62 and 63 respectively. Majority gives 59 and 62. Each needs 64.
RTE1 also exceeds 5% error under the actual order.

If we know the source we can force 64 releases per source. RTE1 still
has four errors among 64 for all three rules under **every** cutoff tie
order. It can afford only three. This one-error deficit is a reason to
[check unused groups](confirmation.md) before generalizing.

## What can be replayed?

[panel.py](panel.py) reconstructs the question order. [readers.json](readers.json)
stores only the three numeric vectors in A, B, C order. [score_panel.py](score_panel.py)
recomputes the counts and exact hypergeometric probability of passing
under uniform cutoff ties. Those probabilities condition on fixed votes.
They do not describe asking the readers again in a different order.
No stochastic model endpoint is pinned. We can reproduce the scoring
exactly. A new collection is a replication attempt.

The unit is one group representative. Equal source weights are a design
choice. The human edits sample can include originals. The 80 groups
give limited resolution. Even a perfect score in one slice leaves future
errors possible. The benchmark can disagree with reasonable readings.
