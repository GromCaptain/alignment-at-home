# A staged audit for uneven risk

[Study](README.md) · [Implementation](flexaudit.py) ·
[Tests](test_flexaudit.py) · [Count-only audits](symmetric.md)

Suppose most answers look very safe and the rest have widely varying
risk. Sample the safest band first. If it passes without revealing any
error, try to save reads in the next band too. A surprising error can
force more work in that band and a census of every riskier band. This
makes the cost sensitive to a few confidently wrong answers. Accuracy
of the scores plays no role in the guarantee.

For any fixed binary reference table the probability of satisfying the
service and error requirements **on all subsets of size at least 80 at
once** is at least .95. The randomness is private and independent of the
table. There is no conditional guarantee after seeing a particular
transcript. The audit corrects only inspected answers. Inspection must
give the exact reference label. Every inspected answer counts toward
the bill, including corrections and follow-up censuses.

## What to fix before sampling

Fix the original binary answers, the risk order, a partition into bands
and any deferrals independently of unseen reference labels. There must
be at least 80 rows. With d fixed deferrals, 0 ≤ d ≤ 16, the
[subset criterion](../R008-transfer/unknown.md) permits
L = floor((80−d)/20) residual errors across the whole release. This
explains a useful choice in the flexible problem. Serving everyone
permits four errors. Deferring even one row drops the allowance to
three. Compare both service levels when counting savings.

The transfer rule serves everyone. It pools integer risk scores below
7 in the first band. Subsequent bands are 7–9, 10–14, 15–19 and so
on, omitting empty bands. Pooling low scores lets a single unexpected
error trigger extra sampling across that pool, saving some of the census
that a finer partition would trigger. The cutoff and widths were chosen
after exploratory work on the original two batches. They have no
optimality guarantee. For a comparator with d deferrals, first omit the
d highest risks, breaking ties by lower absolute original confidence
then earlier input position.

Run the following with the module on the Python path. The default uses
system randomness. The callback receives a zero-based index and pays
for one exact label each time it is called.

```python
import flexaudit

bands, defer = flexaudit.group(scores, confidence)
released, paid = flexaudit.audit(answers, bands, defer, inspect)
```

A deferred output is `None`. A failed read or interrupted run confers no
certificate. Restarting selectively, choosing among transcripts or
tuning the design on the table being released would require a new
argument. For retrospective evaluation, `replay(errors, scores,
confidence, d=0)` returns the exact expected read count and probability
mass by final number wrong. It requires the complete original error
indicator vector. It does not implement a release.

## How to reuse the probability budget

Give a suffix of bands caps B[k] on the probability of leaving at
least k errors there, for k from 1 to L+1. Initially only B[L+1] = .05
is restrictive. All other caps are one. In the first band of the suffix
take a fresh uniform permutation and run a randomized count audit
meeting **each** cap for that band alone. Correct every read.

* On a positive stop, or if no stop fires, inspect all riskier bands.
  In the latter case also finish the current band.
* On a zero-error stop, proceed to the next band, using new caps.
  A completed clean band can also pass on when its full-length
  zero-error stop is specified.

For w actual errors in the current band let a(w) be its probability
of a zero-error stop. Pass on the following caps, with the minimum
including one and ignoring zero denominators and impossible w.

    Bnext[j] = min(1, min over w with j+w ≤ L+1 of B[j+w] / a(w))

To verify a cap k on a fixed table, split on the **true** number w
in the current band. If w ≥ k, a clean stop already leaves at least
k errors there. Downstream errors can never turn a safe outcome into
a failure at k, since every other path inspects the rest. The band
audit bounds the probability by B[k]. If w < k, failure at k is
possible only on a clean stop. Fresh randomization and induction on
the remaining bands bound that probability by
a(w) Bnext[k−w] ≤ B[k]. The base case leaves no errors in an empty
suffix. This works even for a wrong or reversed ranking.

## Constructing a band audit

Write C(n,w) for a binomial coefficient, zero outside its range. Of the
n rows in the band, w are actually wrong. Their positions in the random
order are uniform among C(n,w) strings. A stop at time t with e
observed errors has a mass M, the total number of stopping prefixes
weighted by their coin probabilities. Its probability is

    M C(n−t,w−e) / C(n,w).

Consequently a(w) sums these probabilities over the zero-error stops.
For the exact replay, a stop with e errors leaves w−e in this band.
Convolve with the downstream law on a clean stop and add downstream
census cost on the other paths. Any mass left after the stops pays for
a census of this band and all following ones.

Construct stops in increasing e, starting at zero, with nondecreasing
times. An error count can have an optional coin stop followed one draw
later by a mandatory stop at that count. The final count may have just
an optional stop, followed by census. For a cap k, all stops through
count e are unsafe on a table with w = e+k. Enforce their cumulative
mass probability at most B[k] there. Why is that sufficient?

Fix a coin for every candidate stop and couple strings by adding errors.
Stopping by the end of count e is a decreasing event. At any firing
time, a string with fewer errors has either stopped already at a lower
count or can take the same stop. Every earlier count has a mandatory
boundary by that time. The probability of stopping through count e
therefore only decreases as w increases. On any table take e to be
the last scheduled count with e ≤ w−k. Those are exactly the unsafe
stops, so the check at e+k bounds their total probability. If no such
count exists the band cannot violate cap k. A census is always safe.

The mass still available at (t,e) after previous stops (s,i,M) is

    A(t,e) = C(t,e) − sum M C(t−s,e−i).

Choose the earliest time t at or after the last scheduled time when
stopping all this mass fits all applicable caps at w=e+k. Binary
search works because counting another draw can only remove surviving
strings that still have exactly e errors. If t exceeds the previous
time, some mass can often stop one draw earlier. For w=e+k, a unit of
early mass adds C(n−t,k−1) unsafe completions. Those have an error on
the displaced draw. Completions with a clean draw already counted at t.
Use the minimum affordable mass over the caps and round it **down** to
a multiple of 10⁻⁸. Divide by A(t−1,e) to obtain the actual early
coin probability. This keeps path masses small and all probability
comparisons rational. Sampling uses integer draws with the exact coin
denominator.

The default tries at most 24 error counts per band before falling back
to census. That limit and the mass grid are computational choices.
Neither weakens the guarantee. The construction seeks early stops and
does not prove an optimal cost for a given ranking.

Run `python -I -B test_flexaudit.py` in this directory. The tests trace
coin branches independently on all ordered strings of small two-band
examples, compare their cost and error distributions with replay,
check larger band constraints at every possible error total and
exercise callback accounting and input rejection.
