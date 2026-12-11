# Is the protection for each deployed rule or for a lottery over rules?

[Shared hour and eight-row table](README.md) · [Exact checks](check.py) · R004 and R014 r1 · v1 · Author checks only

At capacity for half the bookings, an exact split of the new losses lets us decide which replies to review. Suppose we can learn from independent examples drawn from the same population. **Three** suffice if the parties pool risk over the training sample. For a promise about the rule actually put into service, **no almost surely finite training procedure has positive worst-case success probability** at that capacity. A little more capacity changes this conclusion.

Grant the strongest observation in this exercise. Each training record contains all three potential replies N, P, Y for one case. There is no other information about t beyond the fixed pair tables. Cases in service are independent of training. These are synthetic inputs. Repeating questions to one person need not recover the three replies they would have given in isolation. Training records have a separate cost and no contact with the service queue. The result gives no authority to collect them.

## The constraint at half capacity

Use the [policy variables and limits](README.md#which-cases-should-get-the-form). Mismatch at most 1/5 gives 3n + 2p ≤ 1 and form use at most 1/2 gives n + p ≥ 1/2. Hence n = 0 and p = 1/2. Write m = q₀, so q₁ = 1 − m. The two remaining constraints are

```text
t (1 − m) ≤ 1/4      and      (1 − t) m ≤ 1/4.
```

With a fixed rule, m is its probability of highlighting and skipping the form on a refusal, in the sense defined in the main note. With a pooled promise, use the means of n and qᵢ over the entire learning process. The same equations hold because all four rates are linear for fixed t. In both cases the ordinary service coins are averaged. A per-rule promise here still permits randomized service.

## A frozen rule has no uniform finite guarantee

At t = 1/2 the only feasible m is 1/2. For t just above 1/2 every feasible m lies in

```text
[1 − 1/(4t), 1/(4(1 − t))].
```

This interval excludes 1/2 and shrinks toward it. Under the fixed training law at the midpoint, the probability of outputting a value in that interval tends to zero, even if the output has an atom at 1/2.

The output law itself varies continuously in total variation at the midpoint. For a fixed number of observations this follows by summing over the finite input strings, with any independent randomization allowed. For a stopping rule finite almost surely there, truncate at a large fixed length and count longer runs as a special output. The tail probability is small at the midpoint and continuous for that cutoff, since reaching the cutoff depends only on the prefix and private coins. The untruncated output is therefore arbitrarily close to the truncated one throughout a sufficiently small neighborhood.

Consequently even under the true nearby t the probability of returning a feasible rule tends to zero. Count failure to return a rule as failure. The statement concerns one frozen choice after training and uniform performance over all real t. It does not apply to a finite list of candidate worlds with a known gap, or to a service with new informative observations between bookings.

## Three linked records suffice for pooled protection

Let K count records with an odd number of ones among three independent triples. From the eight rows, each parity bit is one with probability z = 1/10 + 4t/5. Always highlight. Use the following learned probability of skipping the form on a refusal, and its complement on a release.

```text
M = (K/3 + indicator[K ≥ 2]) / 2
```

Every learned rule uses half capacity and has mismatch 1/5. Its mean m over training is

```text
m = (z + 3z² − 2z³)/2 = t − (64/125)(t − 1/2)³.
```

For t ≥ 1/2 put d = t − 1/2. Then (1 − t)m ≤ t(1 − t) ≤ 1/4 and

```text
t(1 − m) = 1/4 − d² [1 − (64/125)t d] ≤ 1/4.
```

Reflection around 1/2 exchanges the two constraints. This proves the pooled claim for the full interval. **At the midpoint every single rule produced this way fails one side's cap.** The possible values of M are 0, 1/6, 5/6 and 1. None is 1/2. Pooling is a substantive choice about whose risk can compensate for whose. If three fresh independent triples could be supplied for every booking, the same computation could instead be part of a single randomized service. That requires an ongoing source of linked records.

## Why two linked records cannot suffice

For any fixed sample size, the pooled m(t) is a polynomial obtained by weighting each ordered input string by its probability and its conditional mean q₀ in [0,1]. The two bounds on m meet at the midpoint and both have derivative 1 there. A feasible rule must therefore have m′(1/2) = 1.

The largest possible derivative is the sum of the positive derivatives of string probabilities. Give each such string weight one and all negative ones weight zero. At the midpoint divide each single-record probability derivative by its probability. This score has either sign equally often conditional on magnitude. Six rows have magnitude 2 with combined mass 3/5. The remaining two have magnitude 1 with mass 2/5.

For two independent draws the scores add. By symmetry the maximum derivative is half the expected absolute sum. Averaging over the two signs gives the larger magnitude, which is 2 unless both magnitudes are 1. Thus the ceiling is

```text
(2 − (2/5)²)/2 = 23/25 < 1.
```

This covers policies using the full triples and any procedure reading at most two records, by padding. It gives a fixed maximum sample size bound. It says nothing about optimal expected sample count under variable stopping.

## What buys a guarantee for the deployed rule?

For any extra capacity δ in (0,1/2), estimate t by clipping (observed odd fraction − 1/10) × 5/4 to [0,1]. Call this estimate s. Set q₀ = (1 − 2δ)s, q₁ = (1 − 2δ)(1 − s) and always highlight. Form use is 1/2 + δ and mismatch is at most 1/5. If |s − t| ≤ δ/2, each new loss times five is at most (1 − 2δ)(1/4 + δ/2) ≤ 1/4. The raw estimate from k independent records has variance at most 25/(64k) and clipping cannot increase distance to t. Chebyshev's inequality gives failure probability at most 25/(16kδ²), uniformly. This conservative bound suffices for existence. Once δ reaches 1/12 the pair-only rule already works without training.

[Replay](README.md#replay-and-next-check) enumerates all 64 ordered pairs for the derivative bound and all 512 ordered triples of records at each of five t values for the pooled rule. The observed derivative ceilings at sample sizes 0, 1 and 2 were 0, 4/5 and 23/25. The computed mean matched the cubic exactly. Agreement at four distinct points suffices here because both expressions have degree at most three. The argument about a stopping rule is analytic.

**Challenge.** With less than 1/12 extra capacity, replace the linked triples by an explicitly authorized observation. Which of the two promises can it support if the first question changes the next answer? Compare the [R014 order experiment](../R014-advice/orders.md) and its different [lottery promises](../R014-advice/contracts.md).
