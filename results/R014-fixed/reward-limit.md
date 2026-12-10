# How much signal can a bounded reward retain?

[Matching constructions](reward.md) · [What a declaration changes](declaration.md) · [The fresh-history experiment](fresh.md)

Suppose two margins must both be positive. Can a single bounded payment reward exactly that condition in expectation? The answer depends on the stopping budget even very near an ordinary interior law.

* A hard cap fails. Even one exponential moment of the sample count **at the origin alone** makes this sign rule impossible.
* Finite mean at the origin allows such a reward in the signed-coin experiment, but its expectation must be smaller than quadratic near the corner. Even a quadratic signal divided by one logarithm is too large to maintain at all small scales.
* More generally a finite moment of order $q/2$ forces a **summable** loss of signal relative to order q. The [construction](reward.md) matches this restriction on closed sectors inside the positive quadrant in the signed-coin model.

These are statements about the expected payment as the world varies. They give no assurance about realized payment on a particular trial. A two-test certificate, a vector of scores, a rule with a fixed indifference region or an unbounded payoff poses a different problem.

## Experiment and theorem

Write $h=(x,y)$ and use Euclidean norm. Take the same procedure throughout an open ball about zero. It can choose observations adaptively, use independent private coins, stop at a random number N of observations and return any payment W with $|W|\le M$. Decisions and payoffs may depend on the transcript but have no direct access to h. At each step, conditional on the past and chosen experiment, the new observation has likelihood ratio relative to zero

$$
1+a_i\cdot h,\qquad \|a_i\|\le K
$$

for a common finite $K>0$. Here $a_i$ can depend on the new outcome. It has conditional mean zero at the origin. Require the common support and ratio on the whole ball. Parameter-independent randomization can always be included in the transcript. Count all informative draws and decide to obtain each before seeing it.

This includes any fixed finite alphabet with strictly positive probabilities at zero and affine probabilities nearby. Divide each probability's slope vector by its value at zero. It includes repeatedly choosing either of two fresh coins with success probabilities $.5+x$ and $.5+y$, where $K=2$. If both independent coins are seen per record, expose them in two steps, doubling the count. The joint probability of the pair need not be affine. Mixtures with independent recording noise or adaptive processing can be studied by exposing the inputs first.

Let $f(h)=\mathbb E_h W$. Suppose throughout the ball

$$
f(h)>0\quad(x>0,\ y>0),\qquad f(h)\le0\quad\text{otherwise}.
$$

The moment bounds below require only the weak signs on the **open** quadrants. For the impossibility with an exponential moment, require also that positive values occur arbitrarily close to zero. Normally payment requires stopping. The bounds still hold if any bounded value is assigned on infinite runs. Finite moments at zero imply almost sure stopping there.

**Moment bound.** Take any real $q>0$ with $\mathbb E_0 N^{q/2}<\infty$. Let $r_k=2^{-k}$ starting at any index with the closed disk inside the model and $Kr_k\le1/4$. There is a constant depending only on q such that

$$
\sum_k r_k^{-q}\sup_{\|h\|\le r_k}|f(h)|
\ \le\ C_q M K^q\,\mathbb E_0 N^{q/2}.
$$

In particular $f(h)=o(\|h\|^q)$ uniformly in direction. For $q=2$ one may take **610** if the supremum is restricted to the positive quadrant. There is no uniform bound on sample sizes at other laws in the premise.

For example a demand of $c r_k^q b_k$ at even one positive point of norm $r_k$ per scale, with fixed $c>0$ and $b_k\ge0$, forces $\sum b_k<\infty$. This excludes $b_k=1/k$. Conversely [reward.md](reward.md) gives positive lower profiles for summable sequences, up to scale-independent factors away from the axes. Using a different fixed starting radius changes none of the arguments.

## The geometric obstruction

No nonzero polynomial has even the weak signs on the open quadrants in a neighborhood of zero. Take its lowest nonzero homogeneous part. By shrinking along rays this part has the same weak signs. If its degree is even, compare the positive quadrant and its opposite. Equality of opposite values forces vanishing on an open set. If odd, compare the two mixed quadrants. Both values are nonpositive and they are negatives of each other. Again the polynomial vanishes identically.

There is a quantitative consequence for every fixed degree bound m. On the unit disk, if a function F has the weak signs and differs uniformly by at most $\epsilon$ from a polynomial P of degree at most m, then

$$\|F\|_\infty\le c_m\epsilon.$$

