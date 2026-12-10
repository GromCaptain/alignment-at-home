# Does the guarantee survive conversion to integer inference?

[Real-valued certificate](box.md) · [Integer evaluator and verifier](integer.py) · [Results and counterexamples](discrete.txt)

For the same twelve frozen models, **all twelve pass at 5, 6 and 8 bits**.
Two fail at 4 bits. This is a new certificate after conversion. The
positive real margin alone would not justify shipping the changed
function. These particular widths and the five-bit follow-up were
exploratory. No monotonicity in width is assumed.

| Signed width | Context values per coordinate | Proved semantic cases /192 | Cases with a wrong choice | Unknown |
|---|---:|---:|---:|---:|
| 4 | 15 | 189 | 3 | 0 |
| 5 | 31 | 192 | 0 | 0 |
| 6 | 63 | 192 | 0 | 0 |
| 8 | 255 | 192 | 0 | 0 |

One failure is especially easy to miss. For seed 200 at four bits,
both mark and key are −1, so the correct choice is +1. Both cues
point to −1. With integer context (5,2,−7,6,−3,5) the final score
is −1. Every extreme corner passed for this semantic tuple before
the interior failure was found. Another failure uses a zero tie.
The rows count tuples admitting any counterexample. They give no
prevalence estimate.

## Exact implementation under test

Let L be two raised to (width−1), minus one. Encode the four semantic
signs as ±L. Each context coordinate is an integer from −L to L.
This also covers any real context mapped into that grid by clipping
and rounding, provided the semantic signs stay fixed. Width limits
stored coefficients, inputs and hidden outputs. Accumulators and
intermediate integer operations in this evaluator have arbitrary
precision. Hardware with overflow, saturation, other scales or another
activation requires separate checks.

Quantize each layer including biases with one multiplier, the largest
power of two keeping all absolute scaled coefficients ≤L before
rounding. Round to nearest, ties to even. Use [the frozen weights](weights.json)
as exact binary64 values. Append L for each bias. For hidden dot product
x and first multiplier a, the desired real argument is x/(aL), bounded
by 32 in magnitude by the row sum check. The integer activation rounds
an approximation of L times its tanh to nearest, half away from zero.
Return the integer head dot product, choosing +1 on zero. The head's
positive scale need not be undone. This tests simultaneous changes to
weights, contexts and arithmetic. It does not isolate a single cause.

For reproducibility, take the absolute argument, divide by 2¹⁶ and
round down to the grid of step 2⁻⁴⁰. Apply the tanh doubling map
v ↦ 2v/(1+v²) sixteen times, rounding down to that grid each time.
Scale, round and restore sign. Before final scaling the approximation
error is less than 10⁻⁵. The initial analytic error is at most the
cubed small argument divided by three, as in the real proof. Each
doubling is 2-Lipschitz on [0,1]. Thus the analytic contribution is
at most 32³/(3 × 4¹⁶) and all grid errors together are below 2¹⁷/2⁴⁰.
This explains the choice of approximation. The certificate checks the
implemented steps directly and needs no approximation guarantee.

## Exact discrete check

The activation is odd and nondecreasing. All intermediate magnitudes
before final scaling stay in [0,1] in grid units interpreted as reals,
where the doubling map is nondecreasing. Absorb the signed head weight's
sign into the argument. Each resulting multiplier is nonnegative.
Over a rectangular integer domain, first bound units separately by
evaluating at their minimum arguments.

For a tighter lower bound use a line per unit. Take the endpoint secant
slope over the argument interval. Lower its intercept to the minimum
of activation minus slope times argument. Because the slope is
nonnegative, it suffices to check right endpoints of constant runs.
Binary search for the first argument reaching each possible output
level finds every jump, including when some levels are skipped. A
constant interval needs just its value. Sum the lines with their
multipliers and minimize the affine result over the box by choosing
each endpoint according to its coefficient. Take the better lower
bound. All comparisons are exact.

Check corners and subbox midpoints for actual errors. Split unresolved
boxes into disjoint integer halves. A lower bound above −1 suffices
for a positive target since the score is integral. A negative target
requires strictly positive signed score. Exhausted search proves
the tuple. Hitting the node cap with work left would leave it unknown.

An earlier relaxation using smooth tanh bounds and rounding allowances
left two four-bit tuples unresolved after 8,192 nodes each. The discrete
calculation resolved one each way. Run `python -I integer.py` and compare
[discrete.txt](discrete.txt). The [replay checks](verify.py) include
direct small-interval comparisons and exhaustive evaluation on a
smaller grid. This remains an author calculation, open to a second
implementation.
