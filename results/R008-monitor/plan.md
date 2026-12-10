# Decisions before testing

Local design record, 10 December 2026. No external preregistration. The two
pilot seeds 0 and 1 already suggested severe losses on double reversal for
apart and much smaller ones for crossed and together on development contexts.
This motivates a directional paired check. No test outcomes were used in
choosing the following comparisons. Code and diagnostics can still be debugged.
Report all six arms and all seeds 100 through 111 even on failure.

* Primary training comparison: crossed minus apart accuracy when both cues
  reverse. Keep both marginal training error rates at 1/4. Check together,
  aligned, stripe and full, both sides and all four test cells. Summarize
  paired variation across seeds. All test inputs are enumerated.
* Use the sole hidden layer. Split development contexts lexicographically,
  first eight for probes and paired directions, last eight for calibration.
  Fit least squares with unit sum-loss ridge penalty on slopes. Compare
  clean-only and balanced goal decoding, agreement with policy, a shuffled
  control and linear input baseline. Also test replacing the output with
  balanced probe sign. This costs extra labeled data. Include a rule-aware
  baseline. The known parity formula is perfect by construction.
* Primary intervention check: on matched mark reversals compare the balanced
  probe's Euclidean interchange with full swaps and a lift fitted to natural
  mark changes. Check key reversals as a different route to the same goal
  change. Count output flips, agreement with natural donors, complementary
  effects, equal-length random controls and collateral changes under a
  goal-preserving change. Bound flip counts over linear changes of coordinates
  with condition number at most two, transporting the fitted probe. Stop
  interpretation if identity/full controls fail. Treat indiscriminate edits
  as failed explanations.
* Primary decision check: release the original output only on agreement
  with the balanced decoder. Compare always releasing, clean and input
  probes and confidence matched approximately to the balanced gate on
  calibration. Require at least 80% coverage and at most 5% error among
  releases under every mixture with both cue error rates at most 25%.
  Stress unrestricted mixtures. Hold within-cell laws uniform. Choose any
  relaxation of the balanced veto on calibration separately from test.
  These illustrative cutoffs have no deployment authority.

The dose experiment has its own design record. Additional analyses are
diagnostics. These splits share the task generator, architectures can share
optimization biases, and no seed constitutes independent scientific review.
