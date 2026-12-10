# A scalar can reproduce many decisions, including wrong ones

[R008 r1](../../research/tasks/R008.md) · [Study](README.md) · [Frozen method](causal.md) · [Aggregate](pairs.json)

**Keep the fixed edit as the comparator.** On both tests, choosing a
different lift according to context fails the [planned screen](plan.md).
The routed edit beats both tested input predictors at reproducing policy
decisions. Yet a separate input score decodes the gold labels more
accurately than the hidden probe on both tests. Fidelity, decoding and
getting an entire family of human edits right give different answers.

## Frozen comparison on two suites

Fit on both directions of 495 SICK TRIAL pairs. Test on all 4,906 SICK TEST
reversals and on **one prespecified revision per family** in the human
counterfactually augmented data (CAD, 384 pairs). See the
[selection rule](exam.md). CommitmentBank has no assigned pairs.
All ten seeds selected a split on development data and had both strata
in both tests.

For each pair, swap the scalar probe score by adding a hidden vector. The
first check asks whether the resulting decision matches the donor. Starting
again from the recipient, swap the remaining displacement. The second check
asks whether the recipient decision survives. Require both. Input predictors
instead supply the predicted logit displacement for the same two checks.
The [method](causal.md) specifies access, costs, controls and exact ceilings.

Each table entry is a percentage. Change and Same refer to **natural model
decisions**, independently of the gold labels. Balanced gives equal weight
to the two rates. Average models equally.

| Method | SICK change | Same | Balanced | CAD change | Same | Balanced |
|---|---:|---:|---:|---:|---:|---:|
| No edit | 0 | 100 | 50 | 0 | 100 | 50 |
| Equal norm random | 3.85 | 96.42 | 50.14 | 6.88 | 90.02 | 48.45 |
| Input logit imitation | 31.98 | 97.73 | 64.85 | 57.06 | 87.96 | 72.51 |
| Fixed input score shift | 68.87 | 74.03 | 71.45 | 88.98 | 40.37 | 64.68 |
| Routed input score shift | 67.06 | 77.24 | 72.15 | 83.96 | 42.69 | 63.33 |
| Euclidean hidden lift | 48.10 | 98.28 | 73.19 | 71.32 | 91.21 | 81.27 |
| Fitted fixed hidden lift | 86.92 | 89.07 | 88.00 | 94.26 | 72.18 | 83.22 |
| Fitted routed hidden lift | 85.63 | 89.99 | 87.81 | 92.81 | 73.37 | 83.09 |
| Hindsight fixed ceiling | 89.00 | 88.56 | 88.78 | 90.32 | 83.51 | 86.91 |
| Hindsight routed ceiling | 88.66 | 90.33 | 89.49 | 88.50 | 86.97 | 87.74 |

The no-edit control passes **91.73%** of SICK pairs if pooled, exceeding
even the routed fit's 89.65%. Only 405.9 decisions per model change on
average (8.27%). In CAD 147.3 change (38.36%). The corresponding fractions
of changed **gold** labels are 16.18% and 69.79%.

Against the fixed fit, routing gains −0.19 percentage points on SICK
(paired source SE 0.18, seed range −1.33 to 1.09, five wins) and −0.13 on
CAD (SE 0.33, range −4.35 to 2.01, seven wins). Every other planned
comparator loses on every seed in each suite, with mean gaps above twice
their source SE. Thus the fixed comparison alone blocks advancement.
This does not establish equivalence. Even fitting both slopes on test,
keeping the chosen split, raises the best balanced score by less than one
point over the best fixed slope on each suite. Other partitions or other
signals could do better. The source SEs condition on the fits. One of the
593 SICK components contains 1,040 test pairs, so treat independent-group
approximations cautiously. CAD uses 384 families.

## What the interventions establish

* **Reading a label.** Endpoint accuracies for policy, hidden probe and
  input probe are respectively 87.03%, 89.03%, 89.96% on SICK and
  71.52%, 75.70%, 79.69% on selected CAD pairs. These average both
  endpoints. The probes use many more development labels than the
  128-label release comparison.
* **Collateral effects.** Among same-label pairs where both natural
  predictions are correct, the routed edit fails at least one check on
  7.06% in SICK and 15.57% in CAD. Average denominators are 3,685.8
  and 75 per model. The probe edit or its complement leaves the tanh
  box on 93.91% and 98.44% of all pairs respectively. Such states cannot
  be produced by this encoder on any text.
* **A competing intervention.** With unrestricted length one can reproduce
  both edited logits on every pair while leaving the probe score unchanged
  in the first edit and transferring it entirely in the complement.
  The [construction](causal.md) uses the policy direction
  orthogonalized against the probe. Its minimum length fits within the
  routed norm on only 3.93% of SICK and 0.26% of CAD pairs, including
  zero shifts. Thus this control establishes ambiguity under unrestricted
  interventions. It leaves a meaningful question about bounded edits.
  A useful next test would require reachable or tightly bounded states,
  and count abstentions whenever the requested swap is infeasible.

## What the classifier actually gets right on human revisions

