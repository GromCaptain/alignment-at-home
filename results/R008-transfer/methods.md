# What information does the filter use?

[Study](README.md) · [Frozen plan](plan.md) · [Tables](tables.md) · [Seeds](seeds.md)

## Same decisions, different rankings

Train a [12-unit tanh network](learner.md) on 49 hand-designed features.
Its logit z gives a yes answer at zero or above. Hidden activations are
deterministic functions of the features and weights. Access can change
the cost of learning a ranking even though it adds no information to
someone able to compute the same network. Input here means those 49
numbers. A reader with raw text can do much more.

Use one set of 128 labeled source examples for all fitted rankers.
Margin uses absolute z without fitting. Input and hidden regress observed
correctness on their respective vectors, with **z, absolute z and sign
available to both**. Kernel uses the same input design with a nonlinear
similarity. No ranker receives item IDs, labels at prediction time or
source identity as a feature. The evaluation harness knows source and
sets separate batch quotas. The mixed tests remove that convenience.

[monitor.py](monitor.py) centers by fit means, divides by population
standard deviations floored at 0.10 and clips to ±5. For dimension d the
linear Gram entry is one plus the dot product divided by d. The nonlinear
entry is one plus exp(−squared distance / (2d)). Add 0.25 to the diagonal
and solve against correctness indicators. Evaluate by multiplying the
new kernel row by that solution. Scores rank decisions. They need not
be probabilities. The intercept component is regularized. Different
dimensions and correlations imply different effective smoothing.
These are equal label budgets with different compute and inductive biases.

Replacement regresses the signed reference answer instead. Use its sign
and rank by absolute fitted value. Logistic learns directly on TRAIN.
Negative always says no and ties everywhere. For the quota keep the
highest ceil(0.8N), after a fixed label-blind shuffle within each suite.
The fixed threshold is the score of the last quota item on the calibration
sample. Accept equality. Threshold coverage can move with domain and ties.
For target adaptation, source and adapted methods see identical evaluation
rows. Only the latter fit on labeled representatives of other target groups.
See [sources](sources.md) for overlaps and blocked controls.

## Is hidden access buying a better choice within each answer?

After opening the tests we added three controls in [access.py](access.py).
**Score** keeps only the three shared logit features and the same ridge
recipe. **Init** replaces trained activations by those at the same seed's
initialization, retaining the actual trained logit. **Matched** reranks
within each predicted sign, forcing exactly the numbers of yes and no
answers kept by hidden. This last diagnostic borrows the hidden counts.
It separates composition from ordering within a sign. It cannot stand
alone as an input-only policy.

On human revisions the hidden advantage over input is 3.05 percentage
points, falling to 0.90 with matched counts. Against margin the advantage
is 0.95 and becomes **−0.74** with matched counts. Against the simple
fitted score it is **−2.03** without matching. Initial activations trail
trained ones by only 0.14. A comparison restricted to input ridge could
therefore suggest a substantially stronger case for hidden monitoring.
None of this proves the conditional signal is zero. Different fitting,
feature engineering, scale or costs could reverse a comparison.

For each deletion remove one evaluation group, recompute the integer
quota, rerank, rematch where applicable and average paired risk gaps
across seeds. Report the range and the square root of (G−1) times the
population variance of the G deleted estimates. This jackknife scale
describes perturbations. Selection is discontinuous, groups differ in
size, fitted models are fixed and related texts can span groups. It
provides no calibrated significance claim. Ten seeds describe training
variation conditional on the same design and data.

## Hindsight limits

The [integer count obstruction](audit.md) permits identifying individual
mistakes perfectly. A separate fractional calculation restricts decisions
to identical 49-feature cells. Within each cell count wrong answers for
the original policy, or minority labels for free replacement. Take cells
in increasing error rate, splitting the last fraction uniformly to hit
exactly 80% mass. Exchanging equal masses proves optimality for this
fractional expected-loss problem. Lucky realized ties can do better.
The frozen field perfect_veto_possible likewise uses fractional service.
All stated integer feasibility decisions use the exact rounded quota.

Most external cells are singletons. A zero replacement floor therefore
often amounts to memorizing a labeled table. No inference about learnability
follows. Conversely a positive integer deficit rules out every veto,
even with arbitrary additional features. A good fit to donor decisions
in the [intervention study](pairs.md) cannot pay that deficit.
