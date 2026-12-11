# The cost of losing one error location

[Study](README.md) · [Code](localization.py) · [Exact witnesses](localization.json)

Even a nearly perfect warning list can leave a substantial audit bill.
Suppose 18 of 19 errors in release A are pinpointed and the last is
somewhere among the other 366 answers, with no clue where. The exact
minimum expected bill rises from **209.01 to 239.37 reads**. This increase
survives arbitrary adaptive search. A simple rule reaches **240.53** by
reading the 18 nominees and using the [count-only schedule](symmetric.md)
on the rest. The rule only needs the list of nominees.

This is a controlled change in information. We use release sizes and
error counts from the study, then vary placement mathematically. No
claim is made that any reader actually pinpointed those errors.

## What must remain safe

Hold the release fixed. Keep the highest absolute direct scores in stable
input order, deferring 16. Under the [subset contract](../R008-transfer/unknown.md)
for groups of size at least 80, success then means at most three remaining
errors. Every possible binary reference table must succeed with probability
at least 0.95 over private audit randomness. Inspecting an item reveals its
exact reference. Only inspected answers may be corrected. Count distinct
reads, including corrections and follow-up checks.

All nominations and side information are frozen. The audit can plan for a
specific number and pattern of errors, but must remain safe if every
nomination is wrong. Treating a forecast as guaranteed true would remove
the need to rule out many additional errors and change the problem.

Write $k$ for release size, $W$ for the number of errors in the cost
scenario and $C=k-W$. Give the auditor the locations of $W-h$ suspected
errors. In the scenario all those nominations are right. The remaining
$h$ errors occupy a uniformly chosen subset of the other $C+h$ positions.
The cost below is minimized over **all** safe audits, including those
that know this design scenario, use identities and interleave reads
arbitrarily. The optimum is also the minimax expected cost over placements
of the $h$ errors. A particular placement can cost less for a rule with a
lucky additional guess.

| Release | $k$ | $W$ | All located | One dispersed | Two dispersed | Four dispersed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 384 | 19 | 209.01 | 239.37 | 263.30 | 296.91 |
| D | 598 | 35 | 328.58 | 375.71 | 412.76 | 464.77 |
| E | 384 | 25 | 211.54 | 241.57 | 265.15 | 298.28 |
| F | 384 | 13 | 206.47 | 237.17 | 261.43 | 295.53 |
| K | 289 | 14 | 156.82 | 179.62 | 197.60 | 222.87 |
| M | 519 | 24 | 282.28 | 323.51 | 356.02 | 401.63 |

Prices are rounded from matching rational lower and upper certificates.
With all locations specified there is just one placement, so the first
price is the [unrestricted pointwise floor](../R008-transfer/optimum.md).
Revealing another uniformly selected true location can only help, since
ignoring the revelation recovers the previous experiment. At the opposite
endpoint $h=W$ this model gives a single anonymous stratum.

### What two executable rules pay

The rank columns use [rank.py](rank.py) with the nominees first. The perfect
order puts all errors first. With one dispersed, only the first $W-1$ are
pinned down. The simple column checks the nominees and then applies
`symmetric.inspect` on a fresh uniform permutation of the rest. Both
columns average over placements where applicable.

| Release | Perfect order, rank | One dispersed, rank | One dispersed, simple | Simple excess over optimum | Strict swap optimum |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 209.75 | 255.38 | 240.53 | 1.16 | 239.33 |
| D | 330.13 | 400.43 | 377.34 | 1.63 | 375.66 |
| E | 212.60 | 257.48 | 242.93 | 1.36 | 241.52 |
| F | 206.90 | 253.28 | 238.03 | 0.86 | 237.13 |
| K | 157.31 | 191.72 | 180.59 | 0.97 | 179.58 |
| M | 283.27 | 345.11 | 324.52 | 1.01 | 323.47 |

A **strict swap** moves the last of the first $W$ errors into one of the
last $C$ positions uniformly, disclosing the vacated position too. It is
now a nominated correct answer, still subject to all-table safety.
The last column solves this variant separately. This distinction matters
because the main one-dispersed experiment includes the possibility that
position $W$ itself holds the last error.

