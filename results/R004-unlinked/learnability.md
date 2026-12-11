# When can any finite study select a safe rule?

[Booking example](README.md) · [Earlier distinction between training and service coins](../R004-appeal/learning.md) · [Numerical checks](radius.py)

Knowing that each population admits some good rule is too weak. Even knowing that each **observable law** admits one rule for every population with that law can be too weak. A finite sample must tolerate nearby laws. The following criterion includes budgets as well as protections, with no requirement to identify the population.

## A radius for incompatible answers

There are A ≥ 1 permitted experiments, with at most K outcomes each. In world w a request for experiment j returns a fresh independent draw from mⱼ(w), conditionally on the chosen request and the past. A request can depend on previous observations and private randomness. No other world information is available. The nonempty set M of attainable vectors m(w) is compact.

A deployed rule x belongs to a fixed compact convex subset of real d-dimensional space. In each world its valid choices form a closed convex subset S(w), possibly empty. For instance, represent a lottery over nine service plans by eight probabilities and put all three safety limits and the form budget into S(w). Training succeeds if the **chosen** x belongs to S(w). Averages over later service coins may enter these constraints.

Use the distance

```text
D(m,n) = max over experiments j of ||sqrt(mⱼ) − sqrt(nⱼ)||₂.
```

Define R as the infimum of the following radii. Center a ball at any m in M. Include the observable laws of one to d+1 worlds whose sets S have **empty common intersection**. The radius is the greatest distance from m to those laws. An empty list of such obstructions gives R = infinity. The center need not be among the witnesses.

**Claim.** For 0 < α < 1/(d+1), the following are equivalent.

1. R > 0.
2. Around every observable law there is an open neighborhood with one rule valid in all worlds represented there.
3. Some fixed finite sample design succeeds with probability at least 1 − α in every world.
4. Some adaptive procedure, stopping almost surely in every world, succeeds with probability at least 1 − α in every world.

If R is finite and positive, a fixed upper limit n on the total number of requests must satisfy

```text
n ≥ (1/sqrt(d+1) − sqrt(α))² / R².
```

For any 0 < r < R, a sufficient design draws from **each** experiment

```text
ceil( (9K/r²) log(2AK/α) )
```

times. Thus for fixed A,K,d,α the worst-case fixed budget has order 1/R² as R tends to zero. This statement concerns existence. It does not give a computational oracle for M or S.

### Proof

