# How many joint reversals to include?

Local plan, 10 December 2026, after the two tanh pilots in
[training.md](training.md). No external registration. The author of this
extension has not inspected test outcomes. The main analysis uses other
seeds but shares the partition, generator, optimizer and pilot evidence.

Run all 216 fits on one CPU. Use seeds 200 through 211 and both tanh and
ReLU (zero derivative at zero), with identical initialization and optimizer
settings. Vary k from 0 to 8. Stripe errors occupy shuffled context ranks
0 through 7 for each key. Background errors occupy ranks 8−k through
15−k. Mirror both marks. Each increment moves four background errors
into stripe errors, changing eight of 128 rows and keeping both error
marginals fixed even conditional on mark and key. Report failures.

* Primary question for each activation. Does the smallest dose increase
  double-reversal test accuracy on average? Give paired seed differences
  from k=0 to 1, including range and signs. Do not select a winning seed.
* Report all test cell counts, training accuracy, departures from monotone
  double-reversal accuracy, and the smallest k (if any) where every tested
  seed scores at least 95% in each cell at this and all larger doses. This
  is a grid summary, with no claim about new seeds or other assignments.
* Match all four logits within each test mark, key and context. Multiply
  by the goal sign. Compare actual margin m11 under double reversal with
  A=m10+m01−m00, its forecast under additive effects of the two error
  indicators. Record how often nonadditivity changes correctness in each
  direction. Split average margin changes into changes in A and changes in
  m11−A. This diagnoses the learned function. It cannot identify a unique
  training mechanism. Report each architecture separately since logit
  scales can differ.

The test set enumerates each cell. Shared contexts and matched initial
weights make pooling examples as independent trials inappropriate.
