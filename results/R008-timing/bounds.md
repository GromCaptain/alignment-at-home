# Finite bounds for the completion signal

[Question and contract](README.md) · [Rational replay](check.py)

The objective is expected reads **on the all-correct table**. The rule
may target this scenario but cannot assume it for safety. Write $n$ for
the fixed release size, $B$ for the read budget and $d=n-B\ge4$.
Use $C(a,b)=\binom ab$, zero unless $0\le b\le a$.

## Benchmark before conditioning

Without a signal let $U$ be the number left unread on the clean table.
Flip four references uniformly. If all four land on unread items the
audit follows the same history and fails. Thus

$$
20\,\mathbb E C(U,4)\le C(n,4).
$$

The first differences $C(u,3)$ are strictly increasing from $u=3$
onwards. We may always finish by $n-3$, since doing so after reaching
that many reads preserves lateness and guarantees success. Hence $U\ge3$.
To maximize its mean, mix the two adjacent integers at which the
interpolated fourth binomial coefficient reaches the bound. Equality
forces this law, allowing a single atom at a knot. Choose a uniform
permutation, read until the chosen number remains, and on any hit
continue to $n-3$. Missing every error when there are at least four
is no likelier than missing a specific four. This attains the bound.

At $n=384$ the unread atoms are 182 and 183. The price is
201.626177524... reads. This is the clean instance of the
[earlier fixed-release bound](../R008-transfer/optimum.md#fixed-release).

## Compressing adaptive audits

For lower bounds average over tables with $m$ uniformly located errors
for each $m$. Average the **joint** inequalities, retaining the probability
of the light. The clean objective is unchanged. For fixed coins even an
adaptive selection of new identities reveals a uniform binary string with
$m$ ones. This follows by conditioning on each exposed prefix. Complete
the order arbitrarily after stopping. Each string has weight $1/C(n,m)$.

On an all-zero string let $v_u$ be the probability of stopping with
$u$ unread. If the run detects a mistake before that planned stop, we
may extend every quick run to $B$ and every late run to $n-3$. The
original decision can be simulated along the way. This keeps the light
law, can only remove failures and costs nothing on the clean table.
Do **not** extend a run that ended before seeing any mistake.

A quick no-hit stop leaves $u\ge d$ unread. Among prefixes of length
$B$ with $e$ ones, $C(u-d,e)$ would already have stopped without a hit
on that plan. Let $y_e$ count the remaining prefixes that stop quick
after a hit, averaged over the coins. Thus for $1\le e\le B$,

$$
0\le y_e\le R_e=C(B,e)-\sum_{u\ge d}v_u C(u-d,e).
$$

All-zero prefixes cannot add a quick stop beyond the no-hit plan.
For $m\ge4$ put

$$
A_m=\sum_{u\ge d}v_u C(u,m),\qquad G_m=\sum_{u<d}v_u C(u,m).
$$

The quick count $Q_m$, quick failure count $F_m$ and late count $L_m$
are

$$
Q_m=A_m+\sum_e C(d,m-e)y_e,\qquad
F_m=A_m+\sum_{e\le m-4} C(d,m-e)y_e,\qquad
L_m=C(n,m)-Q_m.
$$

Late failures number $G_m$. The constraints are

$$
20(F_m+\rho G_m)\le Q_m+\rho L_m,\qquad 20G_m\le L_m.
$$

Totals below four cannot fail. Maximize $\sum u v_u$ under these linear
constraints and the room limits, with $v$ a probability law on $3,\ldots,n$.

**Attainment.** Draw $u$ from $v$ and a fresh uniform permutation.
Follow the no-hit plan. After a hit by $B$ before or at the planned end,
read through $B$. With $e$ hits there, finish quick with probability
$y_e/R_e$, taking zero if the denominator vanishes. Otherwise continue
to $n-3$. A first hit after $B$ also goes to $n-3$. The counts now hold
on each fixed placement. This proves sharpness of the program even if
the original audit exploited identities or order. The extension can
be expensive on other tables.

## A narrow interval at 280

For $n=384,B=280,\rho=1/D$ the light-on constraint becomes

$$
\sum_u a_{mu}v_u+\sum_e b_{me}y_e\le C(n,m)
$$

where $a_{mu}$ is $(19D+1)C(u,m)$ for $u\ge104$ and $20C(u,m)$ otherwise.
The coefficient $b_{me}$ is $C(104,m-e)$ times $19D+1$ for $m-e\ge4$
and times $1-D$ otherwise.

**Feasible witness.** For $D=10$ use unread counts 103 and 134. Set $y_e=0$ above
17. Solve for the two masses and 17 counts by unit mass and equality
of the light-on constraints for $m=4,\ldots,21$. The replay checks every
room bound and both signal values for all 385 totals. The mass at 134
is about 0.573284. Clean runs use 250 or 281 reads.

**Lower certificate.** Give the same 18 light-on constraints nonnegative
weights $z_m$, the room bounds at $e=18,\ldots,21$ nonnegative weights
$w_e$, and unit mass an unrestricted weight $\lambda$. Set unlisted
weights to zero. Check

$$
\lambda+\sum_m z_m a_{mu}+\sum_e w_e C(u-d,e)\ge u,\qquad
\sum_m z_m b_{me}+w_e\ge0
$$

for every unread count and hit count respectively. Weighting and adding
the constraints bounds mean unread by
$\lambda+\sum_m z_m C(n,m)+\sum_e w_e C(B,e)$.
The replay obtains weights by equality for $u=103,134$ and $1\le e\le21$,
then verifies signs and all columns. Subtracting from 384 gives the lower
read bound 263.228202225... against 263.228208423... from the feasible
witness. Search suggested the supports. These inequalities suffice without
trusting an optimizer or assuming either support optimal.

For $D=100,1000$ use unread counts 103 and 136 and the same index
ranges for the other variables. The feasible mass at 136 is respectively
about 0.055067 and 0.005520. The corresponding bounds are in the
[joint observation table](README.md#when-two-recipients-pool-evidence).
To test the original $D=10$ witness under two lights, maximize
$(100F_m+G_m)/(100Q_m+L_m)$ directly over totals. The largest value
occurs at 21. This reuses the first policy without refitting it.

## When can the benchmark still be reached?

For $202\le B\le380$ reaching the benchmark forces the clean law above.
All clean stops are quick and $A_4=C(n,4)/20$. Hence $F_4$ already spends
the entire unconditional allowance. For any informative light
$\rho<1$ the first constraint forces $Q_4=C(n,4)$. Every prefix at $B$
with at most four hits can occur with exactly four errors. Thus
$y_e=R_e$ for $1\le e\le4$.

At $B=309$ this alone forces $F_8/C(n,8)\ge0.05156391$.
The bound also applies at every earlier budget down to 202. On a
padded permutation, all paths with at most four hits by 309 had at
most four by that earlier budget. Each must already finish quick,
leaving at least four errors on the eight-error table. Include also
every no-hit stop from the forced clean law, counting the overlap just
once as in $F_8$. This argument uses the quick decision by the earlier
budget, which depends only on that prefix and the coins.

At 310 take $y_e=R_e$ through four and zero thereafter. Both tests
pass at $\rho=.99$. At 360 take all through five instead. Both pass
at $\rho=.1$. These are witnesses, with no assertion that each noise
rate is minimal. The [last deadline](limit.md) allows a sharper test.

## Checks and limits

Run `python -I -S -B check.py`. The script constructs the witnesses
from the constants here and verifies the bounds with integers and
fractions. Only display uses floats. A separate enumeration checks the
counting formulas on all 4,096 length-12 strings with both early and late
plans and randomized stops. The first implementation incorrectly counted
no-hit stops below four total errors as failures. The enumeration caught
this and passed after the fix. That small check tests the counting
formulas. For the rank example the script enumerates all $2^{19}$ hit
patterns twice, once for each sample size, with binomial weights for the
other 365 positions. It checks the equivalence of finishing quickly and
failing on that table. All checks are by the author.