**Local intersection.** If the intersection over a ball of radius r < R were empty, compactness of the policy space and closedness would give a finite subfamily with empty intersection. [Helly's theorem, Theorem 5.10](https://ti.inf.ethz.ch/ew/courses/Geo22/lecture/gca22-5.pdf#page=5) reduces that subfamily to at most d+1 sets, contradicting r < R. If R is infinite this works for the entire family and no samples are needed. Conversely, if R = 0 choose obstructions with radii tending to zero. A subsequence of centers converges to some m* in M. All their witness laws approach m*. No neighborhood there has a common rule.

**A sufficient sample.** For a single cell of probability p, the chance that the observed frequency f has |√f − √p| ≥ s is at most 2 exp(−ns²) with n draws of that experiment. For each nonempty tail the binomial exponential bound at its near endpoint q is exp(−n KL(q‖p)). This follows by applying Markov to the exponential of the count and optimizing the exponent. Write F for the affinity, the dot product of the square-root vectors. Jensen gives KL ≥ −2 log F ≥ 2(1 − F), the squared distance between those vectors. This dominates the squared difference for that cell. Deterministic endpoints are immediate.

Use s = r/(3√K) and a union bound over AK cells. With the stated probability, empirical D distance to truth is at most r/3. Choose a nearest vector in M. It exists by compactness, and its distance to truth is at most 2r/3. Use a rule valid throughout its radius-r ball. Only finitely many histograms need choices. This proves 1 implies 3, and 3 implies 4.

**No adaptive escape at zero.** At m* the stopping time is finite almost surely. Truncate at a fixed L and record a special output on the tail. The truncated output law is continuous in total variation as a function of m. Indeed there are finitely many request and observation histories. Integrating over the same private coins gives fixed output kernels with coefficients that are finite products of cell probabilities. The tail probability is continuous too. Make it small at m* and hence nearby, then remove the truncation. Thus the original output law is continuous at m*.

For an obstruction sufficiently far along the subsequence, each witness failure set has probability at most α + o(1) under the **same** output law at m*. Their union covers every output. But (d+1)α < 1. This contradiction proves 4 implies 1. Merely requiring finite stopping at the limiting law is essential to this argument.

**Fixed-budget lower bound.** Take any obstruction of radius u. Under the center law at least one witness failure event has probability ≥ 1/(d+1). Under that witness the same event has probability ≤ α. The gap of the square roots is bounded by the square-root distance between the two transcript laws, by Cauchy–Schwarz on the event. Pad early stopping with null draws. At any common prefix the next request has the same kernel and the conditional affinity of the observations is at least 1 − u²/2. Multiplying along the tree gives total affinity at least (1 − u²/2)ⁿ. Equivalently include the same private coins at the start and integrate this bound. The squared distance is at most nu². Take u down to R.

**The confidence qualification matters.** For d ≥ 1 use the d-simplex of d+1 probabilities. In indistinguishable world i require coordinate i to be zero. No common point exists. Selecting a vertex uniformly during training succeeds with probability d/(d+1) in every world. This also shows why checking only pairs can miss an obstruction. The statement changes if an average over training is allowed in place of a guarantee on the returned rule.

This is a finite-alphabet, uniform-confidence question about possibly many acceptable answers. Related pure-exploration work includes [Degenne and Koolen](https://papers.neurips.cc/paper_files/paper/2019/hash/60cb558c40e4f18479664069d9642d5a-Abstract.html) and [Poiani et al.](https://proceedings.mlr.press/v300/poiani26a.html). The argument above uses compactness, convexity and finite-sample testing. It makes no claim to optimal constants or priority.

## The earlier one-bit study

This application uses [the earlier eight rows and invariant private answer](../R004-appeal/README.md#which-cases-should-get-the-form). It differs from the main [order-sensitive problem](matching.md). Grant the three pair tables. The only other experiment supplies independent bits of mean z with |z − (.1 + .8t)| ≤ e, 0 ≤ e ≤ .4. All compatible t in [0,1] and z in [0,1] are possible. No signal is visible in service.

Here is the [bias calculation](https://github.com/GromCaptain/alignment-at-home/issues/28#issuecomment-7622889048) in brief. For a compatible interval [l,u], let n be the unreviewed plain mass and qᵢ the probability of highlighting times the conditional probability of skipping the form after i. Set p = (q₀ + q₁)/2. The constraints reduce to

```text
3n + 2p ≤ 1,     n + max(q₀,q₁) ≤ 1,
q₀ ≤ min(1,1/[4(1−l)]),     q₁ ≤ min(1,1/[4u]).
```

All are nonnegative. Use 1 at a zero denominator. Maximize p by taking the mean of the last two bounds capped at 1/2. Reduce either coordinate as needed. Set n = (1 − 2p)/3. Then n + max(q₀,q₁) ≤ n + 2p ≤ 1. This maximizes savings n + p. The minimum form rate is (2 − p)/3.

The worst interval is centered. If either coordinate bound reaches one we can take p = 1/2. Otherwise convexity of the reciprocal gives p at least 1/[2(1 + u − l)] before capping, and u − l ≤ 5e/2. Equality holds at z = 1/2. With exact z the worst minimum is

```text
B(e) = (2 − 1/(2 + 5e))/3.
```

### The exact radius and a finite price for extra capacity

For capacity b strictly between B(e) and 7/12 let

```text
h = (1/(2 − 3b) − 2)/5 − e.
```

Any family of z values with range at most 2h has a common rule. Apply the interval construction at the middle of the range with bias e + h. Conversely take z = .5 ± (h + ε) and t = .5 ± (e + h + ε)/.8 with matching signs and ε positive and small. These two worlds have no common rule since they require B(e + h + ε) > b.

The square-root vectors for Bernoulli means lie on the unit quarter-circle at angle arcsin √z. Among intervals of given width, angular width is smallest at the center because the derivative 1/(2√(z(1−z))) increases with distance from .5. Any enclosing center on the arc has maximum angular distance at least half the span, attained at .5 for the symmetric pair. Chord length increases with angle here. Taking the limit gives exactly

```text
R² = 2 − sqrt(1 − 2h) − sqrt(1 + 2h).
```

At b = B(e) < 7/12 the radius vanishes. The two witnesses rule out any uniform success above 1/2 with almost surely finite sampling. Below B(e) even exact z cannot give a common rule at the center. At or above 7/12 no data are needed.

For a **95% guarantee on the deployed rule**, estimate z by a sample mean and apply the widened rule with e + h. Use a fixed fallback on an empty interval. The two-tail bound 2 exp(−2nh²) follows by the same binomial argument above since binary KL(q‖p) ≥ 2(q−p)² by its second derivative in q. Conversely, success in both incompatible worlds yields a test with average error ≤ .05. Classify as the first world when the returned policy belongs to its valid set. For the symmetric pair the likelihood-ratio test is majority vote with a fair tie. Take ε down to zero in its error probability.

| Bias e | Forms b | Tolerable extra error h | Necessary bits, fixed budget | Sufficient bits |
| ---: | ---: | ---: | ---: | ---: |
| .04 | .52 | 4/275 | 3,197 | 8,719 |
| .04 | .53 | 49/1025 | 295 | 808 |
| .04 | .55 | 23/175 | 39 | 107 |

[radius.py](radius.py) evaluates the limiting binomial tails by integer recurrence and checks both sides of each lower cutoff. It uses log 40 < 3.689 for the upper bound. It also compares the interval rule to an exact LP at 455 feasible grid points across five bias levels. The table counts only bits drawn under an **already justified** bias guarantee. Establishing that premise from separate records can cost much more.
