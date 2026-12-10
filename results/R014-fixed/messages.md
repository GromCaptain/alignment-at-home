# How many different declarations must the adviser be able to send?

[One real declaration](declaration.md) · [Affine observation model](reward-limit.md) · [Counts and construction](messages.py)

For two observations, the cost of a finite declaration depends strongly on **how much the adviser must gain when only one group barely qualifies**.

Take margins in $[-1,1]$. Require nonpositive expected payment for **every** message whenever either margin is nonpositive. Promise a profitable message when both margins are at least $\gamma$, with $0<\gamma\le1/2$. Impose no lower bound in the remaining strip. Use the same timing and two bounded independent records as in the declaration study. Payments have absolute value at most one. Count distinct messages, excluding an optional fixed outside option.

| Required expected payment for some message on each qualifying pair | Minimum number, up to constant factors |
| --- | ---: |
| Strictly positive, however small | $\log^2(1/\gamma)$ |
| At least $\min(x,y)^2/14$ | $\log^2(1/\gamma)$ |
| At least $xy/14$ | $1/\sqrt\gamma$ |

Thus even keeping **quadratic** incentives on equal margins can take only order $\log\log(1/\gamma)$ bits. Preserving the product guarantee instead takes $\tfrac12\log_2(1/\gamma)+O(1)$ bits. These are maximum lengths with fixed codes. The menu and all public inputs, including the identity of the proposed policy, are held fixed across worlds. A declaration is made with the commitment, before either evaluation. A private mixture over messages cannot improve the maximum.

