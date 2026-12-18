# Can we use both the answers and the time of completion?

[R008 r1](../../research/tasks/R008.md) · [Fresh questions](questions.md) ·
[Exact checks](joint.py) · 18 December 2026 · Awaiting review

**Two separate 5% limits can allow 100% conditional failure.** Even
when a timing signal alone and any two final answers alone each pass
their tests, acting on the combination can select only failures.
The example with 100% is rare. A rule already proposed for two answers
gives **34.48%** on a more frequent observation with just four errors.

## What a recipient can see

Use the [fixed release](README.md#what-is-promised). Of 400 original
binary answers, 16 are deferred in advance. Read distinct served items,
repair every error found using the exact reference and leave the rest
alone. Failure $F$ means four or more errors remain among the 384 served.
Every reference table is possible. Count time in reads. A hit is an
error found by a read.

* The recipient can see up to $k$ final answers and one light about
  **the same audit**. A run ending by read $B$ is quick. The light is
  always on for quick runs and comes on independently with probability
  $1/10$ for late ones. No other information about the run is released.
* For every fixed table and joint observation $E$ require
  $20\Pr(F\cap E)\le\Pr(E)$. This covers any selection using these
  observations, including choosing positions using the light, previously
  seen answers and independent coins. With coins fixed, each leaf
  specifies positions and values. The inequalities add over leaves.
* The recipient need not know which displayed answers are wrong. On a
  fixed table, seeing the original value at an originally wrong position
  is precisely the event that the error survived.

| Answers | Deadline $B$ | Minimum clean reads with answers alone | Minimum with both | Worst joint risk if reusing the [answers rule](answers.md) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 280 | 269.35411 | **280.37509** | 34.48% |
| 2 | 280 | 331.55735 | **331.55735** | 5% |
| 2 | 331 | 331.55735 | **331.98012** | 21.35% |
| 2 | 332 | 331.55735 | **332.93391** | 34.48% |
| 2 | 340 | 331.55735 | **340.41039** | 34.48% |
| 3 | 280 | 372.97676 | **372.97676** | 5% |

Rounded. Minimize expected reads on an all-correct table over arbitrary
adaptive rules valid on **every** table. The last column tests specific
rules. For one answer at 280 even the light alone fails its test.
For two or three answers at 280 the old rules never finish that early.
The light is then independent of everything the audit did.

Four visible answers suffice to force 381 reads [even on their own](answers.md#why-one-family-of-constraints-suffices).
An exact read count also forces 381 by the [exact-bit argument](README.md#why-an-exact-bit-is-enough)
at 380. This applies to the [full CLI output](answers.md#what-the-existing-tool-reveals)
under the stronger conditional contract. The original unconditional
guarantee is unchanged.

## Why the two tests miss the problem

**Light on.** Given a particular answer pattern with risk at most 5%,
turning on the light reweights every run by a factor between $1/10$
and one. Failure odds can grow from $1/19$ to at most $10/19$, giving
probability at most $10/29$.

Take the old two-answer rule and $B=332$. With four errors it finishes
quickly exactly when it misses all four. It stops then at 331 or 332.
Every stop after a hit costs at least 347. Fix two of the four positions
and consider the event that both errors survive. The old rule spends
exactly its 5% budget on this pattern. All the failures are quick and
all the successes late. Thus the bound $10/29$ is attained. The worst
risk for the light alone is only $1/39$ across all tables and both
signals. The joint event of this pair surviving and the light being
on has probability about $0.0009121$ on that table. The same split
holds for deadlines 332 through 346.

**Even at 280** one can attain $10/29$ while passing both separate
tests. Sample uniformly, reading 280 with probability
$p=3/(19\binom{104}{2}+3)$ and 381 otherwise. The light alone gives
at most $10p/(1+9p)$. Given that two specified errors survive, the
two sample sizes receive relative weights $p\binom{104}{2}$ and
$(1-p)\binom{3}{2}$. Only the former can fail. The ratio is $1:19$,
sufficient for all patterns by the argument below. When all answers
start wrong, the shorter sample always fails. Seeing the pair survive
and the light on gives exactly $10/29$.

**Light off.** Quick successes can disappear altogether. Here is a
different uniform random order rule at 280.

1. With exactly one hit at 280 stop with probability $1/10000$.
2. With no hits at 281 stop with probability $1/40000$.
3. Otherwise read through 381. Stop there with at least three hits.
   With fewer hits read all 384.

The worst risks in the two separate tests are below 4.16% for any
pair of answers and 0.002% for the light, by [finite enumeration](joint.py).
Now fix a table with four errors. Specify two that survive and observe
a dark light. Step 1 would light up. Step 3 would leave at most one
error. Only step 2 is possible and **all four errors survive**. The
joint event has probability

$$
\frac{9}{10\cdot40000}\frac{\binom{103}{4}}{\binom{384}{4}}
\approx 1.12\cdot10^{-7}.
$$

The 100% is conditional on this rare event. No estimate here uses a
frequency distribution over reference tables.

## Certifying the joint guarantee

Fix $1\le k\le3$. Write $m$ for the original error total, $i$ for hits,
$u$ for unread
items, $r=m-i$ for survivors and $C(n,j)$ for a binomial coefficient,
zero outside support. Set $s_r=19$ on failure and $-1$ on success.
Use these weights, dropping a common factor for each observation.

| Weight $L$ | Quick | Late |
| --- | ---: | ---: |
| Light on | 10 | 1 |
| Light off | 0 | 1 |
| No light observed | 1 | 1 |

Let $x_{iu}$ count stopped binary prefixes in query order, averaged
over private coins. For each $m=4,\ldots,384$ and separately for each
light state require

$$
\sum_{i,u} x_{iu} L(u) C(u,r) C(r,k) s_r \le 0.
$$

This follows by summing over choices of $k$ original errors that survive
and averaging over placements, as in the [prefix argument](answers.md#counting-the-stops).
It is necessary for any adaptive order. For fixed coins each binary
prefix specifies the identities queried, and there are $C(u,r)$
completions with that total.

For the proposed rules use a uniform random order with stopping based
only on hit bits and coins. Conditional on $r$ and the light, survivors
are exchangeable among the original errors. A particular pattern with
$a$ missed and $b$ repaired errors, $a+b\le k$, replaces $C(r,k)$ by
a constant times $C(r,a)C(m-r,b)$. The ratio of the latter product to
$C(r,k)$ is nonincreasing for $r\ge k$. All smaller $r$ are successes.
Thus the inequalities suffice for every pattern on each placement.
For $m<4$ failure is impossible.

**Upper bound on cost.** [The program](joint.py) proposes supports
by changing the first few pairs of unread counts in [answers.py](answers.py).
At $(k,B)=(1,280)$ it ties five additional stops $(2,54),\ldots,(2,58)$
to the mass at $(1,54)$. These choices came from trial solves.
Solve the [completion equations](answers.md#counting-the-stops) and
the lit inequalities at equality on this support. Implement each stop
with probability equal to its mass divided by the available prefix mass
at that state. The replay checks every capacity and total, then checks
both signals for **all** $a,b$ directly.

**Lower bound on cost.** For $B\le380$ truncate at 381 for the bound.
Truncated runs remain late successes, with weakly more survivors.
This can only improve the displayed inequalities. Choose nonnegative
prices $z_m$ for the lit inequalities and zero prices below four.
Subtract the sum of priced left sides from expected unread items on
the clean table. This bounds feasible savings from above. Maximize the
result even over infeasible rules.

The value of stopping at a single prefix is

$$
D(i,u)=u\mathbf1_{i=0}
-L_{\rm on}(u)\sum_{r=0}^u z_{i+r} C(u,r) C(r,k)s_r.
$$

At $u=3$ take $V(i,u)=D(i,u)$. With more unread items use

$$
V(i,u)=\max\{D(i,u),V(i,u-1)+V(i+1,u-1)\}.
$$

Continuing adds both possible child prefix scores. The sum over
completions already counts all placements, and only the all-zero
prefix earns clean savings. Randomization cannot beat the maximum.
Thus $384-V(0,384)$ bounds clean reads from below.

The transpose solve suggests the prices. The recurrence tests all
stops, including omitted ones, using
$C(u,r)C(r,k)=C(u,k)C(u-k,r-k)$ and Pascal summation. The root
matches the feasible savings **exactly** for each new price in the
table, even though the lower bound ignores the dark inequalities.

## When does the price first rise?

For $k=1,2,3$ the first costly deadlines are respectively **269, 331,
372**. Every integer deadline from that threshold through 380 strictly
increases the minimum over answers alone. This holds for *any*
independent late lighting probability $0\le\rho<1$.

Below the threshold the original witness always finishes late. At
381 and above it always finishes in time. Either way the light adds
no information. To prove strictness in between, suppose a jointly
valid rule attains the answers-only minimum.

1. Ignoring the light preserves the answers guarantee. Every averaged
   answers inequality must be tight. Indeed the [old upper bound on savings](answers.md#matching-both-sides)
   uses a **strictly positive** price for every $m\ge4$, checked by
   `previous()`. Any slack survives truncation and would give strictly
   smaller savings than the optimum.
2. On each total let $A,H$ be the quick and late contributions to
   the answers inequality. Then $A+H=0$, $A+\rho H\le0$ and
   $(1-\rho)H\le0$. Hence $A=H=0$.
3. If a quick stop is possible, maximize hits $e$ over all quick
   histories with positive probability on any table. Complete one
   such history with exactly four additional errors on unread items.
   With total $m=e+4$, every quick history leaves at least four
   errors, hence contributes positively whenever it occurs. There is
   at least one such history. This contradicts $A=0$.

Any such optimum must therefore take at least $B+1$ reads. That exceeds
the answers-only price throughout the claimed range. A minimum exists
since mixtures over finitely many deterministic decision trees form a
compact simplex and the constraints are closed joint inequalities.

For example, if the light reports **exactly whether the audit finished
by 332**, the price with two answers is 333. The [exact bit](README.md#why-an-exact-bit-is-enough)
excludes all quick stops. Extend the old 331 and 332 stops to 333
using the next items in the same permutation. Those stops saw no hits,
so on every total $m\ge4$ they were failures. Extra reads can only lower
their contribution to the answers inequalities. Exchangeability still
holds, giving the matching rule.

## Replay and scope

Run `python -I -S -B joint.py` here with CPython 3.12.2 and the standard
library. It imports the adjacent `answers.py`. The expected prices
and risks are above. Only the display uses floating point. As an author
cross-check I tracked hits on two named errors directly, splitting each
next draw into a named error, another error or a correct item. This
reproduced $10/29$ at 332 and $1/20$ for the three new pair rules on
totals 4, 5, 9 and 15, with both named errors surviving and the light on.
This check shared the proposed stops. No independent review or Lean proof.

[Fithian, Sun and Taylor](https://arxiv.org/abs/1410.2597) study error
control conditional on selection. Here the readings can repair answers
and the randomness is in the audit and the report on a fixed population.
No claim of priority. A practical next test is to specify the actual
joint evidence used to relax oversight. Wall-clock delays, fallible
references and further information in the signal need their own models.

[Study and license](README.md#reproduce-or-challenge) ·
[Discuss in #21](https://github.com/GromCaptain/alignment-at-home/issues/21)
