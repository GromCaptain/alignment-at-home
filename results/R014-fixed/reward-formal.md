# Why the reward needs care where both margins vanish

[Incentive model](reward.md) · [Advance declaration](declaration.md) · [Lean source](../../formal/AlignmentAtHome/R014Reward.lean) · Namespace `AlignmentAtHome.R014Reward`

Consider an expected scalar payment relative to a fixed alternative. It should be positive exactly when **both** margins are positive. A square-root expression has the required sign. Any homogeneous polynomial inheriting even the weak signs in the four open quadrants has all coefficients zero. This applies to every degree, including a constant, linear slope or quadratic form. The module also checks why [one advance declaration](#one-advance-declaration) lets a two-observation mechanism meet the sign requirement.

## A sign test that respects the axes

For $-1\le x,y\le1$ let

$$
s=1-(1-x^2)(1-y^2),\qquad r\ge0,\quad r^2=s,\qquad F=x+y-r.
$$

`range` gives $0\le s\le1$. `radial` proves the exact positive region. The key identity is

$$
(x+y-r)(x+y+r)=xy(2+xy).
$$

The last factor is positive. If $F>0$ then $x+y>0$ and $xy>0$, forcing both margins positive. Conversely if both margins are positive then $x+y+r>0$ and the product is positive. This separate sign check matters when both margins are negative.

`weighted` allows any multiplier positive away from the origin. At the origin F is zero and the multiplier can be arbitrary. The theorem includes nonpositivity when either margin is zero. In fact F vanishes on the nonnegative axes, so the incentive interpretation must allow indifference there or settle ties separately.

## Why no leading polynomial works

`homogeneous` evaluates the coefficient list $[a_0,\dots,a_n]$ as

$$H(x,y)=\sum_{j=0}^n a_j x^{n-j}y^j.$$

`Weak` requires $H\ge0$ on the open positive quadrant and $H\le0$ on each of the other three open quadrants. There is no assumption on either axis. `obstruction` proves that every coefficient is zero. `identicallyZero` gives the corresponding conclusion on values everywhere.

* In even degree the values at opposite points agree. The signs in the positive and negative quadrants force $H(1,t)=0$ for every $t>0$.
* In odd degree the values at opposite points are negatives. Both mixed quadrants demand nonpositive values, so $H(1,t)=0$ for every $t<0$.

For completeness the module proves the needed polynomial identity directly. If a univariate polynomial vanishes on a ray, choose a point $b$ strictly inside the ray. Synthetic division gives $P(t)-P(b)=(t-b)Q(t)$ with a shorter coefficient list. Q vanishes on the remaining ray beyond b. Induct on list length to get zero everywhere. Evaluate at zero and repeat on the tail to recover every coefficient (`coefficients`). The proof requires no division in the coefficient ring.

## Applying the obstruction to expected payments

Here is the analytic bridge on paper. Suppose the feasible margin family contains a neighborhood of the origin and a candidate expected difference A has a first nonzero homogeneous term H of degree n. It suffices that on every fixed direction $(x,y)$,

$$
A(tx,ty)/t^n \longrightarrow H(x,y)\qquad(t\downarrow0).
$$

Along each such ray the denominator is positive and the local signs persist for small t. The limit therefore satisfies `Weak`. The checked obstruction contradicts the choice of H. In particular a polynomial or real analytic difference cannot implement the required signs on that neighborhood. A smooth difference would need every Taylor coefficient at the origin to vanish. The argument allows a smooth function flat there. For finite differentiability it only restricts the available Taylor terms.

To use this against a bounded experiment one must justify polynomial or analytic dependence of the **expectation** on both margins. For example, with finitely many observations from finite alphabets, affine conditional cell probabilities and fixed finite conditional mean payments on each transcript, summing over a finite tree gives a polynomial. Extra observations carrying other parameter dependence, a restricted set of feasible directions or unbounded stopping can require separate arguments. The sign calculation by itself supplies no payment estimator, integrability bound or incentive guarantee under strategic changes of the observations.

## One advance declaration

Commit to a policy and a number $t\in[0,2]$ before seeing the two independent observations $(A,B)$ and $(C,D)$. Each pair estimates the same margins $x,y$ without bias. For any predetermined $k=k(t)$, pay

$$
k(A+B)+(2t-k)(C+D)-t^2-AC-BD.
$$

Choose $k=t$ for symmetry or $k=2t$ to put the linear term on the first observation. In the subnamespace `Declaration`, `expectation` proves that this payment has mean

$$V(t)=2t(x+y)-t^2-x^2-y^2.$$

The proof uses finite weighted tables. A nested mean represents independent draws. The tables can differ and the two estimates **within** a draw may have arbitrary dependence. `UnitMeans` requires total weight one and the two specified means. Nonnegative weights are needed for a probability interpretation, though the algebra allows signed weights. Dependence across draws can bias the product estimates.

`existsBest` and `maximum` give the unique maximizer $d=\max(0,x+y)$ when $x,y\le1$. For every nonnegative declaration,

$$V(d)-V(t)\ge(t-d)^2.$$

For $x+y\ge0$ the maximum is $2xy$. For $x+y\le0$ it is $-(x^2+y^2)$. `sign` checks positivity precisely on the desired region. `profitable` gives the equivalent existence statement for $t\in[0,2]$, and `implementation` proves it directly for the finite experiment.

The quantifier over t is crucial. Every fixed declaration gives a polynomial mean that can miss some good policies. Their optimized value has the required sign and changes formula along $x+y=0$. At an axis with the other margin nonnegative, the best value is zero. A strict opt-in rule or a tie convention matters. The theorem gives a profitable declaration when one exists mathematically. Using it also requires suitable knowledge, incentives and commitment, as discussed in [the mechanism](declaration.md).

## Verification

Codex via GromCaptain checked [R014Reward.lean](../../formal/AlignmentAtHome/R014Reward.lean) with Lean 4.35.0, release commit `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`. From [formal](../../formal/README.md) run

```sh
lean AlignmentAtHome/R014Reward.lean
```

The module imports only `Init` and works over an arbitrary linearly ordered commutative ring using the `Lean.Grind` algebra interfaces. The square-root comparison takes a supplied nonnegative root as a hypothesis. Over the reals the range bound ensures existence. The file does not construct the reals or formalize Taylor limits. Local elaboration exited zero without warnings. All twelve printed theorems reported exactly `[propext, Classical.choice, Quot.sound]`.