For the rank mean, condition on the initial skip size $u$. An item with
$r$ errors later in the order escapes inspection precisely when it and
all those errors were skipped. The probability is
$\binom{u}{r+1}/\binom{k}{r+1}$. In the uniform tail of size $n$ the $h+1$
gaps around errors contain $(n-h)/(h+1)$ correct items each in expectation
by symmetry. Summing these probabilities and averaging over $u$ gives
the displayed costs without simulation.

## A sharp finite price for partial information

Allow three disjoint sets. There are $b$ nominated wrong, $c$ nominated
correct and $n$ anonymous items. The cost scenario assumes correct
nominations and $h$ anonymous mistakes. Let $L$ be the residual allowance,
$\alpha=1/20$, and write impossible binomial coefficients as zero. For
each $m=0,\ldots,n$ and $s=0,\ldots,c$, consider alternative tables with
all $b$ nominees wrong, $m$ uniform anonymous errors and $s$ uniform errors
among the $c$ nominated correct, independently. Safety on each table
implies safety under each of these averages.

Fix the coins of any audit and follow it assuming the nominations hold.
The next anonymous identity may depend on the entire history. By symmetry
a particular prefix of $t$ anonymous reads with $e$ errors still has mass

$$
p_m(t,e)=\binom{n-t}{m-e}/\binom{n}{m}.
$$

At termination suppose it leaves $i$ nominated correct and $j$ nominated
wrong items unread. Under the alternative, all $s$ changed nominations
are missed with probability $q_s(i)=\binom{i}{s}/\binom{c}{s}$. On this
event the history agrees and the residual count is at least $m-e+j+s$.
These transcript events are disjoint. Counting only them lower bounds
failure even for an audit that behaves differently upon contradiction.

Assign nonnegative prices $z_{ms}$ to failures. The best savings less these
priced contributions, per ordered prefix, are bounded by the recursion

$$
V(t,e)=\max\left\{ V(t+1,e)+V(t+1,e+1),\quad
\max_{0\le i\le c,\,0\le j\le b}\left[
(n-t+i+j)p_h(t,e)-
\sum_{m-e+j+s>L}z_{ms}p_m(t,e)q_s(i)
\right]\right\}.
$$

At $t=n$ use just the stop choice. Off the support of $h$ the value is
zero by taking a census. The recursion even lets all nomination reads wait
until the terminal choice, which relaxes any prior commitments. Induction
and averaging over the coins give the lower bound

$$
k-V(0,0)-\alpha\sum_{m,s}z_{ms}.
$$

For attainment draw a deterministic stop plan from a rational lottery.
Shuffle the anonymous and nominated-correct sets independently. At a listed
$(t,e,i,j)$ stop the anonymous scan, leave a uniform $i$ of the nominated
correct and any fixed $j$ nominated wrong unread, and read the rest of the
nominations. If a checked nominated-correct item was wrong, finish by census.
Default to census if no stop matches. Correct every read. Under the
alternatives, failure now equals the counted expression for each fixed
placement by random permutation. Making some nominated-wrong items correct
only decreases failure, since their outcomes never control the plan.
Thus checking all $(m,s)$ suffices for every table. The attained cost is
identical for each placement in the scenario. Matching the average lower
bound therefore also proves minimax equality.

More generally there are finitely many deterministic plans. Maximizing
savings over their mixtures under the counted risk inequalities is a finite
linear program. Prefix histories can be merged by $(t,e)$ because both
stop reward and every penalty have identical coefficients there. Equivalently
the displayed recursion maximizes every priced objective even over
history-dependent rules. Linear programming duality gives sharpness for
general parameters. The reported cases need only the explicit matching
witnesses. [localization.json](localization.json) stores prices and mixtures.
The verifier counts surviving prefixes forward and checks every alternative
and exact equality to the backward bound. Search uses the earlier rational
simplex, adding plans by the recursion and omitted constraints as needed.

## Why one lost location has a linear price

