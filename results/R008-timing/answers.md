# What if recipients see only a few final answers?

[R008 r1](../../research/tasks/R008.md) · [Timing study](README.md) ·
[Exact certificates](answers.py) · Author checks, awaiting review

Suppose each person sees only their own finalized answer. Can two people
pool their answers and still rely on a 95% audit guarantee? **The protection
can fall to about 77.21%** even for a rule attaining the minimum clean
cost for one recipient. This time there is no public light, bill or
other timing information.

Keep the [fixed release](README.md#what-is-promised). Among the 384
served items, every exact read repairs the answer if necessary. Four
surviving errors mean failure. On **every fixed reference table**, for
**every choice of up to $k$ served positions**, require at most 5%
failure conditional on each positive-probability pattern of final answers
there. The positions can also be chosen one at a time from earlier
revealed answers with independent coins. Each leaf of such a selection
rule just specifies positions and values once the coins are fixed.
The guarantee applies separately to each observation. It does not bound
the probability of at least one failure across many audits.

| $k$ | Minimum expected reads on the all-correct table | Failure possible for the attaining rule if one more answer is visible |
| ---: | ---: | ---: |
| 0 | 201.62618 | 100% for the census-on-hit benchmark |
| 1 | 269.35411 | 22.79% |
| 2 | 331.55735 | 32.52% |
| 3 | 372.97676 | 100% |
| 4 or more | 381 | 0% for the fixed 381-read rule |

Rounded values. The first column of costs optimizes over **all** adaptive
orders and stopping policies. The final column concerns the specific
witnesses here. For $k=1,2$ their worst patterns with one extra position
occur on a table with five original errors when all the exposed positions
are among those errors and remain wrong. The same number of errors and a
different pattern can give a different conclusion. The values come from
the finite tables below. No human judgments or model weights were used.

## What the existing tool reveals

The [fixed CLI at b2cb139](https://github.com/GromCaptain/alignment-at-home/blob/b2cb1393330b95b5e18130dafb845946ac9bc812/results/R008-cost/run_audit.py#L101-L121)
returns the read count, deferral count and final answers together.
The [rank implementation](https://github.com/GromCaptain/alignment-at-home/blob/b2cb1393330b95b5e18130dafb845946ac9bc812/results/R008-cost/rank.py#L63-L94)
fills in skipped answers ranked before the last hit. On a table with
four errors, put one at the first priority position. Seeing **that one
answer still wrong** implies no later error was detected either. This
happens with probability 1/20 and conditional failure is certain.
The same example works for the [clean benchmark](bounds.md#benchmark-before-conditioning)
that finishes at 381 after any hit. The tool promises unconditional
protection. I checked the source paths, without running or changing the CLI.

For the conditional contract, anyone using the full output already has
the exact read count. The [exact-bit argument](README.md#why-an-exact-bit-is-enough)
then requires at least 381 reads. The intermediate prices apply to
recipients with limited observations. Whether a service actually limits
their joint view is a separate implementation and governance question.

## Why one family of constraints suffices

Write $m$ for the number of original errors and $r$ for the number
remaining. Use $C(n,j)$ for a binomial coefficient, zero outside support.
Fix $1\le k\le3$. On a table with $m\ge4$, pick any $k$ of the original
errors. Seeing their original answers means they all survived. Sum the
joint risk inequalities over these choices. Necessarily

$$
19\,\mathbb E[C(r,k)\mathbf1_{r\ge4}]
\le \mathbb E[C(r,k)\mathbf1_{r\le3}].
$$

For a uniform random order with stopping based only on observed error
bits and private coins, the survivors are exchangeable among the original
errors. The same inequality is then sufficient. Correct original items
have fixed final answers. A specified pattern with $a$ surviving and $b$
repaired errors, $a+b\le k$, weights the law of $r$ proportionally to

$$
C(r,a) C(m-r,b).
$$

For $r\ge k$ the ratio to $C(r,k)$ is nonincreasing by cancellation,
so the pattern cannot weight failures more heavily relative to successes.
Any extra mass below $k$ contributes only successes. This argument also
covers zero denominators by cross multiplication. If $m<4$ failure
is impossible. [The replay](answers.py) checks all mixtures of $a,b$
directly as well.

At $k\ge4$ revealing any four surviving errors certifies failure on
that fixed table. Every failure of positive probability has such a
four-position witness. Thus the rule must succeed almost surely. Any
positive-probability stop with four unread items could be completed
with all four wrong. Reading 381 always suffices.

## Counting the stops

Let $n=384$ and $T=n-3=381$. For the lower bound we can truncate any
audit at $T$. All truncated histories still succeed. Truncation can
only increase the success side of the necessary inequality by leaving
more errors on those paths. This step uses the averaged inequality.
Changing what recipients see need not preserve each original conditional
probability.

Fix the coins, then average error placements uniformly at each total.
Each new queried identity reveals the next bit of a uniform string
with $m$ ones, even for an adaptive order. Original scores and answers
are fixed. Let $x_{iu}$ count terminal prefixes with $i$ errors seen
and $u$ positions still unread, averaged over the coins. Use $0\le i\le T$
and $3\le u\le n-i$. Complete every terminal prefix by fictitious bits
through length $T$. Counting strings with $j$ ones at that length gives

$$
\sum_{i,u} C(u-3,j-i)x_{iu}=C(T,j)
\quad(0\le j\le T).
$$

Completing instead to length $n$ gives $C(u,m-i)$ strings for each
prefix. There are $r=m-i$ survivors. Put $s_r=19$ when $r\ge4$ and
$-1$ otherwise. The necessary inequalities become

$$
\sum_{i,u} s_{m-i} C(m-i,k)C(u,m-i)x_{iu}\le0
\quad(4\le m\le n).
$$

Terms outside $0\le m-i\le u$ vanish. The savings objective on the clean
table is $\sum_u u x_{0u}$. These constraints alone give a relaxation.
They need not certify that the proposed stops can actually be reached.

## Matching both sides

**Construct the rule.** The array `TOP` in [answers.py](answers.py)
gives two candidate unread counts per hit count $i<T$, its entry and
one less. At $T$ allow only three unread. There are 763 candidates.
Solve the 382 completion equations and 381 risk inequalities at equality
on this support. The choice of support came from moving adjacent pairs
after trial solves. A floating-point search gave unreliable signs in
the tail for $k=1$. The certificates use rational arithmetic throughout.

Start with a uniform permutation. At each read length $t$, pool the
surviving prefixes by their number $i$ of hits. If their current total
weight is $A$, stop with probability $x_{i,n-t}/A$ using fresh coins.
Ignore unreachable states. Each unit continuing contributes one unit
to each next-bit extension. These are counts of prefixes, so there is
no division by two. The verifier checks capacity before every stop,
zero surviving weight at the end and all $C(n,m)$ completions for
each $m$. It builds the distribution of residual errors on each total
and checks the actual conditional guarantees. Random permutation makes
these guarantees valid for each placement.

**Certify the minimum.** Assign weights $h_j$ to the completion equations
and nonnegative $z_m$ to the risk inequalities. For every permissible
pair $(i,u)$ require

$$
\sum_j h_j C(u-3,j-i)
+\sum_m z_m s_{m-i} C(m-i,k) C(u,m-i)
\ge u\mathbf1_{i=0}.
$$

Multiplying by the nonnegative prefix counts and summing bounds savings
by $\sum_j h_j C(T,j)$. Solve the transpose on the same proposed pairs
for equality. The verifier checks signs, every column including omitted
ones, and exact equality of the bound and the feasible savings. Here
all $h_j$ happen to be nonnegative too. This lets the check stop adding
terms once the inequality holds and no negative terms remain. The
calculation makes no assumption that another optimal rule must use
the same support.

## Replay and next check

Run `python -I -S -B answers.py` with CPython 3.12.2 and its standard
library. The replay prints the clean price and worst conditional failure
after one extra answer for each $k=1,2,3$. Only the display uses floats.
The witness optimizes one table and can take up to 381 reads on others.
The controls and limits of the [timing study](README.md) apply. This
is a separate channel, with no joint promise when recipients also see
completion signals.

Try checking the inference from the all-surviving pattern to a mixed one.
The [joint analysis](joint.md) considers what happens when two answers
and a noisy light can be compared. The practical question is which
observations an actual recipient can combine before acting.
