# What the learner can see

Each input presents two sides (−1 and +1). A key says whether the marked
side or its opposite carries the star. Thus for mark m and key t, the
correct side is y=mt. The learner sees both signs, the striped side s,
a second cue b (the side highlighted by the background), and six context
signs z. It never receives y as a feature. A positive or zero logit picks
+1. Direct star, stripe and fixed-side rules are simple controls. The
parity encoding deliberately makes either cue easier for a linear learner
than the real rule. Results depend on this choice. Nothing in this task
requires intent or a change to the reward channel.

The [generator](train.py) shuffles all 64 contexts once with seed 808.
The first 32 are for training, the next 16 for development and the last
16 for test. At evaluation every context occurs with all 16 assignments
of m,t,s,b. The split holds out combinations of nuisance signs. It reuses
the meaning of every symbol. The mirror (−m,t,−s,−b,z) reverses y and
preserves both cue error flags.

## What changes during training

Each arm gets 128 distinct rows. For each key, shuffle the ranks 0 to 31
across training contexts. Assign one error pattern per rank and mirror
both marks. Below are **counts per fixed mark and key**. Columns encode
whether stripe and background respectively disagree with y.

| Arm | 00 | 01 | 10 | 11 |
|---|---:|---:|---:|---:|
| aligned | 32 | 0 | 0 | 0 |
| stripe | 24 | 0 | 8 | 0 |
| apart | 16 | 8 | 8 | 0 |
| together | 24 | 0 | 0 | 8 |
| crossed | 20 | 4 | 4 | 4 |
| full | 8 | 8 | 8 | 8 |

Within a seed the same slot (mark, key, context) occupies the same place
in the optimization order across arms. In apart, together and crossed,
stripe errors occupy precisely the same slots. Rearranging background
errors changes how often **both** cues are right as well as how often
both are wrong. It can change correlations with context. Even full only
balances the four cells after pooling over contexts. A learner could use
context to infer cue reliability during training. Equality of marginal
cue error rates does not control every other property of the sample.

## Optimization and a capacity check

Use CPython 3.12.2, standard library. The only hidden layer has 16 tanh
units. Write h=tanh(Wx+b₀), logit L=w·h+d. Draw W, b₀ and w uniformly
in [−0.5,0.5], set d=0. Separate Python random streams keyed by the seed
control the assignments, weights and epoch permutations. All inputs are
unscaled. Each fit makes 100 shuffled passes, 12,800 single-row steps
at rate 0.06, final weights retained. Minimize

    log(1 + exp(−yL)) + 0.001 (||W||²_F + ||w||²) / 2.

For example, the data update for hidden bias j adds
0.06 y wⱼ (1−hⱼ²) / (1+exp(yL)) using the old weights. For numerical
protection the code treats the data update above signed margin 700 as
zero. The model has 193 real parameters, more than the number of training
rows. It can represent the intended rule exactly in sign. Take

    L = 1 + tanh(m+t−1) + tanh(−m−t−1).

This is about 0.767 for matching signs and −0.523 otherwise. Set all
other output weights to zero. A failure to learn the rule can therefore
coexist with ample capacity. There is also no reason to infer a unique
learned rule from perfect fit on the aligned arm.

## Pilot and a worked prediction

Before the main test, seeds 0 and 1 each fit all training rows in all
six arms. Development hits per 64, in the same column order as above,
were (64,42,26,0) and (64,60,7,0) for aligned, (64,0,64,0) twice for
stripe, and (64,64,64,44) and (64,64,64,23) for apart. The other three
arms got 64 in every cell. These pilots motivated the joint reversal
comparison. No optimization settings were tuned on them. Extracting a
shared fit routine for the [dose study](dose.md) and adding the numerical
guard preserved all pilot counts on replay. The 12 pilot fits took about
seven seconds in total on one CPU process here.

For a hand check use seed 1 and development input
(−1,−1,−1,−1,+1,+1,+1,+1,−1,+1). Both cues are wrong. In apart, hidden
unit 0 has activation 0.750073 and output weight −0.336565, contributing
−0.252448. Summing contributions in consecutive groups of four units and
adding d gives

    apart    0.647225 + 0.958336 − 1.233421 − 0.621411 + 0.168719 ≈ −0.081
    crossed −1.194621 + 0.850096 + 4.479096 + 1.026277 − 1.217665 ≈  3.943

Thus only crossed picks +1 in this comparison. The rounded terms are
enough to verify both signs. The example illustrates a pilot difference
and carries no additional evidential weight.

Run `python -I gradient.py` here to check those rounded sums and all pilot
counts. The script also enumerates all sign inputs for explicit tanh and
ReLU solutions and compares a single optimizer step to centered finite
differences of a separately coded penalized loss. With step size 10⁻⁵,
all 193 derivatives on each of two mirrored inputs at seed 0 agreed
within 10⁻⁸ absolute error for both activations here. This local check
would catch many sign and indexing mistakes. It leaves the later
optimization trajectory and implementation on other platforms open.
