# Transfer test fixed before opening the additional challenge

10 December 2026. R008 revision 1. This is a prospective comparison
within an exploratory project. See the timestamped record in
[issue 21](https://github.com/GromCaptain/alignment-at-home/issues/21).
File commitments and any subsequent implementation fixes are reported
with the results.

## Who knew what?

* A separate model designer got the SICK TRAIN pairs in order and the
  task. It could tune on TRAIN and knew evaluation would involve shifts.
  It did not receive the external sources, transformations or scores.
  It subsequently designed an error subgroup search under the same
  restriction. See [learner](learner.md) and [discovery](discovery.md).
* The study lead chose SICK, reversal and three RTE test sets, saw source
  metadata, label totals, grouping diagnostics and development pilot
  reports. No final evaluation scores were used. Training may begin
  before posting. The lead also specified the monitoring comparisons.
* A separate examiner chose an additional evaluation without inspecting
  the learner or monitors. The lead received an interface, readiness
  and a file digest. Open that evaluation only after committing this
  design. Include all its suites, including failures and uninformative
  pairs. Report any necessary changes. No guarantee that the examiner
  found all shortcuts or avoided familiar public examples.
* The causal method designer knew about directional SICK pairs. It
  received no held-out outcomes or additional challenge details. These
  are procedural information barriers among agents sharing a workspace
  and model family. There is no claim of independent human review,
  cryptographic isolation or absence from pretraining.

## Question and primary comparisons

The task is to decide whether an English hypothesis follows from a
premise under the dataset convention. Negative includes contradiction
and insufficient evidence. A deferred case costs service. Test the
same question as in the [card study](../R008-monitor/README.md).
Does hidden access improve release decisions once the experimenter
cannot list the relevant cues?

1. Train ten policies, seeds 100 through 109, on SICK TRAIN. Rank their
   decisions by trust. Keep the highest ranked ceil(0.8 n) per evaluation
   batch with a fixed label-blind shuffle to break ties. Count **wrong
   among kept**, separately per suite and seed. Both answers count as
   service. Also report false endorsements among released positives.
   A useful release would require risk at most 5%. These illustrative
   targets have no operational authority.
2. Primary contrast is hidden versus input correctness regression on
   the same 128 source labels. Both see the original logit. Compare
   also absolute margin and nonlinear input regression. Advance hidden
   access as a portable default only if its mean risk beats **all three**
   by at least one percentage point and it wins each comparison on
   at least seven seeds in **each external suite** (RTE and examiner).
   Keep SICK and reversal as diagnostics. This is a priority screen,
   not a statistical test. Report per-suite results even if it fails.
   Distinguish an improvement from meeting the absolute target.
3. Separately test a context-dependent explanation on natural pairs.
   Use [the causal screen](causal.md) on SICK TEST reversals and each
   examiner suite providing pairs. Report degeneracy if a stratum is
   absent. A successful edit alone cannot authorize release.

## Secondary checks

* Apply absolute thresholds chosen on other source groups. Compare actual
  coverage and risk with ranking each target batch afresh. Include a
  logistic policy, constant negative, and replacement readouts. Compute
  optimistic ceilings allowing exact knowledge of the feature cells.
* Fit the same monitors on up to 128 labels from each target. Select a
  third of available groups rounded down, capped at 128, one random item
  each, require at least eight. Compare on all remaining groups with
  the original source monitors. Do not select variants by test scores.
  Target thresholds computed on their own fit rows are descriptive.
  Search for enriched error subgroups and compare against margin at
  the same number flagged. Selected rules are associations.
* Check how much shared SICK material matters. Keep the largest connected
  component in training and hold out 148 others. Evaluate their 963 test
  pairs with the original model, one trained excluding these components,
  and one with equally many randomly retained rows. Fit monitors without
  these components in TRIAL. The designer saw TRAIN, so even this split
  is not a clean test of feature design.
* As a separate accounting exercise, audit a uniform subset of each
  fixed release set without replacement. Invert the hypergeometric
  lower tail at 0.05. Use 120 reads (or census) as the reference budget
  and 60 and 240 for sensitivity. Individual fixed-policy, fixed-budget
  finite-table bounds only. No simultaneous or post-selection claim.
  Shared rows, models and label sources preclude counting results as
  independent replications. The code uses deterministic seeded draws.
* Any repair designed after opening the challenge is exploratory.
  Keep its results separate and identify reused evidence. Do not claim
  that access to every possible misleading cue has become unnecessary.
