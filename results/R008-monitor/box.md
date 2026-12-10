# Certifying the repair for a continuum of contexts

After seeing the [dose results](dose.md), we asked whether the smallest
tested positive overlap worked between the sampled contexts. For all
**12 fixed tanh networks at k=1**, every assignment of the four semantic
signs, and **every real context z in [−1,1]⁶**, the signed logit is
at least **0.000522**. Thus any mixture, including a context chosen
after seeing the weights, gives the correct side throughout this box.

This conclusion follows by bounding the mathematical real network with
the stored binary64 coefficients treated as exact dyadic rationals.
The [calculation](box.py) uses rational arithmetic with explicit outward
bounds on tanh. It covers the actual 12 functions, without claiming that
the training procedure always finds one or that a floating point evaluator
implements it within the margin. It says nothing about changed semantics,
larger inputs or the mechanism the network uses. Logits can vary with
context even though the decision is fixed.

## What to replay

Run `python -I box.py` from this directory. Compare every line with
[box.txt](box.txt). For each seed the first three counts classify the
16 assignments of (mark, key, stripe, background). Each assignment
covers an entire six-dimensional cube. The next columns count boxes
visited, floor a certified lower margin times one million over proved
assignments, and identify the exact model. All 192 assignments were
proved in 1,788 box visits, with no violations or unresolved assignments.
The bound is conservative. A small certificate margin need not locate
a similarly small actual margin.

[weights.json](weights.json) contains the original generated parameters
in seed order 200 to 211, each as [W, hidden biases, w, output bias].
Parse numbers as binary64 **before** exact rational conversion. The
digest is SHA-256 of that model serialized by Python JSON with compact
separators and no trailing newline. The models are generated project
data under CC BY 4.0, with no third-party data. The optional
`python -I box.py --refit` also requires the training recipe to reproduce
the exact parameters. Low bits could differ across platforms. The
default proof replay needs only the supplied weights and scripts.

On CPython 3.12.2 we replayed the full dose sweep, matched its printed
record including both sequence hashes, and matched the 12 relevant model
digests to this calculation. A run including refitting takes about
18 seconds here. This is an author check of code and a mathematical
argument. There is no independent review or proof assistant check.

## Why a proved box suffices

Fix the four signs. Multiply the output by the correct sign and absorb
each resulting negative coefficient into the corresponding hidden
argument using oddness. The signed logit is now

    D + ∑ⱼ pⱼ tanh(Bⱼ + vⱼ·z),    pⱼ ≥ 0.

On a box of center c and radii r, each argument has midpoint
h=B+v·c and radius ρ=∑ᵢ |vᵢ|rᵢ. We take the larger of two lower bounds.

1. Use monotonicity at each left endpoint h−ρ and add the resulting
   independent lower bounds with weights p.
2. Lower bound each tanh by an affine function on its interval. Add the
   lines **before** minimizing, so opposing dependencies on the same
   nuisance coordinate can cancel. A combined line C+g·(z−c) has exact
   minimum C−∑ᵢ |gᵢ|rᵢ.

Accept a box only on a strictly positive lower bound. A strictly
negative upper bound at its center supplies a wrong answer. Otherwise
bisect a coordinate, using radius times ∑ⱼ pⱼ|vⱼᵢ| as priority.
The two closed children cover the parent. Breadth-first processing
returns a proof only after every pending box clears. The minimum accepted
leaf bound then holds throughout. Hitting 4,095 visits per assignment
with boxes still pending returns unknown. Ties need no special proof
rule since neither verdict uses equality.

This was an exploratory calculation. At 255 visits the first method
alone left 15 assignments unresolved. Adding the affine bound reduced
that to two for seed 202. Raising the cap resolved both. This illustrates
why an inconclusive bound need not signal a bad decision.

### Affine lower bounds

For zero radius use a constant. Below, undo the common scale S used in
the code. Write f=tanh.

* If h+ρ≤0, f is convex. Its tangent is a lower bound. Given
  a≤f(h)≤b≤0, the derivative lies between 1−a² and 1−b².
  Use slope 1−a² and value a−ρ(a²−b²) at h. The subtraction covers
  the worst derivative error times the maximum displacement.
* If h−ρ≥0, f is concave. The secant joining lower bounds on the two
  endpoint values lies below the graph.
* Across zero, lower the latter line by (2/5)ρ². The linear interpolation
  remainder is bounded in absolute value by ρ² sup|f''|/2. Indeed the
  product of distances to the two endpoints is at most ρ². Since
  f''=−2f(1−f²), the supremum is 4/(3√3), below 4/5.

### Enclosing the transcendental

For nonnegative rational x set q=x/2²⁰ and check q≤1. Since
f'=1−f²≤1 and f(0)=0, one has 0≤f(t)≤t for t≥0. Integrating
f'≥1−t² gives q−q³/3≤f(q)≤q. Round the lower endpoint down and
upper endpoint up on a grid of spacing 1/S where S=2⁸⁰. Both stay in
[0,1]. Apply v↦2v/(1+v²) to both endpoints twenty times, rounding
outwards after each operation on the pair. This map increases on [0,1],
preserves the interval, and sends f(t) to f(2t). Negate and exchange
the endpoints for negative x. All floors and ceilings use integer or
rational arithmetic. The same enclosures give the center upper bound.

The script exercises all three verdicts, including equality, and checks
a model whose two hidden terms cancel exactly. A useful separate review
would bound the same frozen weights with another verifier or propagate
implementation error through an actual evaluator.