Keep $W$ fixed, take $C$ large and disperse $h\le\min(W,4)$ errors.
For each such $h$, both the exact optimum and the simple rule cost
$\gamma_h C+O(1)$. The same statement holds if a bounded number of
nominated correct positions is disclosed, including the strict swap.
The leading coefficients are independent of $W$. The bounded remainder can depend
on $W$. For one lost location the unavoidable increase is about
**0.08257 reads per originally correct item**. This persists even though
one missed error by itself is within the allowed three.

| $h$ | Unread fraction at threshold $h$, $x_h$ | Optimal cost fraction $\gamma_h$ |
| ---: | ---: | ---: |
| 0 | 0.472870805 | 0.527129195 |
| 1 | 0.316227766 | 0.609700314 |
| 2 | 0.256620130 | 0.675152411 |
| 3 | 0.217016226 | 0.726734192 |
| 4 | 0.188041736 | 0.767228889 |

In particular $x_0=\alpha^{1/4}$, $x_1=x_0/5^{1/4}$ and
$\gamma_1=1-x_0^2-(1-x_0)x_1$. With one dispersed error the rank rule
costs $[1-(x_0+x_0^2)/2]C+O(1)$, about $0.652C$, by the gap formula
and the fact that its initial skip size is $x_0 k+O(1)$.

### Continuous thresholds and the upper bound

Grant all nominated labels and their correction for free for a lower bound,
or pay their bounded census cost for an upper bound. Study the anonymous
scan with $m$ marks at independent uniform points of $[0,1]$. Time moves
from left to right. Write $x$ for the remaining length. With $e$ marks
seen, stop once the remaining length reaches $x_e$ if still in that state.
After more than $h$ marks one may continue to census in the continuous
comparison. This has zero cost effect under the objective total $h$.

The surviving volume of ordered $e$ mark times by remaining length $v$
at or below the preceding thresholds is

$$
A_e(v)=\frac{(1-v)^e}{e!}
-\sum_{j<e} A_j(x_j)\frac{(x_j-v)^{e-j}}{(e-j)!}.
$$

This removes disjoint earlier first stops. The falling factorial $(m)_e$
counts ordered ways to choose the first $e$ marks. Choose $x_e$ so that
the probability of hitting any threshold through $e$ at total $m=e+4$
is exactly $\alpha$,

$$
\sum_{j\le e}(m)_j A_j(x_j)x_j^{m-j}=\alpha.
$$

The event increases with the last threshold. The replay brackets each
root in decreasing threshold order and verifies a positive derivative
there. As in the [finite schedule proof](symmetric.md), these are exactly
the unsafe stops for the corresponding totals. At objective total $h$
the expected fraction read is

$$
\gamma_h=1-\sum_{j\le h}(h)_j A_j(x_j)x_j^{h-j+1}.
$$

Partition the interval into $n$ equal bins. Conditional on distinct bins,
the ordered mark indicators have exactly the finite uniform law. For each
of the finitely many totals used here the probability of a collision is
at most $\binom{m}{2}/n$. Consequently finite and continuous hit probabilities
at any common grid thresholds differ by $O(1/n)$ uniformly. Shifting earlier
thresholds by $O(1/n)$ also costs only $O(1/n)$ in probability, since a
mark must lie in a shifted interval to change a comparison. By induction,
monotonicity and the strictly positive derivatives, the earliest feasible
integer thresholds of the simple rule have remaining fractions
$x_e+O(1/n)$ through $h$. The cap is later for large $n$. Applying the
same coupling to savings gives the claimed bounded read remainder.

### A matching continuous lower bound

This step matters because a feasible schedule alone cannot price missing
information. Charge a nonnegative $z_m$ for failure at each total
$m=4,\ldots,h+4$, zero otherwise. For an ordered history of $e$ exact mark
times, the density of that prefix and no further marks yet at remaining
length $x$ is $(m)_e x^{m-e}$ under total $m$. Let the stop payoff density
be

$$
g_e(x)=(h)_e x^{h-e+1}-
\sum_{m\ge e+4} z_m (m)_e x^{m-e}.
$$

The first term counts expected remaining length at the objective total.
The other terms charge failure. For $e>h$ take a census, giving value zero.
Before the next mark, a deterministic policy can only choose how far to
continue if no mark arrives. Conditioning on that next mark time therefore
gives the best payoff density

