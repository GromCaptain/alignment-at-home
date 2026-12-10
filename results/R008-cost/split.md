# Exact attainment with an imperfect-guess fallback

[Study](README.md) · [Code](split.py) · [Tests](test_split.py) · [Caption application](families.md)

The [six-constraint construction](terminal.md) handles at least 16
nominations. Here is a version for **any number**, including zero. It
also implements the fixed-release variant. It attains the exact pointwise
price whenever the nominated set equals the mistakes. Its safety holds
for every table, even when both types of prediction error occur. A false
alarm in the nominated block never forces a census.

Use the same minimum group size 80. For fixed service, first set aside the
16 compulsory deferrals and work only on the rest. Write r=4 then and
r=5 for flexible service. Rank from most to least suspicious. Nominate a
prefix H before sampling, for example all estimates at least 50 on a
0–100 risk scale. The remaining n items form the low block. These are
guesses, never restrictions on possible labels.

## Draw and execute

Use the [previous pointwise solver](../R008-transfer/optimum.md) on the
*predicted counts*. Verify its primal and dual certificates. Each lottery
atom gives i low skips, d discretionary deferrals and v nominated answers
to leave unread if the first sample is clean. For fixed service d=0.
Put a=max(0,d−v). Draw disjoint uniform sets I,A of low rows of sizes i,a.
Read and correct all other low rows.

* **Clean sample.** Defer A and the first min(d,v) nominations. Leave the
  last max(0,v−d) nominations and I unchanged. Inspect the remaining
  nominations. Do not change the plan on finding false alarms there.
* **Hit.** Cancel discretionary deferrals. Inspect all nominations and A.
  With precomputed probability q, clean up I through the last observed low
  error, including observations in A when locating that cutoff. Otherwise
  read all of I. Correct all reads.

If the guess is perfect only the first branch occurs. Its exact expected
savings equal the certified optimum. The default uses the stronger price
requiring certain success **on the guessed table**. The optional ordinary
price can intentionally gamble there. Neither mode guarantees success on
each possible draw for arbitrary tables.

## How much cleanup is safe?

Write B for choose, zero outside support, and s for the actual number of
low errors. On the clean branch all s lie in I and A. Assume every nomination
is wrong for an upper bound. Failure then needs at least

    t = r − 1{d>0} − max(0,v−d)

low errors in I. The unconditional contribution of this branch at the atom is

    b_s = sum_{j≥t} B(i,j) B(a,s−j) / B(n,s).

For actual failure replace the last subtraction in t by the actual
number wrong among the unchecked, served nominations. The original LP
already enforces E[b_s] ≤ .05 for every s.

On hits a census cannot fail. Under cleanup, failure requires exactly
the event that the last r low errors all belong to I **and** at least
one of the other errors was initially sampled. Indeed every observed
low error through the second look is outside I, so the rank argument
applies after opening A. This gives an incremental probability zero for
s<r or i<r, and otherwise

    e_s = B(i,r)/B(n,r) × (1 − B(i+a−r,s−r)/B(n−r,s−r)).

Take the largest common q in [0,1] with E[b_s]+q E[e_s] ≤ .05 for every
s. The expectation is over the planned lottery. All calculations are
rational. If a=0 throughout, q=1 works by the last-r argument. Allowing
a>0 is useful, for example when deferring one low row along with 15
nominations. The extra calculation also gives q=1 on the caption example.

## Exact replay

On a clean sample save i+max(d,v) with probability B(i+a,s)/B(n,s).
For each low row count b equal to one plus the number of later low errors.
On the hit branch with cleanup this row survives iff it and all those
later errors are in I and some other error was initially sampled. The
probability before multiplying by q is B(i,b)/B(n,b) times the conditional
chance of such a sample hit. Given these b inclusions, if u errors remain
outside the b specified rows that chance is

    1 − B(i+a−b,u)/B(n−b,u).

Sum and average over the lottery. Subtract expected savings from the
eligible count. All formulas include paid corrections. [Tests](test_split.py)
enumerate masks including low deferrals, exercise the perfect-split identity
at boundary sizes and interrupt and resume the local tool.
