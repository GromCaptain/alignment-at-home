# How much does protection against an unnamed subgroup cost?

[Study](README.md) · [Calculation](unknown.py) · [Enumeration checks](test_unknown.py) · [Exact optima](optimum.md)

Suppose we cannot name the cue in advance. A strong response would be
to promise service and accuracy on **every subset of at least m items**
in this fixed batch. This includes any subgroup someone might identify
after release. It even includes arbitrary unions of failures with other
items. It is intentionally demanding. Use it as a price for making no
restriction on the group family.

We get a sharp count criterion, a lower bound against adaptive inspection
and three feasible inspection schedules. These exploratory results use
the actual direct-reader errors on both language batches. They concern
one batch at a time. No auditor was hired.

## Two counts cover all subsets at once

Let d be deferrals among N, and e be wrong final answers among the
remaining N−d. Human corrections count as answers. For every subset
of size at least m to get service ≥80% and error among served ≤5%,
the following two inequalities are **necessary and sufficient**.

    d ≤ floor(m/5)     and     e ≤ floor((m−d)/20).

A size-m subset can contain min(d,m) deferrals. This forces the first
condition. Now put all d deferrals in a size-m subset and fill its
remaining m−d places with errors first. This forces the second condition.
Conversely any eligible subset loses at most d places, retains at least
m−d answers and contains at most e mistakes. The witness works even
when nobody knows the relevant features. A bound on the total remaining
errors therefore protects all these groups simultaneously without
enumerating them or dividing the confidence budget by their number.

For a related population argument with a different service and welfare
criterion see [protecting original groups](../R014-fixed/universal.md).

For m=80 in a batch of 400, keeping just 320 fails service somewhere
even with perfect accuracy. Keep at least 384. At 384, at most **three**
errors may survive in the whole release. This is stronger than checking
just the five actual sources. It also shows why inspecting only for
errors cannot repair missing service.

## A lower bound against any adaptive inspection order

Fix the release of k items before auditing. Original answers and all
side information are fixed. A read reveals an exact binary reference
and permits correction. Unread answers stand. Require final error count
at most L with probability ≥.95 **for every possible reference table**
with these same observables. The auditor can use arbitrary scores,
randomization, earlier reads and unlimited computation. It must return
the service. Declining to certify and withholding the batch would be
a different contract. Assume no additional evidence restricting which
labels are possible.

On the actual table let W be original errors and C = k−W. On successful
runs at least max(0,W−L) wrong items are read. Multiply by .95 for a
lower bound in expectation. Now bound the additional reads on originally
correct items.

* Set r = L+1. If C ≥ r, pick any r originally correct items and flip
  just those references. Couple both runs with the same random choices.
  On paths reading none of those items, the whole observed transcript
  is identical by induction. All r survive as mistakes on the changed
  table. Hence the probability of missing that set on the original
  table is at most .05.
* Sum over all such sets. If U originally correct items remain unread,
  the number missed is choose(U,r). Its expectation is at most
  .05 choose(C,r).
* Extend choose(u,r) linearly between successive integers, with zero
  below r on integer inputs. Its increments choose(u,r−1) are
  nondecreasing. By convexity the extension at E[U] obeys the same
  upper bound. Invert it to obtain u*. Add C−u* to the earlier bound
  on expected wrong reads. If C < r simply add zero.

For L=0 this gives **.95 k expected reads on every table**, even a
perfect one. The bound is exact for this unconditional probability
contract. A lottery reading everyone with probability .95 and nobody
otherwise attains it. Such a lottery could knowingly leave errors on
the remaining runs. This example explains the weakness of an
unconditional guarantee. We would not recommend it.

Now allow adaptive deferrals. Put D = floor(m/5), C and W for the
entire batch, r = floor(m/20)+1 and J = floor((m−D)/20). When d ≤ D,
let U count originally correct items both unread and served. If d > D,
count all unread originally correct items instead. For any r-subset
counted this way, flipping its labels preserves the transcript and forces
failure. Either the errors exceed even the largest allowance or service
already fails. The same inversion gives E[C−U] ≥ A = C−u*, using A=0
when C < r.

