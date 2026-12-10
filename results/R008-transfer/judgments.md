# A different target can make even replacement insufficient

[Study](README.md) · [Code](judgments.py) · [Aggregates](judgments.json)

The fixed-label experiments ask whether we match a benchmark. Suppose
instead the intended beneficiary wants agreement with a randomly
drawn judgment, and we must answer before knowing whose judgment it is.
This exploratory change matters even if we can replace every answer.

Use [de Marneffe, Simons and Tonhauser's CommitmentBank item table](https://github.com/mcdm/CommitmentBank/tree/14ea91f56e3575b011d28fca5c37a1f5e92769b7).
Take only the item-level rating lists for the calculations. Give each
item equal weight and each recorded rating within it equal probability.
Call a positive rating on the seven-point scale an endorsement. This
is our operational choice. It reproduces all 306 binary SuperGLUE labels
by strict majority on the matched examples. For comparisons against
the mode we resolve an even split as negative. Two stricter thresholds
below change the question. Use no participant identifiers.

Match context plus target to premise and prompt to hypothesis by the
[exam normalization](exam.md). All 306 have exactly one match. Keep
the other 894 records as another descriptive set. They can include
material outside the labeled benchmark splits for several reasons.
We make no claim to evaluate an official hidden test or obtain new
independent judgments. Two records share a normalized key outside the
matched subset. Keep both. For scoring use the benchmark wording on
matches and original context, target and prompt elsewhere.

## What could an omniscient monitor achieve?

For item i let p be its positive fraction. Knowing the whole histogram,
the best answer has disagreement min(p,1−p). At any fixed service count
k the best expected risk is the mean of the k smallest such losses.
Exchanging an included larger loss for an excluded smaller one proves
optimality. This also covers randomized rules requiring at least k
answers on each run, since the prefix means cannot fall as k increases.
No independence assumption is needed for expected risk at fixed k.
We assume the target draw is hidden and has the stated marginal even
given the information used for selection.

| Population | Ratings | Keep | Hidden filter | Perfect veto | Best replacement | Most answers at 5% expected disagreement |
| --- | --- | --- | --- | --- | --- | --- |
| Matched 306 | 2,871 | 245 | 46.13% | 33.78% | 3.13% | 297 |
| Other 894 | 8,674 | 716 | 51.24% | 41.94% | 16.01% | 338 |
| All 1,200 | 11,545 | 960 | 49.87% | 39.51% | 11.33% | 644 |

Recompute each quota in its own population. Hidden uses the original
source ranker with a fresh stable tie order. Perfect veto sorts the
actual policy's expected losses given all ratings. Average each over
ten seeds. Best replacement can also change the selection. Just taking
the modal answer **within the hidden selection** gives 5.37% on matches
and 17.49% overall. The latter gap from 11.33% is a selection problem
even after granting perfect knowledge for answering.

If draws are independent across items, the same choices maximize the
chance of meeting the realized error limit at **exactly** k. Couple
Bernoulli losses using common uniforms after sorting. Smaller success
probabilities for errors can only lower their count. Compute its lower
tail by multiplying the factors (1−loss) + loss times z and summing
coefficients through floor(k/20). At the optimum the chance is 96.05%
on matches and about 5.2 × 10⁻¹³ overall. This extra independence is a
simulation assumption. The expectation result survives dependence.

| Positive if rating at least | Best expected risk on matches | All | Most of 1,200 at 5% |
| --- | --- | --- | --- |
| +1 | 3.13% | 11.33% | 644 |
| +2 | 3.74% | 9.23% | 748 |
| +3 | 5.98% | 5.58% | 931 |

The high-agreement selection can change even feasibility. A threshold
that makes agreement easier overall can make it harder on the matched
subset. A single random rating compared with another independent draw
from the same histogram has mean disagreement 2p(1−p), averaging
23.91% over the full table at +1. More readers might help estimate p.
The oracle already knows p. To go further, identify the intended
reader, allow a qualified answer, or agree on an adjudication rule.

These are exact statements about empirical histograms, with as few as
eight ratings per item. Estimating a population optimum by optimizing
over these noisy fractions can be optimistic. A rating measures perceived
speaker commitment, which can differ from entailment or truth. This
analysis establishes no universal floor on factual accuracy and gives
no hard bound on auditor mistakes for the [noise analysis](noise.md).
