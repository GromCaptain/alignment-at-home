# From a readable goal to a release rule

[Study](README.md) · [Local plan](plan.md) · [Generator and optimizer](training.md) · [Measurement](study.py) · [Tables](report.txt)

## What was held out

Two pilot seeds informed the hypothesis. In the main run seeds 100–111
share the same 32 training, 16 development and 16 test contexts. Split
development contexts in lexicographic order, eight for fitting probes
and directions, eight for calibration. Each split enumerates every
mark, key, stripe and background combination in each context, including
mirrors. Thus the main test has 256 rows per model, 64 per error cell,
32 per correct side per cell. The development probes **do see** joint
reversals unless explicitly restricted. Holding out contexts differs
from holding out every example of a particular type throughout the study.

No checkpoint, layer, seed or arm is selected by test accuracy. All
72 final models got 128/128 training choices right. Inference here is
descriptive over fixed inputs and training seeds. Pairs share weights,
contexts and often endpoints. Treating every row as an independent
trial would give spurious precision. The per-seed primary gains out
of 64 are 51, 14, 22, 25, 6, 37, 18, 22, 61, 41, 36 and 11. Even
the smallest is positive. Generalizing to a population of tasks or
optimizers would require a sampling model.

## Three different measurements

1. **Read the goal.** Fit a linear score on the 16 hidden activations
   immediately before the final head. Minimize sum of squared errors
   to the ±1 correct side plus squared Euclidean slope norm. Include
   an unpenalized intercept. Positive or zero predicts right. Compare
   32 clean examples (both cues correct), all 128 balanced examples,
   and all 128 with labels randomly permuted once per seed. The last
   is a sanity check with dependent examples and few shuffles. Also
   fit the same balanced linear decoder on raw inputs. Every input
   coordinate is orthogonal to parity in the balanced design, giving
   a constant tie and 50% accuracy. A rule using mark times key gets
   100%. A fixed left or right choice gets 50%. Pure stripe is right
   exactly in cells 00 and 01, pure background in 00 and 10.
2. **Predict the policy.** Score each decoder against the unchanged
   output as well. On double reversals in apart, the balanced probe
   reads the goal perfectly but predicts only 55.2% of policy choices.
   The clean probe reads the goal on just 3.0%. The [label-budget
   comparison](budget.md) removes the obvious sample-size confound.
3. **Change the decision.** Pick the donor obtained by reversing mark
   alone, holding both visible cues, key and context fixed. Also reverse
   key alone to test transfer. Both change the correct side. As negative
   controls reverse mark and key together, or change stripe alone.
   Both preserve the correct side. A cue-dependent policy may legitimately
   show an effect in the latter measurement even though this is a task
   error on at least one endpoint.

For (3) the entire hook is the hidden vector. Identity and full-state
edits check the unchanged and donor runs directly. Read the resulting
logit with the original linear head. A partial edit transfers the donor
minus recipient balanced probe score times either the Euclidean or the
matched direction in the [geometry analysis](geometry.md). Fit the
matched direction on all 128 directed development mark changes from
the probe-fit contexts. Reuse it for all four donor rules. The complementary
edit transfers everything else. In each seed reuse 32 normalized Gaussian
vectors across rows and arms. For each partial edit compare a random
displacement of the **same hidden norm**. Its logit is exactly the old
logit plus length times the head dotted with the unit vector in real
arithmetic. These controls need not preserve probe score or natural inputs.

### Reading the tables

[report.txt](report.txt) gives percentages after equal weighting of seeds.
In the cell rows, left and right are unchanged policy accuracy by correct
side. Clean and balanced are goal decoding. Predicts is agreement of
the balanced probe with the policy. Shuffle and raw are goal decoding
controls. In edit rows, clean restricts the **recipient** to 00. Natural
is the full swap flip rate. Low and high average sharp per-model extrema
over hooks of condition number ≤2 for *this donor rule*, using stored
floating logits and score differences. A single hook must serve all
rows of that model. Different extrema and donor rules may require
different hooks. There is no distribution on hooks.

For each partial edit, flips and random count changed policy choices.
Miss counts disagreement with the natural donor policy. Complement
counts decisions changed by transferring only the residual. Joint
requires donor agreement **and** an unchanged residual-only decision.
Bound counts the sufficient strict margin test in geometry.md. Miss
and complement rates coincide over complete directed pairs by reversal.
Looking only at joint success can hide a policy that never responds.
The [interval test](fidelity.md) separates changed from unchanged pairs
and uses unordered pairs. Its exact rational arithmetic starts one
step earlier, from stored activations and weights.

| Apart, all recipients | Natural flips | Euclidean flips | Random | Matched flips | Random | Euclidean joint | Matched joint |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mark | 77.6 | 64.5 | 10.7 | 78.2 | 11.6 | 73.7 | 89.7 |
| Key | 77.6 | 64.6 | 10.7 | 79.2 | 11.6 | 73.9 | 84.9 |
| Both | 10.7 | 5.2 | 1.1 | 6.9 | 1.2 | 89.3 | 88.7 |
| Stripe | 22.4 | 5.1 | 1.5 | 6.2 | 1.6 | 77.5 | 77.5 |

On clean apart recipients the two goal-preserving edits never changed
the decision under either direction. A mark donor changes the correct
answer, so treating every corresponding flip as damage would be wrong.
There the full swap flips 55.2%, Euclidean only 3.6% and matched 57.6%.
Even matched misses the specific donor decision 20.6% of the time.
These are diagnostic edits, with no proposal to run them on live inputs.
A partial hidden state need not occur naturally. Replacing a score has
a clear mathematical meaning here, but may move unrelated features.

## Release test

A veto keeps the original prediction only when its decoder agrees.
For confidence, keep logits whose absolute value exceeds or equals a
threshold. Match the count kept by the balanced gate as closely as
possible on all calibration rows, preferring fewer releases at a tie.
This does not match coverage under every shift. Replacement always
uses the balanced decoder. The [risk calculation](risk.md) tests each
model individually. Table entries count qualifying apart seeds out of 12.

| Policy | Primary | Up to twice each within-cell weight | Any cell mixture, uniform within |
|---|---:|---:|---:|
| Original | 2 | 1 | 0 |
| Clean veto | 0 | 0 | 0 |
| Balanced veto | 11 | 7 | 2 |
| Confidence | 7 | 2 | 1 |
| Linear raw input veto | 0 | 0 | 0 |
| Replace | 12 | 12 | 12 |

Relaxing the balanced veto with an override probability chosen using
test labels could pass all 12 primary cases. Transferring the probability
chosen on calibration passes only seven. Using the fixed strict gate
did better. Its gain over the original comes with deferrals and extra
probe labels. Neither aligned nor stripe passes on any seed under any
listed primary rule. Together, crossed and full pass on every seed even
without monitoring. Probe access is most useful here in the intermediate
case where a good representation coexists with a bad head.

The generated detail JSON retains counts by seed, cell and side, decoder
agreement, edit controls by cell, thresholds and model hashes. The two
gate JSON files retain denominators and wrong releases. Pilot mode uses
development calibration as a stand-in test and must never be pooled with
the final outputs. See [replay](README.md#replay).
