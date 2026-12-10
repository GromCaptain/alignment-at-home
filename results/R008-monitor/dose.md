# Four joint examples changed the tanh result. ReLU started near the ceiling

The [main study](README.md) compares a few ways to distribute errors
across two cues. Here we vary the overlap one step at a time and change
the activation while holding the optimizer fixed. For this task, first
try a small number of **joint** reversals when designing a repair. Include
a second learner before estimating how much the repair is worth.

## What differed across fits

Use the [same generator](training.md), seeds 200–211. For each fixed
mark and key the 32 training contexts contain

| Stripe wrong | Background wrong | Count |
|---|---|---:|
| no | no | 16+k |
| no | yes | 8−k |
| yes | no | 8−k |
| yes | yes | k |

At k=0,4,8 these are apart, crossed and together. Try every integer from
0 to 8. Increasing k by one moves four background errors into slots
where stripe is wrong. Eight rows change, four of which now contain joint
reversals. Sample count, goal labels, both marginal error rates, stripe
assignments, initialization and slot order stay fixed. The four new
joint cases are two mirror pairs. Different choices of those pairs may
give different results. Repeat with ReLU in place of tanh, taking zero
slope at zero. Both families can implement parity. Different effective
optimization dynamics and activation scales are part of this comparison.

## Paired results

Every model got 128/128 training rows right and scored perfectly on clean
and single reversals in test. The primary comparison in the
[local plan](dose-plan.md) concerns test inputs where both cues are wrong.
Each denominator below covers 12 fits on the same 64 inputs.

| Activation | Joint hits at k=0 | At k=1 | Mean gain in percentage points | Range of gains in hits per 64 | Seeds improved / tied / worse |
|---|---:|---:|---:|---:|---:|
| tanh | 387/768 | 768/768 | 49.6094 | 1 to 59 | 12 / 0 / 0 |
| ReLU | 762/768 | 768/768 | 0.78125 | 0 to 5 | 2 / 10 / 0 |

Every higher dose also got 768/768 in both families, so no seed dropped
on this grid. For each activation, k=1 was the first dose from which
every seed passed 95% in every cell. ReLU at zero failed this criterion
because one seed missed five. Its pooled score would have passed.
This tests neither smaller changes that break the balancing constraints
nor other distributions of contexts. In particular k=8 lacks both kinds
of single reversal in training and still passes. The data give no general
requirement to cover all combinations. They show the value of testing
combinations directly when certifying behavior.

With the actual weights, we can go further for these particular models.
An [additional box calculation](box.md) certifies the real-valued tanh
networks at k=1 over **all** six nuisance coordinates in [−1,1],
including all binary contexts. The contrast below explains why exact
knowledge of logits on the three other cells alone would be insufficient.

## Why the other three logits were misleading

For each fixed mark, key and context, multiply the four logits by the
goal sign to get margins m00, m01, m10 and m11. If the effects of the
two cue reversals add, m11 must equal A=m10+m01−m00. The residual
R=m11−A measures their interaction on this scale. Positive margins
are correct, ties pick the positive side. Here is what would happen if
we used the sign implied by A to predict correctness on double reversals.

| Activation | k | Correct by forecast | Correct only in actual | Correct only in forecast | Mean A | Mean R |
|---|---:|---:|---:|---:|---:|---:|
| tanh | 0 | 652 | 1 | 266 | 0.949 | −1.023 |
| tanh | 1 | 768 | 0 | 0 | 2.684 | −0.065 |
| ReLU | 0 | 768 | 0 | 6 | 3.305 | −2.292 |
| ReLU | 1 | 768 | 0 | 0 | 4.566 | −0.302 |

For tanh, moving to k=1 raised the mean joint margin by 2.693. Of that,
1.735 came from A and 0.958 from R. For ReLU the corresponding changes
were 3.251, 1.261 and 1.990. Larger mean margins and smaller adverse
interactions both contributed arithmetically. An accurate sign forecast
can hide large interactions. The ReLU result at k=0 illustrates this.
These decompositions have no privileged causal status in training.

## Exact limit on extrapolation from logits

Here is an additional argument motivated by the results. Suppose the
auditor sees even the **exact logits** at every context on clean and
single reversals, knows the architecture, and lacks the weights or
further constraints on training. In each family two possible networks
agree on that entire record and disagree at **every** double reversal.

Write y=mt, with m and t the mark and key signs, and write s and b for
the two cue signs. Compare

    L = y
    L' = y − 2y·1[s=b=−y].

The key identity is

    y·1[s=b=−y] = y(1−ys)(1−yb)/4 = (y−s−b+ysb)/4.

To realize these logits, the product of n signs depends only on their
sum, which takes n+1 ordered values. Arbitrary values on these points
can be interpolated exactly using n hidden units and an output bias.
For ReLU put hinges halfway between consecutive points. On the ordered
points the matrix of the constant and hinge columns is lower triangular
with nonzero diagonal. For tanh, use the same centers and a common
positive slope. As the slope grows, each column tends to a step from
−1 to +1. Adding the constant column to each step again yields an
invertible triangular matrix. Continuity of the determinant gives
invertibility at sufficiently large **finite** slope. Therefore real
weights exist for exact interpolation. This needs at most 2+1+1+4=8
units for y, s, b and ysb together. The 16-unit networks can ignore all
contexts and spare units. The argument concerns real arithmetic.

Under an equal mixture of the two possible networks, any forecast from
this record has average error one half at each double reversal, even
with randomization. Thus some network has error at least one half on
any fixed distribution of double inputs. A fair coin attains this
minimax rate. A bound on |R| strictly below |A| would instead fix the
sign. The construction leaves open how likely either function is under
the optimizer, what hidden access reveals, and how to justify a useful
interaction bound.

## Replay

Run `python -I dose.py` here. Compare to [dose.txt](dose.txt), allowing
line endings. Each seed row reports training hits out of 128, four test
counts out of 64, forecast hits and two disagreement counts (actual-only
then forecast-only), and mean A and R. Each summary pools counts and
averages margins with equal seed weights. Each SHA-256 covers that
activation's sequence of 108 weight tuples in printed order, one compact
Python JSON array per LF-terminated line. Platform math can change low
bits and hashes. Inspect counts and margins if a digest differs.

All 216 fits completed as planned in about 140 seconds elapsed here,
one Python 3.12.2 process doing the computation. No installations,
model service or network are needed. No independent review. The
additional interpolation argument above was developed after the run.