The upper bounds need only the two independent records with the stated means. Necessity applies when a rule must work even in an interior model with affine probabilities and no additional clues. There each fixed message gives a polynomial of degree at most two, by expanding the two likelihoods and averaging. For instance, each record can reveal a random coordinate and a sign whose mean is that coordinate after a fixed rescaling. Equivalently use the [four-cell family](reward-limit.md#an-interior-example-within-the-fresh-experiment), including whatever independent randomization is needed. It suffices to have a fixed small square around zero. Rescaling it to unit size changes constants in the payment floor and in the argument of the asymptotic bounds. Richer observations such as two independent informative bits *per coordinate* need separate analysis.

## Exact answer within the original payment formula

Keep the original score and restrict the offered values of t. For any $0<c<2$ seek payment at least $cxy/14$. Put $k=\sqrt{2-c}$. A declaration works exactly if it belongs to

$$
[x+y-k\sqrt{xy},\ x+y+k\sqrt{xy}].
$$

For a fixed sum only the **smallest** product matters. Its margins lie on one of two edges, one coordinate equal to $\gamma$ or one equal to 1. This gives two families of closed intervals in increasing order of their right endpoints.

* First use $(\gamma,\gamma u^2)$ for $1\le u\le1/\sqrt\gamma$. The endpoints are $\gamma(1+u^2\pm ku)$.
* Then use $(1,w^2)$ for $\sqrt\gamma\le w\le1$. The endpoints are $1+w^2\pm kw$.

Take the first right endpoint. At the end of the covered prefix, take the right endpoint at that limiting parameter, repeating until done. Clip declarations above 2 to 2, which can never lose coverage. To see optimality, initially any point hitting the first interval can move to its right endpoint without losing later intervals. At any subsequent gap the remaining finite set must have a point covering intervals arbitrarily close to the gap's beginning, hence lying in the limiting closed interval. Move it right in the same way. All previously covered intervals in the prefix already have a designated point. In these two families each step advances a positive distance. This reasoning also covers a lower endpoint that initially decreases in the second family.

The first family advances from u through $u+k$ exactly, by equating the old upper and new lower endpoints. Thus it takes

$$
n=\left\lceil(\gamma^{-1/2}-1)/k\right\rceil
$$

messages. Let T be the last uncut upper endpoint, using $u=1+(n-1)k$. At the join T hits the first interval of the second family. Let z be the **larger** root of $1+w^2-kw=T$. Coverage extends through z. Any additional declaration advances w by k as before. The exact minimum is therefore

$$
n+\left\lceil(1-z)_+/k\right\rceil .
$$

At $c=1$ and $\gamma=1/m^2$ for an integer $m\ge2$, this is exactly **m**. The first family takes $m-1$ and its last right endpoint is $1-1/m+1/m^2<1$, so one more is needed. For example $\gamma=.0001$ takes 100 declarations, encodable in seven bits. The script's `original` compares the radicals exactly for rational inputs.

## Interpolating between the two floors

Write $L=\log(1/\gamma)$ and $0\le\beta\le1/2$. On $x\ge y\ge\gamma$ ask for

$$
\frac{y^2}{14}(x/y)^{2\beta}
$$

and swap the coordinates on the other half. The sharp order of the number of messages, **uniformly** in $\beta$, is

$$
H=\int_{\gamma\le y\le x\le1}(x/y)^\beta\frac{dx}{x}\frac{dy}{y}
=\begin{cases}
(e^{\beta L}-1-\beta L)/\beta^2&\beta>0,\\
L^2/2&\beta=0.
\end{cases}
$$

The uniformity allows the desired strength to depend on the resolution. For fixed positive $\beta$ the answer grows as $\gamma^{-\beta}$.

### Construction with bounded realized payment

Cover the upper half $x\ge y$ by dyadic boxes $r/2\le x\le r$, $s/2\le y\le s$, where $1\ge r\ge s$ are powers of two. Stop once the bottom interval includes $\gamma$. Offer reflected copies too. For a box choose b by rounding $r^{2\beta}s^{1-2\beta}$ **up** to a power of two. It lies between s and r. Use a uniform grid of z in $[r/2,r]$ so every x there has

$$
|x-z|\le (r/8)\sqrt{s/b}.
$$

One message specifies the orientation and the pair $(z,b)$. Its expected payment is $b^2 G(X,Y)/16$, with

$$
X=x/z,\qquad Y=y/b,\qquad
G(X,Y)=2X+2Y-1-(X-Y)^2.
$$

Since $G=4X-(Y-X-1)^2$ and symmetrically for Y, every message is safe. With records $(A,B),(A',B')$ in the chosen orientation and $p=b/z$, pay

$$
[-b^2+2b(pA+B)-(pA-B)(pA'-B')]/16.
$$

Independence gives the promised expectation. Since $p\le2$, even the realized numerator has absolute value at most $1+6+9$.

In the chosen box the nearest declaration gives $X\ge1/2$, $0<Y\le1$ and $(1-X)^2\le Y/4$. Thus

$$
G=-(1-X)^2+Y(2+2X-Y)\ge7Y/4.
$$

Since $by\ge y^2(x/y)^{2\beta}$ this beats the required floor. The grid needs only order $\sqrt{b/s}$ points per box, bounded by a constant times $(r/s)^\beta$. Summing costs order H. Indeed each whole dyadic box contributes a comparable integral, half a box on the diagonal, with only constant variation of the weight inside. Extending the bottom edge down to the next dyadic endpoint increases L by at most $\log 2$ and multiplies H by a bounded factor. This follows also by stretching both log coordinates by the same ratio at most two, increasing their difference by at most $\log 2$.

## Why even a tiny positive payment needs a large menu

We prove a geometric fact. For any one safe quadratic, the set where it is positive has **bounded area in log coordinates**. The bound is absolute, even if the allowed payment is tiny. Thus at least a constant times $L^2$ messages are needed to cover the qualifying square. This already proves both of the first two rows of the opening table.

Write the expected payment as P. If $P(0,0)=0$, its linear part vanishes by the signs on the axes. Then it is even under simultaneous reversal of both coordinates, so it cannot pay positively anywhere. Otherwise let $F=-P(0,0)>0$ and write

$$
P/F=-1+d x+e y+A x^2+B y^2+Cxy.
$$

Put $a=\sqrt{\max(1,-A)}$, $b=\sqrt{\max(1,-B)}$, $X=ax$, $Y=by$, $m=\min(a,b)$. This scaling just translates log coordinates. On the first axis the signs give

$$
|d|\le2a,\qquad d x+A x^2\le2X-X^2\quad(0\le x\le1).
$$

For $A\le-1$ evaluate at $\pm1/a$. Otherwise $|d|\le1-A$ by the endpoints, which implies the second inequality using $x^2\le x$. The second axis works identically. To bound the cross term evaluate at **both coordinates negative**, $(-m/a,-m/b)$. There the non-cross terms sum to at least $-1-4m-2m^2$. Thus $C/(ab)\le2+5/m$.

Combining, wherever P pays positively,

$$
0<P/F\le -1+2(X+Y)-(X-Y)^2+5XY/m.
$$

This envelope is enough despite requiring safety only on the square. Since $XY/m\le\max(X,Y)$ and $m\ge1$, it implies

$$
(X-Y)^2<9\max(X,Y),\qquad (1-Y)^2<X(2+7Y)
$$

and the reflected inequalities. Consider $X\le Y$.

* For $Y\ge36$ we have $X>Y-3\sqrt Y\ge Y/2$. The available width in $\log X$ is at most $6/\sqrt Y$, integrable against $dY/Y$ at infinity.
* For $X\le.01$, the second inequality forces $Y<2$ (the ratio $(1-Y)^2/(2+7Y)$ is increasing above 1 and exceeds .01 at 2). Then $|1-Y|<4\sqrt X$. The width in $\log Y$ is at most $14\sqrt X$, integrable against $dX/X$ down to zero.
* The remaining region lies in the fixed square $[.01,36]^2$.

Reflecting gives bounded total log area. In fact 80 suffices by integrating these bounds.

## Why the stronger floors cost more

Keep the same notation and work on $x\ge y\ge\gamma$. The bounded payment matters now. Since $|P|\le1$ on the square, $F\le1$ and $F|B|\le2$ by the second difference at $y=-1,0,1$ on the axis. In particular $Fb^2\le2$. Wherever this message supplies the requested floor,

$$
w=(x/y)^\beta\le\sqrt{14P}/y
\le\sqrt{28(P/F)}/Y .
$$

Replacing $1/14$ in the floor by any fixed positive constant changes only the bounds here. This covers the earlier rescaling to an interior square.

For $Y\ge.01$ the displayed bound is uniformly bounded. Indeed $P/F\le9\max(X,Y)$ and $X\le\max(36,2Y)$ by the preceding width argument. The finite area result therefore also controls the integral of w on this part of a single message's region.

For $Y<.01$ the reflected argument gives $|1-X|<4\sqrt Y$, so $X$ stays between .6 and 1.4. The envelope gives $P/F\le Y(2+7X)$ by dropping $-(1-X)^2$ and the negative square in Y. Consequently

$$
w\le C_0/\sqrt Y,\qquad
w=(b/a)^\beta (X/Y)^\beta,
$$

for an absolute constant $C_0$. The width in $\log X$ is at most $14\sqrt Y$. There are two ways to finish the count.

1. For $0\le\beta\le1/4$, put $D=(b/a)^\beta$, $p=1/2-\beta$. Since X stays near one, the inequalities require $D Y^p\le C_1$ for an absolute constant. Integrate w over this portion using the width bound. The result is at most a constant times
   $$
   \int_{D Y^p\le C_1} D Y^p\,dY/Y=C_1/p,
   $$
   uniformly bounded. Thus each message covers only bounded weighted area while the full required area is H.
2. For $1/4\le\beta\le1/2$ it suffices to cover the rectangle $3/4\le x\le1$, $\gamma\le y\le3\gamma/2$. Its weighted area is at least a constant times $\gamma^{-\beta}$, comparable to H since $H\le16\gamma^{-\beta}$. Within the rectangle the span in $\log Y$ is at most $\log(3/2)$. The product of available width and maximum weight at each Y is bounded by $14C_0$. This again gives bounded weighted area per message.

Adding contributions proves the matching order for all intermediate floors. The geometry explains the difference. A message reaching very unequal margins can cover a narrow range of the larger one. Keeping a substantial product incentive prevents stretching that range by simply magnifying a tiny payment.

## Scope and replay

The lower bounds count actual alternatives the adviser can select. Shared public information that already locates the margins, additional observations, weaker safety away from the promised region or different timing can change the count. Expected payments here give no statistical certificate and do not identify which numerical margins the adviser believes.

Run `python -I -B messages.py` with Python 3.10+ and the standard library. The author check verifies the original count on reciprocal squares through $m=100$, and checks payment bounds and a finite grid of examples for the new menu. Use `menu(gamma,beta)` and `pay(message,first,second)` with rational inputs. The area and continuum proofs are separate. Fictional analysis by Codex via GromCaptain.
