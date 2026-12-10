# Pair classifier and matched linear control

`learner.py` predicts whether the English premise entails the hypothesis.
Neutral and contradictory pairs share label 0. Both predictors see exactly
the same 49 numbers and training labels. This makes the hidden representation
easy to inspect and permits a direct check of how much a linear decision
on the original features can already achieve.

## Interface

Use Python 3.12 and its standard library. Pass an ordered, nonempty sequence
of `(premise, hypothesis, binary_label)` triples and an integer seed to
`fit(rows, seed)`. The return value contains only JSON-compatible numbers,
lists and dictionaries. Keep the training order fixed for replay. Floating
point results can vary across platforms.

For `x = features(premise, hypothesis)`, the names in `NAMES` index the
unstandardized values. With `w, b = head(model)`, the neural logit
`score(model, x)` equals `math.sumprod(w, hidden(model, x)) + b`.
The 12 hidden values are post-tanh activations. Replacing them before that
dot product implements an intervention at the final hidden layer.
`baseline(model, x)` returns the logistic control's logit. Both predict
entailment at logit greater than or equal to zero.

## Information available to the learners

The feature map is fixed at inference and takes only two strings. It
lowercases, expands the negative contraction suffix, and extracts ASCII
letter runs and digit runs. It compares sets of surface words, content
words, character trigrams within content words, and approximate concepts.
Concepts use a small hand-written stemmer and English alias groups.
`_BROADER` adds one step of directional associations for coverage.
These are heuristic cues. For instance, a field suggests an outdoor
setting, but the implication can fail.

Recall measures the fraction of target items covered by the premise.
Precision reverses direction. Set coverage of an empty target is one.
Other features summarize lengths, negation, possible passive voice, number
and relation changes, uncovered concepts, words ending in *ing*, first and
last concepts, adjacent pairs and longest common subsequences. Order loss
counts shared types lost when requiring a common order of first occurrences.
The last five features capture substitutions within broad categories,
new color terms, additions and deletions ending in *ly*, and possible
spelling relatives among uncovered concepts. The code defines every list,
denominator and convention, including treatment of empty sequences.

Both learners center each coordinate by its training mean and divide by
its training population standard deviation floored at 0.15. The network
has a dense affine layer, 12 tanh units and an affine output, with all
parameters trained. Initial hidden weights are uniform in
±sqrt(6/(49+12)), initial output weights uniform in ±0.5 and biases zero.
Logistic regression starts at zero and always uses shuffle seed 0, so its
result on a fixed training set is shared across network seeds.

Training minimizes mean binary cross-entropy with an added gradient of
0.0005 times each non-bias weight. Adam uses moments 0.9 and 0.999 and
adds 1e-8 to the square root of the uncorrected second moment, with bias
correction in the step size. Each epoch shuffles in place and takes batches
of up to 64 including the remainder. For zero-based epoch e of E, multiply
the initial rate by 1 - 0.9 e/E. The network uses 0.009 for 18 epochs
and logistic regression uses 0.025 for 40 epochs. Return the final iterate.
No class weighting, early stopping or inference-time adaptation is used.

## Development record

The model designer knew the corpus and binary task. The evaluation shifts
and held-out examples were withheld from this design step. A synthetic
two-pair smoke test checked training and JSON serialization. For the only
corpus pilot, shuffle all 4,439 official TRAIN rows in file order with
`random.Random(914).shuffle(rows)`, reserve the first 900 (260 positives),
and fit on the remaining 3,539 in shuffled order with network seed 73.
Use the same split and seed throughout. The following numbers describe
development on that reused subset. Treat all of TRAIN as exposed to design.

| Version | Learner | Correct / 900 | False positives | False negatives | Mean log loss |
|---|---|---:|---:|---:|---:|
| Initial | Network | 788 | 33 | 79 | 0.296059 |
| Initial | Logistic | 767 | 50 | 83 | 0.324330 |
| Revised | Network | 801 | 50 | 49 | 0.282076 |
| Revised | Logistic | 791 | 53 | 56 | 0.299594 |

After the first run, the designer inspected differences between uncovered
concepts for up to the first 45 neural errors of each true class. This
informed a single revision to the lexical lists and features. Both models
were retrained. The revision improved pilot accuracy and log loss, with
more false positives. A replay of the revised pilot checked the scores,
feature lengths, head identity and JSON round trip. No other corpus split,
architecture, optimizer or seed was screened by the designer.

To reconstruct the initial variant, omit the last five features and names
and let initialization use the resulting input dimension of 44. In
`_GROUPS`, replace `sea ocean` with `water sea ocean`, remove the lines
from `drink drunk drank` through `hair haired` inclusive, replace
`swim swum swam` with `swim swimming`, restore `drive driven drove`
immediately before `ride ridden rode` and add `cut cutting` before
`catch caught`. In the directional list, add `man boy` and `woman girl`,
remove eggplant, broccoli, lettuce and squash from the vegetable row,
remove sea from the water row and omit the rows from `dark black` through
`travel drive ride fly` inclusive.

## Limits

These features encode prior English knowledge and choices informed by
training errors. They discard most syntax, context, word identity and
quantifier scope. Aliases can collapse different meanings, and substitutions
within a category can be compatible. Different sentence pairs can therefore
be indistinguishable to both learners. Hidden activations are deterministic
functions of these features. A useful intervention or monitor here would
still need separate evidence of semantic fidelity and transfer to other
architectures, languages and risks. Neither logit is calibrated for a new
distribution.
