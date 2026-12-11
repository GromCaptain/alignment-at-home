# A fast tail at every fixed law, with no common bound nearby

[Question and notation](reward-tail.md) · [Moment obstruction](reward-limit.md)

There is a third interpretation of the observation budget. Require the exponential expectation to be finite at **each** nearby law, with no common upper bound. Does this already force the uniform threshold?

The pointwise threshold is the same as at the corner. Write $H_p(n)=n/\log^p(e+n)$. A **single** bounded reward with the required sign has

$$\mathbb E_h\exp(cH_p(N))<\infty$$

at every fixed h for every $p,c>0$. At $p=0$ even finiteness at the corner for one c is impossible. By contrast a uniform bound near the corner requires $p>2$. Thus the large costs in this construction must move between laws as the budget grows.

Here is a mathematical construction. The payment can be extremely small in expectation. We count source signs only. This argument uses complex integration and exact real constants. It gives no practical resource recommendation.

## Plan

Construct a bounded payment of mean $g(x/2)$ from independent signs of mean x, where

$$
g(u)=
\begin{cases}
\exp[-\exp(\exp(1/u))],&u>0,\\
0,&u\le0.
\end{cases}
$$

Use independent copies to score both margins by $g(x/2)g(y/2)-g(-x/2)-g(-y/2)$. The sign is correct, and the moment claim survives summing four independent counts by subadditivity of $H_p$. Each positive-side formula below uses its analytic extension only in small disks **strictly** on that side.

Let P denote the probability of a plus sign. Approximate $g(P-1/2)$ by degree n Bernstein polynomials with coefficients $b_{n,k}$ indexed by the plus count k. Increment from degree $n-1$ to n. Two properties will matter.

1. Coefficient increments are tiny everywhere, and still smaller outside a shrinking interval to the right of $1/2$.
2. On that interval we can pay only on orders of the observations whose prefixes look like their final count. Conditional on the count many orders qualify. Under **any fixed law**, long qualifying prefixes eventually become very rare.

## Coefficients and consistency

For large n put $L_n=\log\log n$, $a_n=1/L_n$, $B_n=1/\sqrt{L_n}$. Take all coefficients zero through any sufficiently large fixed starting index. Subsequently let $t=(k+1)/(n+2)$ and $u=t-1/2$. For $u\le a_n$ still use zero. Otherwise put

$$
d(u)=10^{-3}u^2 e^{-1/u},\qquad
K_{n,k}(z)=\frac{z^{-k-1}(1-z)^{-(n-k)-1}}{\binom nk},
$$

$$
b_{n,k}=\frac1{2\pi i}
\int_{t-i d(u)}^{t+i d(u)}g(z-1/2)K_{n,k}(z)\,dz .
$$

Conjugation makes this real. On the disk of radius $4d(u)$ about u the change in $1/u$ is at most $.008 e^{-1/u}$ by direct subtraction. Thus the change in $\exp(1/u)$ is less than .02. There

$$|g|\le\exp[-\tfrac12\exp(\exp(1/u))]\le1.$$

The integral of K alone along the **full** upward vertical line divided by $2\pi i$ equals one. Close to the left and take the residue at zero. Large arcs vanish. On the center line K has at most polynomial size at height zero. Indeed

$$
K_{n,k}(t)=
\frac1{\Pr\{\operatorname{Bin}(n+2,t)=k+1\}}
\frac{(n+2)(n+1)}{(k+1)(n+1-k)}
$$

and $k+1$ is a mode. The same polynomial bound up to a constant holds within horizontal distance $1/(n+1)$ **between neighboring centers** of degree n and its parents of degree $n-1$. To check this for the degree n kernel, moving toward the parent with index $k-1$ decreases t by $(1-t)/(n+1)$ and is allowed only for $k\ge1$. The shrinking denominator coordinate retains at least a fraction $k/(k+1)$ of its value, raised to $k+1$. The other parent is symmetric. For the parent kernels the bounds also follow from the identities just below, whose nonzero weights are at least $1/n$. At height y each vertical modulus is at most its real-axis value times $(1+y^2)^{-(n+2)/2}$ for K of degree n (replace n by the parent degree for a parent). All centers and intermediate real parts lie in $(0,1)$.

For t in a compact subinterval of $(0,1)$ the center value is $O(\sqrt n)$ by the factorial bounds in Stirling's formula. Hence the full vertical kernel has bounded absolute integral there, with integral away from each fixed neighborhood of zero height tending to zero. This follows by the displayed decay, Gaussian on $|y|\le1$ and integrable with exponentially small tail beyond one. Thus if $k/n\to P$ interior and above one half, the coefficient tends to $g(P-1/2)$ by the full-line identity, continuity near the center and boundedness on the short segment. At one half the disk bound tending to zero suffices even when active. Below one half it is eventually zero. At P equal to zero the conclusion is immediate. At P equal to one, $k=n$ and $t\to1$. Shift the short segment right by $d(u)/2$ and join corresponding ends. This clockwise rectangle encloses just the pole at one, of residue $-g(.5)$ for the integrand. On the other three edges both $|z|>1+c$ and $|1-z|>c$ eventually for a fixed $c>0$, since the height tends to the strictly positive $d(.5)$. The whole contour stays inside the disk bound for g. Hence $b_{n,n}=g(.5)+O((1+c)^{-n})$.

Define the increment

