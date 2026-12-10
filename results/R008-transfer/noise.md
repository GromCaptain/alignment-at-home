# When the reviewer can miss an error

[Batch audit](audit.md) · [Calculation](noise.py) · [Checks](test_noise.py)

The batch audit reserves room for mistakes in **writing corrections** while
requiring an exact count of the original errors observed. What if the same
fallible reviewer supplies both the count and the replacement answer? A cap
on reviewer mistakes still helps, but order-dependent errors can defeat the
original stopping rule. This exploratory calculation gives a counterexample,
a sufficient repair and sharp bounds on its cost. No reviewer data were used.

## A cap on four mistakes can still give 12.37% failure

Fix $k=245$ answers for release. At most $L=\lfloor k/20\rfloor=12$ may
be wrong. Suppose exactly 13 are wrong. Read in uniformly random order.
Replace every inspected answer with the reviewer's judgment. The reserve
schedule in [audit.py](audit.py) sets aside $r=4$ mistakes and uses the
remaining allowance of eight for uninspected items. Suppose we feed this
schedule the number of disagreements with the reviewer.

Let the reviewer endorse the first four erroneous answers encountered,
then judge correctly, always agreeing on correct answers. There are at most
four reviewer mistakes, regardless of the order. The first possible stop is
at 123 reads with zero observed disagreements. If at most four original
errors occur in that prefix, all are missed. Nothing gets fixed and the
batch fails. Otherwise at least one error is fixed, enough for this batch.
The exact failure probability is

$$
\frac{\sum_{e=0}^4 {13\choose e}{232\choose 123-e}}{{245\choose123}}
=0.1237136694\ldots
$$

This example allows the reviewer to react to order. A **fixed** second
labeling of the entire batch that differs from truth on at most four items
would suffice for the original reserve procedure. Apply the exact audit to
that labeling, including its values for unseen items. With probability at
least 95%, the resulting release has at most eight errors relative to that
labeling. Returning to the original truth adds at most four errors. Knowing
only how many judgments the reviewer gets wrong while reading is weaker.

## A rule that tolerates arbitrary placement of mistakes

Choose $0\le r\le L$ in advance. Assume at most $r$ reviewed judgments
are wrong in the run. The reviewer's entire error pattern may depend on the
order. Keep the release, original answers, true labels and random sampling
design fixed as in the batch audit. Every read counts once. No audited
answer is revised again.

At a scheduled look after $t$ reads let $d$ count disagreements between
the original and reviewed answers, and $e$ count true original mistakes
in that prefix. One mistaken judgment changes the count by at most one.
Hence $e\le \min(t,d+r)$. Take the ordinary decile cutoff $c_t$ for
**exact** counts and untouched allowance $L-r$. Stop only when

$$\min(t,d+r)\le c_t.$$

This always stops by census. For clarity, $c_t$ is the largest count
accepted by the one-sided hypergeometric test in the batch audit, or
$-1$ if none passes. Acceptance extends downwards. At the first unsafe
total $e+L-r+1$, the lower tail at $e$ equals the chance the complement
contains at least $L-r+1$ errors. This chance rises weakly with $e$ by
coupling, unless the complement is too short to fail, when all counts pass.

With probability at least 95% over the uniform order, all the scheduled
bounds for the **true** counts hold simultaneously, by the same union
bound over nonfinal looks. On that event, any robust stop implies
$e\le c_t$, so at most $L-r$ true errors remain outside the prefix.
At most $r$ errors remain inside. The guarantee holds even for an
adversarial reviewer subject to the cap. A bound on the *expected*
number of reviewer mistakes would require a separate argument. The
guarantee is for one chosen release and procedure.

## Exact range of expected reads

For binary answers, every prefix satisfies

$$\max(0,e-r)\le d\le\min(t,e+r).$$

Hiding the first $r$ original mistakes attains every lower bound on
the same path. Falsely changing the first $r$ correct answers attains
every upper bound. Both strategies can act online. Stopping is monotone
in the disagreement count, so these two reviewers attain the earliest
and latest stops on **every** order. Averaging gives sharp bounds on
expected reads for this rule. Other rules might do better.

Compute the bounds by converting each look back to a threshold on $e$.
If $c_t=t$, stop unconditionally. Otherwise the earliest strategy can
stop when $c_t\ge r$ and $e\le c_t$. A reviewer making no mistakes can
stop when $e\le c_t-r$. The latest strategy can stop when $e\le c_t-2r$.
Use the exact first-crossing path counts in [audit.py](audit.py) with
these thresholds.

For the five external suites we used each seed's original margin-ranked
release and set $r=\lfloor k/50\rfloor$. Under the robust rule **even the
earliest possible reviewer averages essentially a census**. Expected reads
rounded to two decimals equal the full 640 on each RTE set, 1,536 on the
human edits and 245 on CommitmentBank, averaging ten fits equally. The
original exact-count reserve schedule also rounds to census throughout.
With no reserve and perfect review the mean on human edits falls to
1,383.00. The other four still round to census.

To see where the extra protection costs more, vary the number of original
errors in a **hypothetical** release of 640, holding the reserve at 12.
The first two columns of costs assume exact counts. Exact uses no reserve.
Reserve leaves room for final mistakes. The last three use the robust
rule, including Clean where the reviewer happens to make no errors.

| Original errors | Exact | Reserve | Earliest | Clean | Latest |
|---:|---:|---:|---:|---:|---:|
| 0 | 128.00 | 192.00 | 384.00 | 384.00 | 512.00 |
| 16 | 226.23 | 355.91 | 388.02 | 500.96 | 512.00 |
| 33 | 357.44 | 494.90 | 494.97 | 516.83 | 575.99 |
| 64 | 495.88 | 575.92 | 575.92 | 576.00 | 576.00 |
| 96 | 526.73 | 576.00 | 576.00 | 577.44 | 639.48 |

Even an initially perfect batch can be costly to certify. Before relying
on cheap sequential correction, test whether an independent process can
justify a hard error cap or exact original counts. These calculations
supply neither. If establishing the cap requires more reads, charge them
separately.

## Replay

From this directory use Python 3.12. Run **python -I -B test_noise.py**
for a one-draw recurrence checking the counterexample, exhaustive small
order and corruption checks of the cost extrema, and checks of simultaneous
residual protection. Run **python -I -B noise.py ../../..** after the
[study](README.md) to reproduce the numbers. Replace the final argument
with the local directory containing the known and external evaluation
folders. The implementation uses integer path counts and rational means,
then rounds for display.
