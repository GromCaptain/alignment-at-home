# When should we stop improving a veto?

[Study](README.md) · [Results by suite](tables.md) · [Per seed](seeds.md)

The [planned audit](plan.md) asks whether **one particular release**
is good enough. The exploratory tests below ask two different questions.
Can we rule out **every** veto cheaply? If someone can supply correct
answers, how many reads might buy the promised service? All calculations
condition on a fixed batch, original answers and reference labels.
A read reveals one exact reference judgment. Nothing requires independent
mistakes, a list of shortcuts or a representative deployment sample.
Nothing protects against a false reference standard or a later batch.

## Count before localizing

Let N decisions contain W mistakes. Keep at least k = ceil(4N/5) and
allow L = floor(k/20) errors at that size. The smallest number of wrong
answers that must be **corrected**, even with perfect information, is

    D = max(0, W − (N − k) − L).

Drop mistakes first, then correct the excess. This attains the bound.
Increasing service by one loses a deferral and buys at most one allowed
error. It can never reduce the requirement. Thus D positive rules out
every veto, including one reading the full text or all hidden states.
This is a count of necessary successful changes. Locating and verifying
them can cost much more. It counts corrected answers as service.

This elementary argument also works with more than two labels.
For an external scale check, take the published **three-way** RoBERTa
row trained on S,M,F,ANLI in [Nie et al., ACL 2020, Tables 2 and 3](https://aclanthology.org/2020.acl-main.441.pdf).
On their adversarial human tests the reported accuracies are 73.8%,
48.9% and 44.4% on 1,000, 1,000 and 1,200 items. Taking these as single
table accuracies rounded to the nearest tenth of a percent gives at most
738, 489 and 533 correct. Keeping 800, 800 and 960 needs at least 760,
760 and 912 correct. That leaves **22, 271 and 379** necessary changes
respectively. The calculation is conditional on that interpretation.
For averages over runs the linear deficit instead bounds mean changes
up to rounding. These are deductions from published aggregates. We did
not run that transformer, probe it, collapse its labels or estimate
performance on ordinary traffic. The benchmark deliberately sought
failures. The arithmetic transfers across architectures.

## Three different sampling decisions

1. **Check a fixed release.** Among its k items sample b uniformly
   without replacement, find e errors. For candidate total M use the
   hypergeometric probability of at most e. Keep the largest M with
   probability strictly above .05. At the true M the chance of a lower
   tail at most .05 is at most .05 by summing that tail. More marked
   items only increase observed counts under a shared order. Thus the
   upper count covers at least 95% of draws. The planned software
   restricts a seeded uniform permutation to each release, which gives
   the required sampling design in the random-permutation idealization.
   Choose one budget in advance. Even a genuine 3% error rate can fail
   this check. Failure to certify leaves the question open.
2. **Rule out any veto.** Sample from all N original decisions. Stop
   early only for evidence that W exceeds B = N − k + L. A miss means
   inconclusive. The separate dispute sensitivity increases B by
   floor(.05N), allowing even that many favorable reference changes.
3. **Buy service with corrections.** Return to the fixed k. Sample
   uniformly, count the original errors exactly and correct every read.
   Check at ceil deciles, reserving the census as a certain fallback.
   Divide .05 equally among nonfinal looks. Stop once the upper count
   minus e is at most L. With probability at least .95 every checked
   upper bound holds, so adaptive stopping is covered. The reserve
   variant subtracts floor(.02k) from L to leave room for that many
   errors when writing final corrections. It still requires exact audit
   counts. See [what breaks with a fallible reviewer](noise.md).
   The code's unsafe field always compares untouched mistakes
   against the original L. [Directing review by rank](ranked.md) tests
   another way to pay this cost.

Each guarantee concerns one prechosen procedure and table unless adjusted.
Sampling whole families, skipping hard labels, training on the audit or
choosing the cheapest successful method retrospectively changes the problem.

## A sequential rule and what even an optimal test misses

[Implementation](audit.py) · [Power envelope](power.py) · [Checks](test_audit.py)

At time t let e be mistakes seen and H(w) = choose(w,e) choose(N−w,t−e).
Use the average of H(w)/H(B) at four alternatives w, rounding 30%, 40%,
50% and 60% of N up and clipping to [B+1,N]. Stop on reaching 20, or
if e exceeds B. Give an impossible low count no evidence. Cap at 240.
The alternatives were chosen after seeing performance. Use the rule
unchanged on a new random order for its guarantee. This is a finite
likelihood ratio construction related to the sequential methods of
[Waudby-Smith and Ramdas, NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/file/e96c7de8f6390b1e6c71556e4e0a4959-Paper.pdf).

For a particular observed order the same ratio applies because orders
with e errors are equiprobable given e. Under B each ratio starts at one
and is a nonnegative supermartingale. Summing next-step alternative
probabilities over continuations possible under B gives at most one,
including at support boundaries. The stopped mixture therefore has
expectation at most one. Crossing costs at least 20 on those paths, so
its probability is at most .05. Each ratio increases weakly in e on the
null support (divide neighboring binomial products). Crossing is an
increasing event. Marking fewer errors in the same random permutation
can only reduce its probability. This proves control for every W ≤ B.
The family variant uses 1,400 for a union bound over 70 suite-seed tables.

Exact operating probabilities come from counting binary strings with W
ones. Carry surviving prefix counts by e, multiplying by choose(step,
added errors) for each block. At the first crossing multiply by the
number of compatible completions and retire that mass. Divide by
choose(N,W). Charge the cap to survivors. The same recurrence evaluates
the correction schedule. Tables round only after calculating probabilities.

For one fixed maximum t, any rule seeing **only this uniform error stream**
can be simulated after t draws. Conditional on the final count, order
contains no further information about W. Move any rejection probability
from a lower likelihood ratio to a higher one at equal boundary size.
Power can only increase. By monotonicity, rejecting high counts and
randomizing at one boundary to spend exactly .05 is optimal for every
W > B and valid below B. Include high counts impossible under B for free.
More reads can simulate fewer, so binary search gives the first cap with
90% power at each true W. This upper envelope allows randomization.
Features, targeted labels or assumptions about errors can change it.

| Suite | N | Best by 120 (%) | Best by 240 (%) | Smallest 90% cap | Largest 90% cap |
| --- | --- | --- | --- | --- | --- |
| RTE1 | 800 | 99.87 | 100.00 | 42 | 65 |
| RTE2 | 800 | 99.50 | 100.00 | 52 | 73 |
| RTE3 | 800 | 99.40 | 100.00 | 50 | 77 |
| Human edits | 1920 | 34.37 | 55.62 | 356 | 762 |
| CommitmentBank | 306 | 99.46 | 100.00 | 27 | 106 |

Average power over the ten fitted policies, range of required caps.
Rounded 100.00 need not mean certainty. The early rule detects failure
by 120 on 98.30%, 95.17%, 94.76%, 15.37% and 97.54% respectively.
On the human edits we can improve the rule considerably, yet 120
uniform reads remain inadequate. Even 240 reads detect only 26.19%
with this rule, falling to 2.60% under family control. By contrast
the three RTE sets and CommitmentBank exceed 99% by 240 even with
family control. These are design probabilities computed from complete
tables. No human audit was conducted.

**Decision.** Budget a short whole-batch check before optimizing a veto
where severe shifts are plausible. If it fires, change answers, reduce
service or stop. If it stays silent near the boundary, fund more evidence
or leave the batch unresolved. A favorable service calculation says
nothing about which specific decisions are safe.