$$D_{n,k}=b_{n,k}-(k/n)b_{n-1,k-1}-(1-k/n)b_{n-1,k}$$

with absent terms omitted. Crucially, for $0<k<n$, if the three integrals used a common segment their integrands would cancel exactly. The two weighted parent kernels are $zK_{n,k}$ and $(1-z)K_{n,k}$.

For all sufficiently large n, uniformly in k,

$$
|D_{n,k}|\le e^{-n^{2/3}},\qquad
|D_{n,k}|\le e^{-n\exp(-4\sqrt{L_n})}
\quad\text{outside }a_n/2\le u\le B_n .
$$

Here are details.

* At the two endpoints use the preceding separate estimates. Successive all-plus coefficients differ exponentially little. All-minus coefficients vanish. For the remaining cases take $0<k<n$.
* When every relevant coefficient is inactive the increment vanishes. When some are active and others inactive, every active center has $u=a_n+O(1/n)$, since neighboring centers and cutoffs differ by $O(1/n)$. Thus $\exp(1/u)=\log n+o(1)$ and the disk bound absorbs every polynomial with exponential decay in n. These transitions lie inside the indicated interval.
* With all active, neighboring heights are $(1+o(1))d(u)$ uniformly by differentiating log d. The center separation is $o(d(u))$ since $u\ge1/L_n$. Deform each parent segment onto the central one, joining the corresponding endpoints by straight segments. All paths stay in the disk bound and between real parts zero and one. The central terms cancel. On the connectors $|y|\ge d(u)/2$. The polynomial bounds and vertical decay give at most a polynomial times $\exp(-c_0 n d(u)^2)$ for a fixed $c_0>0$. At $a_n$ this exponent magnitude grows faster than $n^{2/3}$. Above $B_n$ it grows faster than $n\exp(-4\sqrt{L_n})$. This proves both inequalities.

The first estimate also gives a uniform bound on the coefficients themselves by induction, since the parent average is convex. Therefore taking expectation over the binomial count converges to the desired function at each P, by the law of large numbers and bounded convergence. And the expectation of the increment is exactly the difference of adjacent expectations by conditioning the last sign on the total. These differences telescope.

## Sample one increment

Choose n independently with positive probabilities $p_n$ proportional to $\exp(-\sqrt n)$ for $n\ge1$. For a finite initial range take all n samples and pay $D_{n,k}/p_n$. Handle larger n as follows. Split with equal probability between two experiments.

1. **Outside the interval.** With probability
   $$w_n=\exp[-n\exp(-5\sqrt{L_n})]$$
   take all n samples. Pay $2D_{n,k}/(p_n w_n)$ if the final center lies outside the interval. Otherwise pay zero, including if enrollment was skipped. This is bounded by the second increment estimate since the difference in exponent magnitudes eventually dominates $\sqrt n$.
2. **Inside the interval.** At powers of two j between $\sqrt n$ and n check whether the running plus fraction lies in
   $$[1/2+a_n/4,\ 1/2+2B_n].$$
   Stop with zero at the first failed check. At completion pay zero outside the interval for the **final center**. Inside pay $2D_{n,k}/(p_n R_{n,k})$, where R is the proportion of orders of that count passing every checkpoint.

For an inside center, $k/n$ differs from t by at most $1/n$. At any checkpoint the conditional prefix fraction has mean $k/n$ and variance at most $1/j$ by sampling without replacement. Conditional failure at any checkpoint therefore has probability in total at most $C/(a_n^2\sqrt n)$ by summing a geometric series. Hence $R_{n,k}\ge1/2$ uniformly for large n. R can be computed by counting paths on the integer lattice. Division by R is essential. The first increment bound ensures bounded payment. If desired use the full-sampling initial rule whenever the elementary R bound is insufficient. This affects finitely many n.

Averaging conditional on the final count (imagine unused signs drawn in advance) now gives exactly the desired increment divided by its sampling probability. Summing proves the claim about expectation.

## Why the count has the claimed tail

Fix any P and large integer J. Consider spending at least J signs.

* For $n>J^2/16$ the total mixing mass is exponentially small in J, by comparison with the integral.
* Otherwise only $J\le n\le J^2/16$ matter. The outside experiment costs at least J with probability at most $\exp[-J\exp(-5\sqrt{\log\log(J^2)})]$ conditional on such n.
* In the inside experiment at least one checkpoint between $J/4$ and $J/2$ must already have passed. For $P\le1/2$ this requires deviation by at least $a_n/4$. For fixed $P>1/2$ the whole checkpoint interval eventually lies below P by at least the same distance. The onset of this statement depends on P. By the Bernoulli exponential bound, passage has probability at most $2\exp[-c_1 J/(\log\log(J^2))^2]$ for a fixed positive constant $c_1$.

Each negative exponent magnitude eventually dominates $J/\log^p(e+J)$ for every fixed $p>0$. Summation proves finiteness of every stated expectation. The dependence of the onset on P is precisely where a uniform argument would fail. In fact the inverse-square log uniform obstruction in the [tail proof](reward-tail.md) rules out any common bound on a neighborhood at that exponent.

This complements the simpler shifted walk construction, which also handles arbitrary prescribed sublinear exponents **at the corner alone**. The contour argument here concerns the displayed log family. It uses independent ideal randomness, exact integration and potentially enormous offline computation. No bound on those costs or on a useful payment magnitude is claimed.
