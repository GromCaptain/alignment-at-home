# How little noise can preserve the full saving?

[Finite program and notation](bounds.md) · [Integer checks](check.py)

Set $B=n-4$. The light distinguishes runs saving at least one read
against certain protection from longer runs, except that it also lights
on a fraction $\rho$ of the latter. How small can $\rho$ be before we
lose the **exact** unconditional optimum on the clean table?

| Fixed release size | Feasible $\rho$ | Infeasible $\rho$ | First negative bound $e$ in descending order |
| ---: | ---: | ---: | ---: |
| 64 | $10^{-7}$ | $10^{-8}$ | 10 |
| 80 | $10^{-10}$ | $10^{-11}$ | 18 |
| 384 | $10^{-54}$ | $10^{-55}$ | 82 |

A negative result concerns exact equality. It need not imply a large
increase in cost. The table uses the same three-error allowance throughout.

## A finite test

Use the forced clean law $v$ from [the benchmark](bounds.md#benchmark-before-conditioning),
with both possible unread counts at least four. After a hit all late
runs can be made safe. Put $y_0=0$ and use zero beyond $B$. For
$\rho=1/D$, set $m=e+4$. The light-on constraint becomes

$$
y_e\le
\frac{C(n,m)+(D-1)\sum_{j=0}^3 C(4,j)y_{m-j}}{19D+1}-A_m.
$$

Go down from $e=B$ to zero taking the smaller of this and $R_e$
(with $R_0=0$). All later-index coefficients are nonnegative, so each
choice is the largest possible given the constraints already visited.
A negative bound rules out every plan. Otherwise the choices give a
witness. The code keeps the last four counts on a common integer scale,
multiplying that scale by $19D+1$ at every step. Larger $\rho$ only
helps these plans.

## Leading term

Write $\alpha=1/20$, $q=\alpha^{1/4}$, and

$$
E_n=\sum_u v_u(1-q)^{n-u}.
$$

The minimum feasible $\rho$ is **$(19+o(1))E_n$** as $n$ grows.
In particular its log divided by $n$ tends to $(1-q)\log(1-q)$,
about $-0.33753$ with natural logs. Indeed the adjacent clean atoms
satisfy $u=qn+O(1)$ by the product formula for $C(u,4)/C(n,4)$.
Keeping the mixture in $E_n$ retains the rounding effect.

**Lower bound.** Mix the required joint inequalities over independent
error bits of probability $q$. This is a proof device. The audit must
still protect every fixed table. After any quick observation history,
at least four unread bits remain independent, so failure has probability
at least $q^4=\alpha$. On clean no-hit stops, of total probability $E_n$,
the unread count grows linearly and this probability tends to one.
Thus $\Pr(F,Q)-\alpha\Pr(Q)\ge(1-\alpha-o(1))E_n$.
The light-on condition bounds this excess by $\alpha\rho$.

**Matching construction.** The details below check that the mixture bound
can be approached without sacrificing any single total. Fix $\epsilon>0$
and set $\rho=(19+\epsilon)E_n$. It suffices to show feasibility for large
$n$. Write $g_m$ for the binomial mass at $m$ with parameters $n,q$.
Multiply counts at total $m$ by $q^m(1-q)^{n-m}$. In these units write

$$
b_m=A_m q^m(1-q)^{n-m},\qquad
t_e=y_e q^e(1-q)^{B-e},\qquad h_e=R_e q^e(1-q)^{B-e}.
$$

Here $b_m$ is a mixture of binomial masses with sizes $u$ and weights
$v_u(1-q)^{n-u}$ summing to $E_n$. A completed quick prefix of length
$B$ fails precisely when the final four positions are all errors.
Define

$$
k_s=\frac{C(4,s)(1-q)^s q^{4-s}}{1-\alpha}\quad (1\le s\le4),\qquad
\delta=\frac{\rho}{1-\alpha+\alpha\rho}.
$$

The $k_s$ sum to one. In these units the recursion is

$$
t_e\le (1-\delta)\sum_{s=1}^4 k_s t_{e+s}
          +\delta g_{e+4}-b_{e+4}/\alpha,\qquad 0\le t_e\le h_e.
$$

First solve the displayed upper inequality at equality **without** the
room cap. Use zero above $B$ and call the result $T_e$. We will show that
$t_e=\min(h_e,T_e)$ works.

### Size of the uncapped solution

Let $r_j$ be the probability that a walk starting at zero with independent
positive steps of law $k$ ever hits $j$, discounting by $1-\delta$ at
each step. Then $0\le r_j\le1$ and unrolling gives

$$
T_e=\sum_{i=e}^B r_{i-e}(\delta g_{i+4}-b_{i+4}/\alpha).
$$

For $j\le n$ removing the discount changes $r_j$ by at most $n\delta=o(1)$.
Undiscounted hitting probabilities tend to $1/\mu$ with
$\mu=\sum s k_s$. Their generating function is
$1/(1-\sum k_s z^s)$. The only pole in the closed unit disk is the
simple pole at one since all four weights are positive. Subtracting
$1/(\mu(1-z))$ leaves a rational function with exponentially decaying
coefficients.

Uniformly for $0\le e\le .46n$, the sum against $g$ is $1/\mu+o(1)$
since its mass concentrates near $qn>.46n$. The sum against $b$ is at
most $(1/\mu+o(1))E_n$. To see this, discard at most $n^{1/4}$ initial
terms at a cost $O(n^{-1/4})E_n$ using the $O(n^{-1/2})$ maximum
binomial mass from Stirling's formula. On the rest the hitting
probabilities converge uniformly. Since
$\delta/E_n\to (19+\epsilon)/(1-\alpha)>1/\alpha$,
we obtain $c E_n\le T_e\le\delta$ there for some $c>0$.
Above $.46n$ each summand is nonnegative for large $n$, since

$$
b_m/g_m=A_m/C(n,m)\le(q+O(1/n))^m=o(E_n)
$$

for $m>.46n$ (use $.46\log q< (1-q)\log(1-q)$).
We also have $T_e\le\delta\sum_{m\ge e+4} g_m$ everywhere.

### Checking the room cap

For $e\ge .04n$, $h_e$ equals the binomial mass for $B,q$ at $e$
times $1-o(1)$ uniformly, since the removed fraction is at most
$(\max_u(u-4)/B)^e$. For $.12n\le e\le qn$ that mass dominates
$\delta$. For clarity the binary divergence
$D(x\|q)=x\log(x/q)+(1-x)\log((1-x)/(1-q))$ has values about
$0.2864$ at $.12$ and $0.4767$ at $.04$. Stirling's formula gives
log mass $-B D(e/B\|q)+O(\log n)$, and the mass increases up to
its mode. Above $qn$ use the decreasing tail of $g$ and
$C(B,e)/(\alpha C(n,e+4))$ bounded below by a positive constant.
Thus $T_e\le h_e$ for all $e\ge .12n$.

Below $.04n$ the cap binds throughout, including the next four
indices, since the masses there are $o(E_n)$. When $t_e$ and all
four successors equal their caps, every path at total $m=e+4$
finishes quick. At four errors failure is exactly $\alpha$.
At $m\ge5$ failure is at most the no-hit probability plus the chance
that the last four positions are all errors. This is bounded by
$(q+o(1))^5+(.04+o(1))^4<\alpha$.

It remains to check $.04n\le e<.12n$. If no successor is capped,
reducing the current term is harmless. Otherwise take a capped
successor $e+s$. Here $h_{e+s}/h_e\ge6^s$ for large $n$ by the
binomial ratios, and $\min_{1\le s\le4} k_s6^s>1.4$.
Also $b_{e+4}=o(h_e)$ by the same no-hit fraction bound and
the bounded ratio $g_{e+4}/h_e$. That one successor alone supplies
more than $h_e$ even after discount and subtraction. This completes
the construction at every index, including $t_0=0$.

The asymptotic proof is a written argument. The finite replay checks
the three brackets above and does not establish convergence.
