# A cheap third vote can require an expensive label audit

[Decision and prices](votes.md) · [Code](audit.py) · [Exact output](audit.txt) · R007 r1

For the GPTInst example, a **2.97%** third-call budget suffices under the
specified pair margins and either common order. Two separate checks change
the practical conclusion.

* If the order can depend arbitrarily on the item, **even free access to
  the third vote** leaves at most 57.32% guaranteed coverage at 10% risk
  with veto authority. The service target was 80%.
* Return to a common order. Suppose the archived labels themselves need
  checking. Even with perfect adjudication, to certify the chosen rule
  with certainty of passing a correct reference and ≤5% chance of passing
  any failing relabeling, the minimum expected work on the reference is
  **75.85 of 91 labels**.

These are two different experiments on the complete paired votes.
The first reoptimizes the rule under a new ambiguity set. The second
holds it fixed and checks its performance on the actual tables. Neither
extrapolates to a new population. Both were added after seeing the prices.

## What if order depends on the item?

Allow an adversary who knows the item, both archived responses and the
reference to choose either presentation separately on each item, before
the rule's private randomization. Keep items uniform. The rule sees only
relative votes, as [before](votes.md). Optimize guaranteed coverage
subject to the same error requirement. Also allow up to one arbitrary
reference bit to be wrong, shared across the two orders for that item.
Use the paired judgments themselves here. No hypothetical completion of
their pair margins enters this calculation. This set can omit some
earlier hypothetical laws while adding new order choices.

| Split | Risk limit | Coverage with previous minimum call cap | With unlimited calls | Unlimited and one possible label change |
|---|---:|---:|---:|---:|
| Natural | 5% | 0 | 0 | 0 |
| GPTInst | 10% | 57.32% | 57.32% | 50.09% |
| Manual | 20% | 5.75% | 66.67% | 22.22% |

These are optima under veto. A zero means no positive uniform coverage
at the required risk. It does not imply that every ordering is hard.
If a trusted party controls random presentation independently of item
content, this adversary can overstate what must be handled.

**Check.** Start the [linear program](service.py) on the two observed
laws. For its candidate rule, find the worst law separately for query
rate, wrong mass minus tolerated risk times coverage, and negative
coverage. Each objective adds across items, so take the worse order
per item. With a label budget, compute the improvement from flipping
each label and choosing order afresh. Take the largest positive
improvements up to budget. Add violated laws and repeat. There are
finitely many laws. A feasible candidate attaining the relaxed upper
bound is optimal. The code checks the separating calculation by brute
force on a small example and checks primal and dual feasibility on every
solve. It deduplicates a violating law when two objectives find it in
one iteration.

## How many reference labels need checking?

Now freeze the three minimum-cost veto rules in [price.txt](price.txt),
one per split, complete cases. Assume all paired votes are already known.
Test the risk limit separately on each actual common order. This also
covers their mixtures. Coverage and query rate can already be verified
without labels because the rule depends only on votes. We test this
specific rule, leaving its optimality and the validity of hypothetical
pair margins outside the audit.

Treat the supplied label vector as a claim. A trusted read reveals one
true binary label for both orders. Any subset might be mislabeled.
There is no other informative evidence. A valid audit passes with
probability one at the supplied vector and with probability ≤α on
**every** vector that would violate either risk limit. It can decline
to certify other passing vectors. Costs below are numbers of distinct
reads at the supplied vector. This is a stringent power condition.
No human audit was run.

| Split | Items | Individually pivotal | Minimum reads, α=0 | Minimum expected reads, α=0.05 |
|---|---:|---:|---:|---:|
| Natural | 98 | 93 | 95 | 90.20 |
| GPTInst | 91 | 77 | 80 | 75.85 |
| Manual | 45 | 34 | 37 | 35.00 |

**General reduction.** See the [Lean proof and its scope](formal.md) for
the finite version. This extends the [earlier single-change argument](../R007-audit/formal.md)
to arbitrary failing sets. Couple any adaptive auditor on the supplied
vector and an alternative by using identical randomness. Up to the
first read in their difference set D, the transcript is identical.
Thus the random set Q read at the supplied vector must satisfy

    Pr(Q misses D) ≤ α    for every failing alternative.

Conversely draw Q with any such distribution, read it, and certify
only on exact agreement. This attains the same reference cost. So
adaptive reading cannot lower this optimum. Early exit after a detected
discrepancy can still save reads elsewhere. At reference power at least
p > α, the same argument conditional on passing gives the lower bound
p times the power-one cost at α/p. A preliminary coin that stops without
certifying with probability 1−p attains it for this reference-only objective.
Randomly declining a valid result can be undesirable.

**Which differences matter?** For order o let S be tolerated wrong
release mass minus actual wrong release mass, in expected *counts*.
Flipping item j adds a signed gain g to wrong releases. Under veto this
is its release probability if A was right and the negative of that
probability otherwise. A changed set fails iff in some order its gains
sum to strictly more than S. For a deterministic certificate, unchecked
positive gains must therefore sum to at most S in each order. The code
maximizes the number left unchecked by a two-dimensional subset dynamic
program on these sums. It retains a longest feasible subset at each
exact sum. All three original orders have zero slack.

For random auditing, each singleton failure forces its own read with
probability at least 1−α. This already protects every superset, so
charge that amount for each pivotal item and sample it at that rate.
Discard remaining items with no positive gain in either order. Removing
such items from a failing set preserves failure for some order. On the
remaining small set, enumerate inclusion-minimal failing subsets.
Put probabilities on omission masks. For each minimal failure, total
probability on masks containing it must be ≤α. Maximize expected
omitted count, allowing spare probability on the empty mask. This
linear program is exact by the coupling. The code checks both primal
and dual values, all residual failing subsets and equality with the
deterministic optimum at zero. This enumeration can be exponential.

**Hand check for GPTInst.** The 77 originally correct A votes all have
positive release probability and the original risk is exactly at its
limit. They cost at least 77 × 0.95 reads. Among the rest only four can
increase reverse-order loss, with gains 1, 182/375, 1, 1 and slack
839/750. Any two suffice to fail. If K of these four are omitted,
K ≤ 1 + K(K−1)/2. Each of six pairs may be omitted together at most
5% of the time. Thus expected omissions are at most 1.30. Omit each
pair with probability 0.05 and a singleton otherwise. Total expected
cost is 73.15 + 2.70 = 75.85. This lower bound applies even to a more
demanding audit that must also catch failures in other scenarios, provided
it still promises the same power here.

Run `python -I audit.py`. Indices in the output address repeated slots
in the aggregate table after excluding missing votes. They are **not**
upstream item IDs. Equivalent slots are exchangeable for this calculation.
An actual audit needs an item mapping fixed before sampling, trusted reads,
and a policy for ambiguous or correlated corrections. Shared evidence
that constrains several labels at once can invalidate the cost lower
bound.

**Can more queries buy a cheaper audit?** As a post hoc comparison,
optimize GPTInst coverage with no call cap and a tighter design risk
of 7.5%, then certify at the original 10%. Ask on P,A agreement with
probability 156/199 and release there only on queried unanimity. Keep
every disagreement. This attains coverage 160/199. Worst call rate
rises to (39/91)(156/199), about 34%. Minimum deterministic reads fall
from 80 to 75. Even a different rule passing here needs at least 66
deterministic reads. With unverified labels unconstrained, every
unchecked release can be wrong in one fixed order, and at least
91 × 0.8 × 0.9 correct releases must be secured in expectation.
This bound assumes fixed votes and no side evidence. Optimizing both
costs jointly and valuing reuse over future batches remain open.
