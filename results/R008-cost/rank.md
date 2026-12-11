# A sample, a cutoff and the cost of a misplaced error

[Study](README.md) · [Code](rank.py) · [Enumeration](test_rank.py) · [Run locally](usage.md)

Fix k answers to serve, an order from most to least suspicious, and a
reference table before drawing private coins. Only a paid exact read can
change an answer. Let r be the first forbidden number of remaining errors.
For the [all-subsets contract](../R008-transfer/unknown.md) at minimum size
80 this is four with 16 fixed deferrals and five if serving all.

## Two rounds

1. Initially skip a uniform U-subset. Read and correct the complement.
2. If any errors were observed, also read and correct every skipped answer
   up to the **least suspicious observed error** in the frozen order.

Write B(n,j) for the binomial coefficient, zero if j>n. Mix the two adjacent
integer sizes bracketing the solution of

    E B(U,r) = .05 B(k,r).

Use linear interpolation of B, with exact integer coins. If k<r skip
everything. The order can be arbitrarily inaccurate. No estimate of the
number of errors is needed.

**Proof.** If there are W≥r mistakes, failure is equivalent to skipping
the r least suspicious mistakes in round one. If even one is seen, at most
r−1 mistakes can lie beyond the cutoff. If all are skipped, none will be
reached. Their joint skip probability is exactly .05 by construction.
For W<r failure is impossible. Ties must have a fixed resolution. Searching
over orders after seeing the sample can invalidate the argument.

This protects all eligible subsets in one draw. It does not give a .95
posterior probability on each transcript. In particular there can be more
than r surviving errors. Rerunning until a cheap transcript appears changes
the experiment.

## How much work follows a hit?

For fixed U=u, put q_j = B(u,j)/B(k,j). A row with b true mistakes strictly
*later* escapes both rounds iff it and all b are skipped, with probability
q_(b+1). Subtract the sum of those probabilities from k and average over U.
This is the exact expected bill. [rank.law](rank.py) also counts masks by
the last sampled mistake. If that mistake is at zero-based j, and there
are b mistakes after it, all b must be skipped. Choose a further a skips
from the later correct answers and the remaining u−b−a from the j earlier
positions. The bill is k−b−a and b errors survive. Count the no-hit case
separately. This gives medians, upper quantiles and failure probabilities
without simulation.

Moving an error one place later across a correct answer increases expected
cost by E[q_(b+1)−q_(b+2)] where b counts errors after the pair. Sum over
adjacent exchanges from perfect order for an exact decomposition of excess
cost. Displacing the **last** error is especially costly. Average accuracy
and the fraction of all discordant pairs can miss this. With independent
prior mistake probabilities, a pairwise exchange conditional on the later
errors shows that sorting by decreasing probability minimizes this rule's
prior mean cost. Independence is unnecessary for protection.

## Near the pointwise floor with a good order

Let C=k−W and x_n be mean skip size at population n, using the same r.
When every mistake precedes every correct answer the bill is

    k − (C/k) x_k − sum_{j=1..W} E[q_j].

One order works simultaneously for every unknown length of that leading
run. The [coupling lower bound](../R008-transfer/unknown.md) for **any**
uniformly valid adaptive audit is C−x_C + .95 max(0,W−r+1). In brief,
flipping any r originally correct references forces failure if they all
go unread. Sum over r-sets and use convexity of the interpolated binomial.
Also at least W−r+1 errors must be read on success when W≥r.

For a simple scale bound let q=.05^(1/r). Then

    q n − 1 ≤ x_n ≤ q n + (1−q)(r−1).

The lower bound follows by trying floor(q n). For n≥r the interpolated
ratio B(u,r)/B(n,r) dominates the convex function
(max(0,u−r+1)/(n−r+1))^r by the product formula at integers. This proves
the upper bound. Both bounds also hold for n<r. Thus the perfect-order
excess is at most

    .05 W + .95(r−1) + (1−q)(r−1) + 1.

The exact excess on the six [measured releases](tables.md), putting all
mistakes first as a diagnostic, is only 0.43–1.56 reads (rounded outwards).
These orders use the answer key. With imperfect orders add the exchange
penalties. See [localization](localization.md) for the unavoidable cost of
losing even one location, and [terminal actions](terminal.md) for exact
attainment with a correct split.

## When is cleanup forced?

Keep this first-round draw. Consider any safe follow-up that never touches
skips later than the last initial hit, and touches nothing on a clean sample.
On every table with at least r mistakes the event that the last r were
skipped already spends the entire failure budget. Thus on any positive-mass
transcript with a hit, if even one earlier skip is left unread, **at most
r−1 total skips** may remain unread.

Otherwise put errors on r unread rows including that earlier one, setting
all other unread rows correct. Keep every observed label. This transcript
still occurs with positive probability and fails. At most r−1 mistakes
lie after the last initial hit, so that hit belongs to the final r mistakes.
The failure is disjoint from the event already spending .05, impossible.
This argument also covers adaptive follow-up with private coins by grouping
paths with the same finite read transcript.

Consequently this cleanup is pathwise minimal in that restricted class
except that one could stop when only r−1 unread rows in total remain.
The announced rule and all its reported costs use the full cleanup. More
substantial gains require changing the order, sampling design or follow-up
class. The [staged rule](flexaudit.md) allows additional reads in a
supposedly safe band rather than always sweeping to an isolated hit.

## When forecasts themselves cost money

A fixed per-item score can be evaluated lazily. Score only the initial hits
and, if any, the skipped items. For fixed u the expected number of score
requests is

    (k−u) W/k + u (1−q_W).

The exact same decisions result for a fixed function of the item and
frozen context. A stateful reader adapting to previous calls, learning
which rows were hits or seeing the random sample may change the order.
The recorded reader runs scored full packets. Lazy counts in [tables](tables.md)
are counterfactual for a frozen scorer. The break-even columns divide the
saving over the old one-look by the corresponding number of additional
scores. One unit is the cost of one exact read. Original direct responses
are common to both methods. No wall-time or token price is assumed.