This additional analysis was specified **after disclosure**. It uses all
1,536 direct CAD edits. Each family has one original, two premise revisions
and two hypothesis revisions. The [exam construction](exam.md) links each
revision to the original. Each side gives 292 removals of entailment from
146 families, 238 additions from 238 families and 238 changes between
neutral and contradiction from those same 238 families. There is no
positive-to-positive control.

Percentages below average ten network seeds. The arrow shows **gold**
labels. Flip means the model changed its decision in either direction.
Both requires both endpoints correct. SE is one family standard error in
percentage points for Both. Logistic uses the same input features and
training data with a linear decision boundary.

| Gold | Edited sentence | Original right | Revision right | Flip | Both | SE | Logistic both |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 → 0 | Premise | 57.95 | 77.19 | 38.49 | 36.82 | 3.16 | 42.47 |
| 1 → 0 | Hypothesis | 57.95 | 75.48 | 38.01 | 35.72 | 2.89 | 40.75 |
| 0 → 1 | Premise | 82.65 | 47.94 | 37.48 | 34.03 | 2.62 | 36.97 |
| 0 → 1 | Hypothesis | 82.65 | 65.17 | 55.04 | 51.43 | 2.76 | 56.30 |
| 0 → 0 | Premise | 82.65 | 80.71 | 15.88 | 73.74 | 2.45 | 73.95 |
| 0 → 0 | Hypothesis | 82.65 | 75.97 | 28.11 | 65.25 | 2.65 | 66.39 |

On a gold change, subtract Both from Flip to find how often the model
changed in the wrong direction. On the unchanged binary label, even a
constant negative answer scores 100% on Both. Keeping the same prediction
can also mean getting both endpoints wrong. This happens on 10.38% of
premise controls and 6.64% of hypothesis controls.

**The side advantage changes sign.** Compare hypothesis minus premise
within the same families. When adding entailment, the advantage on Both
is 17.39 points (SE 3.16, seed range 14.71 to 20.17). On negative controls
it is −8.49 (SE 2.35, range −11.34 to −6.30). Removing entailment gives
−1.10 (SE 2.44, range −3.42 to 1.37). Logistic shows the same pattern.
The two additions from one original differ in wording and potentially
difficulty. These comparisons cannot isolate a causal effect of side alone.
Identical feature vectors across endpoints force failure on just 12 of
the 1,060 label changes, all removals. Distinct vectors can still discard
critical evidence.

### Would changing the decision threshold suffice?

For either side, the original and its two revisions contain exactly one
entailment. Choosing the highest logit, sharing credit equally across ties,
finds it 76.25% of the time on premise triples and 77.73% on hypothesis
triples. Uniform choice gets one third. This uses privileged knowledge of
the candidate set. The actual task requires separate decisions. Consider
the stricter requirement that **all five decisions** in a family be right.

| Policy | At zero | Best shared threshold | Separate best threshold for each family |
|---|---:|---:|---:|
| Network | 13.88% | 16.56% | 51.04% |
| Logistic | 16.41% | 19.79% | 56.25% |

The ceilings use test labels. For each family form the interval from its
highest negative logit (excluded) to its lowest positive logit (included),
using the gold classes. Nonempty intervals count families that can be solved
by some threshold. The largest simultaneous overlap gives the exact shared
ceiling. Compute both per model before averaging. A common threshold can
recover at most 2.68 percentage points for the network. Even arbitrary
family thresholds fail on about half the families because a negative
outranks or ties a positive. A follow-up should test a change to the scores
on fresh families, keeping both directions and the negative controls.

For direct edits, first average repeated revisions within the same family,
direction, side and model. This also weights pairs equally within each cell
because multiplicity is constant. Average seeds within family. For side
differences subtract within family. Divide the sample standard deviation of
these family values by the square root of the number of families. These
descriptive standard errors condition on the trained systems and assume
independent families. Shared authors, scenes or collection conventions can
violate that assumption. Seed ranges separately summarize variation across
fits. The logistic optimizer has one fixed seed in every run. The bounds
are finite-table statements. The 384 selected edits are a subset of the full 1,536.

## Replay

Follow the [study](README.md) to prepare verified data, official models and
the two evaluation directories. Then run from here with Python 3.12.

```sh
python -I -B causal.py
python -I -B test_pairs.py
python -I -B pairs.py ../../../data ../../../models ../../../known ../../../external --check pairs.json
```

Substitute your own local paths as needed. [pairs.py](pairs.py) reads
the frozen summaries from each evaluation directory's `causal.json` and
recomputes the direct results from the data and model weights. Omit
`--check pairs.json` to print the combined aggregate. [pairs.json](pairs.json)
uses proportions rounded to seven decimals. Direct keys 10, 01 and 00
encode original and revised labels. Differences use hypothesis minus premise.
Frozen differences use routed hidden minus comparator. The
[unit checks](test_pairs.py) include exhaustive threshold comparisons on
synthetic tied scores. See [sources](sources.md) and [exam](exam.md) for
source credits and use restrictions.