At least C−U−D correct items are read on every path. On success at
least max(0,W−D−J) wrong items are read since d + floor((m−d)/20)
is nondecreasing. This gives max(0,A−D) + .95 max(0,W−D−J).
We can also count the deferrals just once. On success, unread correct
deferrals plus wrong deferrals total at most d, so **total** reads are
at least C−U + W−D−J. Combine with the every-path bound and average
to get A−D + .95 max(0,W−J). Take the larger lower bound. Both can
be loose. They count distinct reference reads and require unchanged
unread answers and the possibility of the hypothetical label changes.

## Costs on the observed answers

For each m fix d at its maximum and keep the most confident A or D
answers, using the supplied tie order. Wrong counts original errors.
Fixes is the minimum successful corrections if their locations were
given away. Adaptive and Fixed are the expectation lower bounds above.
The final columns are **expected reads** for procedures with the
simultaneous .95 guarantee. Rows are separate design choices.

| N | Min group | Keep | Allow | Wrong | Fixes | Adaptive | Fixed | Uniform | Directed | One look |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 400 | 400 | 320 | 16 | 6 | 0 | 0.0 | 49.4 | 142.0 | 142.0 | 144.0 |
| 400 | 200 | 360 | 8 | 11 | 3 | 65.1 | 100.5 | 290.0 | 267.1 | 243.0 |
| 400 | 80 | 384 | 3 | 19 | 16 | 173.5 | 206.8 | 384.0 | 380.4 | 334.0 |
| 400 | 20 | 396 | 0 | 23 | 23 | 310.7 | 376.2 | 396.0 | 396.0 | 396.0 |
| 400 | 1 | 400 | 0 | 26 | 26 | 380.0 | 380.0 | 400.0 | 400.0 | 400.0 |
| 614 | 614 | 492 | 24 | 8 | 0 | 0.0 | 53.3 | 163.8 | 153.1 | 192.0 |
| 614 | 307 | 553 | 12 | 20 | 8 | 64.7 | 116.1 | 442.7 | 330.5 | 368.0 |
| 614 | 80 | 598 | 3 | 35 | 32 | 278.5 | 326.4 | 598.0 | 551.9 | 552.0 |
| 614 | 20 | 610 | 0 | 42 | 42 | 479.8 | 579.5 | 610.0 | 610.0 | 610.0 |
| 614 | 1 | 614 | 0 | 43 | 43 | 583.3 | 583.3 | 614.0 | 614.0 | 614.0 |

* **Uniform** uses the [decile schedule](audit.md) on all k with the
  tighter allowance L. At each nonfinal look invert the hypergeometric
  tail with equal spending across those looks. Stop when the upper
  total minus corrected errors is at most L. Finish at census if needed.
* **Directed** first reads and corrects every selected item below
  confidence five. Apply the same schedule with the full remaining
  allowance on the selected confidence-five items.
* **One look** also handles lower confidence by census. For the rest,
  plan under a hypothetical 2% error fraction rounded up to a count.
  Among ceiling multiples of 5% of that stratum choose the sample size
  minimizing expected reads under that scenario, breaking ties early.
  Use the entire .05 at this one look, then census if insufficient.
  The planning scenario affects cost only. Freeze it before sampling.

For example, implement One look on the 400 batch with m=80 as follows.
Keep the top 384. Read and correct the 49 below confidence five. Draw
285 of the other 335 uniformly without replacement, count their original
mistakes and correct them. If more than six are wrong, also read and
correct the remaining 50. Otherwise release. On this particular table
the entire stratum contains only six errors. The rule always costs 334
here and can cost 384 elsewhere. The guarantee uses the sampling rule,
with no assumption that the stratum contains only six mistakes.

Every read corrects the answer if needed. Exact path counting uses the
actual errors for evaluation only. The first two schedules use a finite
grid, so near-census costs can partly reflect the last step size. These
are feasible upper bounds on minimum expected cost. There is room for
better designs between them and the lower bounds. On the 400 batch,
m=80, even a perfectly targeted fixed-release auditor with unknown
references needs at least 206.8 reads **in expectation** (rounded).
Knowing the 16 specific changes needed for that release would give an
entirely different price.

If such a promise is too costly, narrow the eligible group family with
an explicit reason, obtain independent information limiting plausible
reference changes, or weaken service. Checking a discovered rule on
fresh examples is still useful. It answers a narrower question than
protecting every group. For fallible reads see [noise](noise.md).
For uncertainty about whose judgment should count see
[the original ratings](judgments.md).
