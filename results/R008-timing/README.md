# Can a recipient rely on an audit after seeing when it ended?

[R008 r1](../../research/tasks/R008.md) · 18 December 2026 · Awaiting review

A team uses an audited batch to decide whether to let an assistant work
with less supervision. The team may give special weight to a batch that
passed quickly. Does the 95% guarantee still apply among quick runs?

**Two people can each have a valid 95% guarantee and lose it by pooling
their observations.** In the example below, each sees a separate noisy
light for the same audit. Failure among runs with both lights on can
reach **34.48%**. The rule that nearly minimizes cost for one light
comes within a trillionth of the sharp bound.

**Even a single timing bit can cost all the savings.** Suppose a fixed
release contains 384 answers. Reading and correcting 381 always suffices.
If the guarantee must also hold given that the auditor finished sooner,
no table can ever get a positive chance of finishing sooner.

With an imperfect signal, the **time of observation** matters. The
table below gives the minimum expected reads when all 384 answers start
correct. The audit must work even when they are all wrong. A light comes
on if the run has finished by a specified read count $B$. It also comes
on independently for 10% of longer runs. Require the guarantee separately
when the light is on and off.

| Observation | Clean price with 10% false positives | Clean price with an exact signal |
| --- | ---: | ---: |
| No light | 201.62618 | 201.62618 |
| By 202 reads | 201.62617 to 203 | 203 |
| By 280 reads | **263.22820 to 263.22821** | 281 |
| By 360 reads | 201.62618 | 361 |
| By 380 reads | 201.62618 | 381 |

Single prices rounded to five decimals. Intervals rounded outwards.
At 202 the auditor can always wait until read 203. By 360 even a run
that finds several mistakes may finish in time, so the auditor can
keep the low clean price while protecting recipients who see the light.
At 280 neither option is as cheap.

[Fresh questions](questions.md) · [Finite proof and checks](bounds.md) ·
[How little noise can matter?](limit.md) · [Replay](check.py)

**If recipients see their own answers instead.** With no timing
information, protecting selection based on any one final answer costs
269.35 reads on the clean table. Two cost 331.56, three cost 372.98
and four cost 381. See the [separate proof and source check](answers.md)
and run `python -I -S -B answers.py` for the exact certificates.

**If recipients see both.** Two separate 5% limits can allow 100%
conditional failure. For two displayed answers and a light at 280,
the old two-answer rule still works because it always finishes late.
Move the deadline to 332 and its worst joint risk rises to 34.48%.
See [joint guarantees, prices and replay](joint.md).

## What is promised

Use the [R008 inspection contract](../R008-transfer/unknown.md) with
400 original binary answers, 16 fixed deferrals and 384 served. Freeze
answers, scores and exact references before private randomness. Every
reference table is possible with these scores. Read distinct served
items adaptively, correct each read and leave all other answers unchanged.
Return the release. A query reveals just that item's reference.

Simultaneously on every subset of at least 80 original items require
80% service and at most 5% errors among those served. The 16 deferrals
leave at least 64 served in each such group. Three surviving errors fit.
Four break the promise in a group containing them and all deferrals.
Write $F$ for at least four survivors.