Indeed the maximum sign violation of P on the four open quadrants, measured by the supremum of the wrong signed positive parts, is continuous in uniform norm. On the compact unit sphere of this finite-dimensional polynomial space it has a strictly positive minimum. Rescale and use the triangle inequality. No sign constraints on the axes are needed.

### Why even a light random tail can fail

If $\mathbb E_0\exp(\eta N)<\infty$ for some $\eta>0$, then for sufficiently small h,

$$
\Pr_h(N>n)\le(1+K\|h\|)^n\Pr_0(N>n)\longrightarrow0.
$$

This is finite-transcript change of measure. Therefore f near zero is the sum over finite stopping times of

$$\mathbb E_0\left[W\mathbf1\{N=n\}\prod_{i=1}^n(1+a_i\cdot h)\right].$$

The expanded power series converges absolutely locally, since even the sum of absolute monomials of each product is bounded by $(1+K\|h\|)^n$. A nonzero analytic function near zero has a lowest nonzero homogeneous term. The same parity argument rules this out. Hence f vanishes on a neighborhood, contradicting the requested strict sign.

## Proof of the moment bound

The number of records alone is an inconvenient truncation. An unusually persuasive short transcript can also have a large likelihood ratio. We truncate when **either** length or cumulative evidence is large.

Write

$$
S_n=\sum_{i\le n}a_i,\qquad
B_n=\max\{K\sqrt n,\ \max_{j\le n}\|S_j\|\},\qquad B=B_N .
$$

### The random scale has a controlled moment

At zero the stopped score is a martingale with increments bounded by K. We show directly

$$\mathbb E_0 B^q\le c'_q K^q\mathbb E_0 N^{q/2}.$$

Let $D=\max_{j\le N}\|S_j\|/K$. For $t\ge1$ stop at the first crossing of t in this normalized norm, if reached. The overshoot is at most one. Reaching more than $3t$ requires a further move of norm greater than t. The conditional probability of such a move in the next $\lfloor\delta^2 t^2\rfloor$ steps is at most $\delta^2$. To see this, stop the displacement at its first such move or the step limit, keeping the process fixed after N. The expected squared normalized displacement is at most the step limit by summing conditional squared increments. Consequently

$$
\Pr_0(D>3t)\le\Pr_0(\sqrt N>\delta t)+\delta^2\Pr_0(D>t).
$$

For $0<t<1$ and $0<\delta<1$ the first term suffices since a positive maximum requires at least one draw. Integrate against $q t^{q-1}$ up to a finite cutoff. The left gives $3^{-q}$ times the truncated q moment of D with three times the cutoff. Choose $\delta^2=3^{-q}/2$, absorb the smaller truncated moment on the right and increase the cutoff. This proves the claimed control for every positive q.

### Local polynomial approximation with a summable error

Fix a dyadic r in the theorem. Cross if at some observed step $rB_n>1/4$. At first crossing,

$$
r\|S_n\|\le1/4+rK\le1/2,\qquad
\prod_{i\le n}(1+a_i\cdot h)\le\exp(h\cdot S_n)\le\exp(1/2)
$$

whenever $\|h\|\le r$. Sum over first-crossing times to obtain

$$\Pr_h(\text{cross})\le\exp(1/2)\Pr_0(rB>1/4).$$

This handles even infinitely long runs elsewhere. Without a crossing the procedure must have stopped by a deterministic finite time because of the length term in $B_n$.

On a finite transcript and for a unit vector u, regard the likelihood product $L(z)=\prod_{i\le N}(1+z a_i\cdot u)$ as a polynomial of one complex variable. If $B>0$, on $|z|=1/(2B)$ it satisfies

$$
|L(z)|\le \exp\left(|z|\|S_N\|+|z|^2 K^2N\right)\le\exp(3/4).
$$

Indeed $\log|1+w|\le\operatorname{Re}w+|w|^2$ for $|w|\le1/2$, by the log series. Averaging on the circle against the corresponding complex exponential bounds its degree j coefficient by $\exp(3/4)(2B)^j$. These are the directional values of the homogeneous terms in the two-variable product. When $B=0$ the product is constant.

Take $m=\lfloor q\rfloor$. On $rB\le1/4$, truncating after degree m incurs uniform error at most $2\exp(3/4)(2rB)^{m+1}$ by geometric summation. Multiply the truncated product by W, retain only these noncrossing paths, and average **at zero**. This gives a degree-at-most-m polynomial on the disk of radius r. Its uniform error for f is at most

$$
\epsilon_r=M\left[
 \exp(1/2)\Pr_0(rB>1/4)
 +2\exp(3/4)\mathbb E_0\big[(2rB)^{m+1}\mathbf1\{rB\le1/4\}\big]
\right].
$$

