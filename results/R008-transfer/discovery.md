# Prospective discovery of groups with elevated error

Can a short text rule learned from a small labeled sample find more errors
than an equally large review queue based on confidence? A second question
is whether examples from the target setting improve discovery over source
examples. The model stays fixed. A rule can identify a useful warning
without identifying the cause of the model's mistakes.

## Data boundary and use

`discovery.py` takes lists of `(group, premise, hypothesis, label, logit)`.
Groups are strings. Label 1 means entailment and a nonnegative logit predicts
1. Use one preselected row per adaptation group. The discovery function
rejects duplicate group IDs. The caller must enforce disjoint adaptation
and evaluation groups, preserve the same classifier across comparisons,
and report how groups and rows were sampled. Use comparable source and
target adaptation budgets. Source examples used to train the classifier
may underestimate its errors and would confound a transfer comparison.

```python
import discovery

source = discovery.discover(source_adaptation)
target = discovery.discover(target_adaptation)
source_result = discovery.evaluate(source, held_out)
target_result = discovery.evaluate(target, held_out)
transfer = discovery.compare(target, source, held_out)
```

Fit both rules before inspecting evaluation results. Repeat separately
for each frozen classifier. The returned objects contain aggregate counts,
feature names, thresholds and statistics. The feature cache holds at most
16,384 text pairs in process memory. No input examples or identifiers are
returned. The discovery algorithm was designed without access to the
evaluation shifts or examples and checked on synthetic inputs. It uses
the same designer's previously developed TRAIN-informed learner features.

## Fixed search

The 114 coordinates include all 49 unstandardized classifier inputs and
65 extra surface cues. The extra cues use lowercase ASCII letter runs and
digit runs. On each side they check a fixed word list, three suffixes,
opening words, repetition, pronouns, quantifiers, possible relative clauses
and comparisons, digits and commas. Pair cues compare first and last tokens,
bags, sequences, counts of added and deleted token types, and complete
reversal of the order of first occurrences of at least two shared types.
These extra cues give the search information outside the model input.
An association with an extra cue may arise from correlations or labeling.
The search never invents text literals from individual examples.

For each coordinate try both sides of each split, expressed as
`<= cut` and `> cut`. In sorted adaptation values of length n, use
zero-based ranks floor(j(n−1)/4) for j in {1, 2, 3}. Also split at zero
(lower side ≤ 0) and one (lower side < 1). Express those two splits using
the greatest observed lower-side value. Drop empty splits and duplicate
cuts within a coordinate. This choice fixes how a rule extrapolates to
unseen intermediate values.

Search individual predicates and conjunctions on two distinct coordinates.
Require at least max(6, ceil(0.08n)) flagged rows, at most floor(n/2),
at least three captured mistakes and a strictly higher flagged error
fraction than the full adaptation sample. These safeguards apply only at
fit time. In particular a tiny or accurate sample can yield no eligible rule.
In that case flag nobody. Never adjust thresholds to evaluation labels.

Rank eligible candidates by the Wilson lower endpoint for their flagged
error fraction with z = 1.96. This discounts small supports. It has no
post-selection confidence interpretation across the many candidates.
Break ties by fewer predicates, then more errors caught, then first in
enumeration order. Enumerate literals in feature order, ascending cut and
lower side first. Visit pairs by later literal, then earlier literal.
Distinct expressions with identical masks can both count toward
`eligible`. The output `rule` allows one or two predicates. The nested
comparator `single` allows one, with the same search and ranking criteria.
Both can select the same expression. Adaptation metrics are descriptive.

## Evaluation and paired contrasts

All evaluation metrics weight rows equally. For n rows, E errors, K flags
and C flagged errors, precision is C/K, recall is C/E, lift is Cn/(KE)
and error after abstaining on flags is (E−C)/(n−K). Divide `flagged` by
`n` for the review fraction. Undefined ratios are JSON null.

As a separate intervention, veto changes each flagged positive prediction
to negative. It corrects flagged false positives (`veto_fixed`) and harms
flagged true positives (`veto_harmed`). It cannot recover false negatives.
Veto accuracy is the original accuracy plus (fixed−harmed)/n. A high
error lift alone need not justify this action.

For each selected rule the margin comparator flags exactly K evaluation
rows of lowest absolute logit. Ties use ascending SHA-256 digest of the
UTF-8 concatenation of group, premise and hypothesis, each preceded by its
decimal character length and a colon. Remaining ties retain input order.
The comparator sees the evaluation batch and the rule's realized review
budget. It uses no labels to order examples. Matching total review counts
can leave different numbers of positive decisions subject to veto.

`vs_margin` gives rule minus margin. `compare(first, second, rows)` gives
first minus second on the same examples at each rule's own coverage.
Read this transfer contrast alongside both review fractions. Each entry
is [estimate, approximate group standard error]. For recall differences
use row numerator a equal to the difference of flag indicators times the
error indicator, with denominator b equal to the error indicator. For
veto accuracy differences use the difference in correctness after veto
and b = 1. For ratio t = sum(a)/sum(b) and G groups, form group totals
of a−tb. The standard error is the square root of G/(G−1) times the sum
of squared group totals, all under the root, divided by sum(b). It is
undefined with fewer than two groups or zero denominator.

This approximation treats groups as independent and the fitted rules,
classifier and realized flags as fixed. It omits re-selection, margin
cutoff variability, dependence across groups, repeated seeds on shared
examples and multiplicity. Sparse errors can give misleadingly small
standard errors. Report counts and avoid pooling seeds as independent
replications. Poor held-out lift, little gain over margin, or more veto
harm than benefit would weaken the case for using the rule.