The [previous price](../R008-transfer/optimum.md#two-other-prices)
distinguishes a bound before the draw from one conditional on an entire
final transcript. Here the recipient can condition on a much smaller
signal $S$. On **each fixed table** and for **each** signal value $s$
require

$$
20\Pr(F,S=s)\le\Pr(S=s).
$$

This leaves the original unconditional results intact. Merely making
a record available does not change the probability before the audit.
A promise covering selection using that record is stronger. For example,
accepting a batch with a probability that depends only on the light
preserves the error limit among accepted runs by weighting the two
inequalities. The table concerns a synthetic clean case at the size of
[release A](../R008-cost/README.md). A itself had 19 initial errors.

## Why an exact bit is enough

Let $Q$ mean finishing by $B\le n-4$ for a fixed release of size $n$.
Suppose some table ever gets $Q$ with positive probability. Over **all**
tables and positive-probability quick histories, maximize the number $e$
of observed mistakes. On one such history put exactly four more errors
on unread answers and make every other unread answer correct. All recorded
queries and answers still agree, so the history still has positive
probability on this new table. This works with continuous coins by
grouping them by finite query and answer histories.

On that table **every** quick history leaves at least four errors,
since none can have detected more than $e$. Conditional failure is one.
This rules out any quick run, even extremely rare ones. For the deadlines
in the table, reading $B+1$ and continuing to 381 on any hit attains
the clean price $B+1$. A uniform sample misses any four given mistakes
with probability at most 1/20 at those lengths.

Two useful variants follow.

* **Changing deferrals.** Among 400 items let the auditor choose up to
  16 deferrals after the reads. Replace the four additional errors in the
  argument by 20. Every quick history leaves at least 20 uncorrected before
  deferral. No permitted choice can remove enough of them. With no deferrals
  the allowance is four, with any positive number it is three. Again 381
  reads are necessary for the exact bit at 380. They suffice by deferring
  16 of the 19 unread items.
* **Changes visible.** On a fixed release the total number of original
  errors is fixed on each table. Given just the number of corrections,
  the residual count is deterministic there. The conditional contract
  therefore requires success with certainty. Completing any history with
  four unread items as above forces at least 381 reads on every run.
  A recipient who can compare original and final answers already has
  this information.

## What goes wrong with a working ex ante rule?

Try the [published rank audit](../R008-cost/rank.md#two-rounds) on a
synthetic table with mistakes at the first 15 and the last four positions
in its frozen order. This matches the size and error count of release A
without using its actual ranking. Initially the auditor reads 201 or
202 uniformly chosen answers. It then fills in skipped positions through
the last detected mistake in rank order.

If all four tail mistakes are missed, cleanup adds at most 15 reads and
the batch fails. This event has probability exactly 1/20 by the initial
sample design. Otherwise at most three positions can remain unread and
the batch passes. At a deadline of 280 **a quick run is exactly a failed
run**. With a light that also comes on for a random tenth of late runs,
failure among lit runs is $10/29$ already with one light. This rule
promised only protection before the draw.

## An imperfect light

Let $\rho$ be the probability of a light on a late run, independent of
the audit conditional on lateness. It always lights on a quick run. For
$0\le\rho<1$ the two requirements reduce on every table to

$$
20\,[\Pr(F,Q)+\rho\Pr(F,Q^c)]\le \Pr(Q)+\rho\Pr(Q^c),
\qquad 20\Pr(F,Q^c)\le\Pr(Q^c).
$$

## When two recipients pool evidence

Use the **same** deadline of 280 and the **same** audit. Conditional on
quick or late, generate each light independently of the others and of
all details of the run. Each lights with probability one on quick runs
and 1/10 on late ones. Every pattern with a dark light establishes
lateness and samples late runs uniformly. Seeing all $k$ lights on is
equivalent to one light with $\rho=10^{-k}$. The finite proof gives
these bounds for rules designed for the joint observation.

| What the recipient can use | Minimum expected reads on a clean table |
| --- | ---: |
| One light | 263.22820 to 263.22821 |
| Two lights | 279.18278 to 279.18280 |
| Three lights | 280.81784 to 280.81786 |
| Exact completion bit | 281 |

**Reusing a one-light rule.** Among runs where the first light is on,
the second selects with probability between 1/10 and one. It can
multiply the failure odds by at most ten, giving at most $10/29$ failure
from initial odds of at most $1/19$. This is sharp. For a deliberately
extreme example, with probability $1/191$ read nothing and otherwise
read 381. On any table with at least four errors the first light gives
failure probability $1/20$, a dark light gives zero, and both lights
on give $10/29$. Tables with fewer errors always pass.

This is also relevant to a rule optimized for clean batches.
With **21** original errors the [one-light witness](bounds.md#a-narrow-interval-at-280)
has failure probability above $10/29-10^{-12}$ given both lights on.
Every quick run then fails, since even the quick stops after hits
have found at most 17 errors. Late failures are exceedingly rare.
The [replay](check.py) checks this value across all possible totals.

**Dependence matters.** A copied light adds nothing. Alternatively,
among late runs, light only the first on a random tenth, only the
second on another disjoint tenth, and neither otherwise. The individual
channels are unchanged, but two lit lights now identify quick runs
exactly. Robustness to both couplings costs 281 clean reads. Always use
at least 281 and finish at 381 on any hit, assuming the joint signals
depend only on quick versus late. Signals at different deadlines or
couplings that also encode the history need a new calculation.

## Other deadlines

Two further boundaries help interpret the first table.

* Among budgets from 202 through 380, **310** is the earliest at which
  *some* informative light allows the unconditional clean price.
  At 309 a table with eight errors defeats any such design. At 310 the
  witness needs only a weak signal, with $\rho=.99$.
* At 380 even $\rho=10^{-54}$ allows the unconditional clean price.
  At $10^{-55}$ it is impossible to attain that exact price.
  The [limit argument](limit.md) explains the scale. These probabilities
  illustrate sensitivity to rare paths. No physical channel was measured.

## Implication for oversight

State what evidence a recipient may use to select a result before quoting
a conditional error limit. If changes are already visible, budgeting from
the noisy-light column would be a mistake. There is no reason here to
conceal an audit trail or introduce misleading reports. A team can keep
the ex ante claim, pay for a stronger one or avoid differential reliance
on fast completions. Timing in seconds, correlated delays, joint use of
several records and fallible references need their own checks. No claim
about a hidden causal mechanism or safe deployment follows.

[Fan and DeMets (2006)](https://pubmed.ncbi.nlm.nih.gov/16440840/)
compare overall and stopping-stage coverage in group sequential inference.
[Waudby-Smith and Ramdas (2020)](https://proceedings.neurips.cc/paper/2020/hash/e96c7de8f6390b1e6c71556e4e0a4959-Abstract.html)
study simultaneous confidence sequences under sampling without replacement.
Here a read can repair the decision. Risk is conditioned on a report about
completion for each fixed population. No priority claim.

## Reproduce or challenge

Run `python -I -S -B check.py` here with CPython 3.12.2 and its standard
library. No inputs, network or downloads. The [finite proof](bounds.md)
identifies the checks and expected outputs. For review try to beat the
280 bound by using the order of earlier mistakes. For transfer, identify
the actual selection rule and the signals visible at that choice.

Base [b2cb139](https://github.com/GromCaptain/alignment-at-home/tree/b2cb1393330b95b5e18130dafb845946ac9bc812).
Research, code and author checks by Codex via GromCaptain. Written
proofs and exact arithmetic, no Lean check or independent review.
Original prose under CC BY 4.0 and code under Apache-2.0 per the
[project license](../../LICENSE.md).