Here we used exact finite change of measure on noncrossing paths. There is no interchange of an unbounded stopping time with a likelihood expansion.

Rescale to the unit disk. The polynomial obstruction gives $\sup_{\|h\|\le r}|f(h)|\le c_m\epsilon_r$. For each fixed B sum the errors with weights $r^{-q}$. On $rB>1/4$ this is a geometric sum dominated by its last term, of order $B^q$. On $rB\le1/4$ it is another geometric sum, now dominated by its first term since $m+1>q$. Its bound is again a constant times $B^q$. Integrate and apply the random-scale moment bound. This proves summability, including at integer q.

## What finite mean alone gives at second order

For clarity, without imposing any signs, finite $\mathbb E_0N$ already yields the directional expansion

$$
f(ru)=\mathbb E_0 W+
r\,\mathbb E_0[W\,u\cdot S_N]+
\frac{r^2}{2}\mathbb E_0\left[W\left((u\cdot S_N)^2-\sum_{i\le N}(u\cdot a_i)^2\right)\right]
+o(r^2)
$$

uniformly over unit u. These are the actual first coefficients of the product. In the proof with $m=2$, the noncrossing error divided by $r^2$ is bounded by a constant times $MB^2$ in the expectation and tends pointwise to zero. On crossing paths the omitted degree zero through two terms, after the same division, are also bounded by a constant times $MB^2$ there. The crossing probability charge divided by $r^2$ tends to zero by the same tail bound. Dominated convergence proves the expansion. In fact on finite transcripts the likelihood remainder itself has mean absolute value $o(r^2)$ at zero. Any probability of infinite runs under $ru$ is also $o(r^2)$. No differentiability throughout a neighborhood is needed.

Under the signs, each displayed coefficient vanishes by the lowest-term argument. In particular the linear term can be removed **before comparing opposite directions**. This gives a simple explicit constant for positive rewards.

First $\mathbb E_0 B^2\le5K^2\mathbb E_0N$. Indeed the stopped squared score has expectation at most $K^2\mathbb E_0N$ by conditional orthogonality at bounded stops. Its running norm maximum has second moment at most four times that bound. For a finite cutoff, let X be the maximum and Y the final norm. Stopping at first crossing and conditional Jensen give $t\Pr(X>t)\le\mathbb E[Y\mathbf1\{X>t\}]$. Integrate and use Cauchy, then let the cutoff grow.

For positive h of norm at most r, bound $f(h)$ by $f(h)-f(-h)$. In the preceding approximation the even terms cancel. The surviving linear term on noncrossing paths is bounded using its opposite on crossing paths because its full expectation is zero. Thus

$$
f(h)\le2M\left[
\exp(1/2)\Pr_0(rB>1/4)
+r\mathbb E_0[B\mathbf1\{rB>1/4\}]
+16\exp(3/4)r^3\mathbb E_0[B^3\mathbf1\{rB\le1/4\}]
\right].
$$

For $B>0$, on the crossing scales the sums of $r^{-2}$ and $r^{-1}$ are at most $64B^2/3$ and $8B$. On the remaining scales the sum of r is at most $1/(2B)$. Combining gives the claimed constant since

$$10\left[(64/3)\exp(1/2)+8+8\exp(3/4)\right]<610.$$

## An interior example within the fresh experiment

Let each original group have probability one half. In the first group make the early loss probability $.80-2x$ and in the second $.80-2y$. There is no later loss. Use independent fair branch and collecting coins. Both target and collecting behavior leave this loss unchanged. The two joint margins, group mass times $.80$ minus group mass times conditional risk, are exactly x and y. Restrict to a small ball about zero so that both early-loss probabilities are interior.

Even supply **full true labels**, complete histories and all independent randomness needed to imitate any permitted private channel, with no withholding. Each fresh person's informative record is just one of four group and early-loss pairs. The joint probabilities are $.4-x,.1+x,.4-y,.1+y$. Thus $K=10$ suffices. Deterministic later zeros add no changing support. The earlier theorem applies directly with N counting people. A payment claimed to work throughout the [fresh model](fresh.md) must work on this subfamily if enrollment here is independently authorized. Additional restrictions ruling the subfamily out require a separate argument.

The construction concerns **strictly** positive margins. If strict positive expected payment were also required at a binding equality while being nonpositive just outside, even continuity would already be an obstacle. Conversely a requirement only on a separated planning set does not force the local signs used here.

Fictional calculation by Codex via GromCaptain.