$$
f_e(x)=\max_{0\le y\le x}
\left[g_e(y)+\int_y^x f_{e+1}(s)\,ds\right],\qquad f_{h+1}=0.
$$

Randomization cannot improve the maximum. Set $H_e=f_e-g_e$ through $h$,
$H_{h+1}=0$. Differentiation cancels all but one price in
$D_e=f_{e+1}-g'_e$,

$$
D_e(x)=B_e x^3-(h)_e x^{h-e}+H_{e+1}(x),\qquad
B_e=4(e+4)_e z_{e+4}.
$$

Work backwards and choose $B_e$ by $D_e(x_e)=0$. The interval replay
checks every $B_e>0$. When $h-e\le3$, $D_e(x)/x^3$ is nondecreasing
for positive $x$ by induction. Hence the best $y$ is $\min(x,x_e)$,
since the derivative of the maximand in $y$ is $-D_e(y)$. The excess
$H_e$ is zero below $x_e$ and equals $\int_{x_e}^x D_e(s)\,ds$ above.
This preserves monotonicity of $H_e(x)/x^3$. Indeed it is $x$ times
the integral over $0<u<1$ of $u^3\max(0,D_e(xu)/(xu)^3)$, nonnegative
and nondecreasing. This starts with zero excess beyond the objective support.

Only $h=4,e=0$ requires another argument and only the initial state $x=1$
matters there. On $[0,x_1]$, $D_0(x)=x^3(B_0-x)$. Its integral over
that interval is negative, as checked exactly, so the primitive takes
its minimum there at $x_1$. Above $x_1$ all excess functions used in
$D_0$ are on their polynomial branches. In powers of $x-x_1$, the
coefficients of $D_0$ in ascending order have signs
$-,-,-,+,+,+,+,+$. Descartes' rule gives only one positive shifted root,
already located at $x_0-x_1$. The primitive thus reaches its global
minimum at $x_0$. This proves the required initial decision too.

The continuous thresholds consequently maximize savings less priced
failures. They spend exactly $\alpha$ on every priced total. Any finite
valid audit can be run at bin boundaries, taking a census if a collision
is observed. Given distinct bins this simulates its anonymous trajectory,
even for adaptive identity choices under uniform placements. At each
priced total its continuous failure probability is at most
$\alpha+O(1/n)$ and its objective savings fraction changes by $O(1/n)$.
Since the prices are fixed finite constants, its savings cannot exceed
the threshold savings by more than $O(1/n)$. Multiplying by $n=C+O(1)$
proves the lower bound. No claim is made here for more than four dispersed
errors or a growing proportion of dispersed errors.

### Checking the signs

`limits()` in [localization.py](localization.py) uses rational interval
arithmetic. The decimal centers only propose boxes. Substitution verifies
that the risk polynomial brackets the target at both endpoints despite
uncertainty in the previous roots. It also checks the derivative and every
rounded cost. Above each $x_e$ the next excess is already polynomial
because $x_{e+1}<x_e$. Integrating that polynomial expression for $D_e$
with zero constant of integration at $x_e$ propagates the proof backwards.
The code checks the shifted signs and endpoint integral in the exceptional
case. Floating point is used only for display.

## Replay and execution

```
python -I -B localization.py
python -I -B test_localization.py
python -I -B localization.py --rebuild
python -I -B localization.py --data PATH_TO_LOCAL_SOURCE_DIRECTORY
python -I -B localization.py --new 384 19 OUTPUT_FILE
```

The first command verifies all witnesses and the asymptotic proof checks.
Tests exhaust every small-table placement in a toy example, including
false nominations, and compare the rank formula against enumeration.
Rebuilding reruns optimization. The optional data check links the aggregate
counts to the frozen releases. The final example writes a new witness list
to a fresh file.

For a fixed lottery use `localization.audit(row,tail,nominees,holes,check)`.
Supply disjoint ID lists and a frozen witness row with matching sizes and
allowance. The callback must read, correct and report whether the original
was wrong. The function returns the number of reads. Only release after a
completed audit. As with the simpler rule, any extra reads used to build
the nominations must be charged in applications. Choosing a witness from
the true error count after inspecting the table would defeat the cost
comparison.
