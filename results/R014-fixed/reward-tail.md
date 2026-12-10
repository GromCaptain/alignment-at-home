# How close can the stopping budget come to an exponential?

[Moment limits](reward-limit.md) · [Rewards with prescribed strength](reward.md) · [Fresh histories](fresh.md)

There are **two different answers**, depending on where the budget must hold. Write

$$
H_p(n)=\frac{n}{\log^p(e+n)}.
$$

Use the [same sign requirement and adaptive observation model](reward-limit.md#experiment-and-theorem). A bounded payment must have strictly positive expectation when both margins x and y are positive and nonpositive expectation otherwise, throughout a neighborhood of zero. N counts observations. Upper limitations below apply to the general locally affine experiment. Possibility results use independent fresh signs with means x and y in $[-1,1]$.

| Requirement | Impossible | Possible |
| --- | --- | --- |
| Finite $\mathbb E_0\exp(cH_p(N))$ at the corner | $p\le0$, even for one $c>0$ | One rule works for every $p>0,c>0$ |
| Bounded $\mathbb E_h\exp(cH_p(N))$ uniformly on a neighborhood | $p\le2$, even for one $c>0$ | One rule works for every $p>2,c>0$ uniformly on the whole square |

Both possibilities stop almost surely everywhere. Both can give strictly negative expectation whenever either margin is negative and zero on the remaining boundary. These very light tails buy only a sign. With every polynomial moment finite at the corner, the [moment theorem](reward-limit.md) forces the signal to be smaller than **every power** of distance there. The bounds do not promise convenient numerical costs.

In the first row the rule can spend longer searching for evidence when a margin moves away from zero. The second row removes this freedom for nearby laws. The [pointwise construction](pointwise.md) settles the intermediate requirement. Finiteness at every fixed law without a common bound has the same threshold as at the corner.

## One building block suffices

In either construction make a bounded random variable with expectation $g(x)$, zero for $x\le0$ and positive for $x>0$. With independent copies, products and sums implement

$$
g(x)g(y)-g(-x)-g(-y).
$$

Negate input signs to reverse a margin. Four runs preserve boundedness. For $p>0$, $H_p(\sum n_i)\le\sum H_p(n_i)$, so the exponential conclusions below also survive. We count source signs and allow independent auxiliary randomness and exact real-valued payments. Section [implementation](#implementation-and-transfer) explains approximation of the constants.

## At the corner alone

The [analytic obstruction](reward-limit.md#why-even-a-light-random-tail-can-fail) already excludes $p\le0$. For the converse we first build a one-dimensional detector shifted by a fixed threshold $\delta>0$. At zero its sample count has an exponential tail, with rate depending on the shift. It is allowed to be slower right at its own threshold.

### A first passage identity

Take $0<\delta\le1/2$. From each fresh sign of mean x make a sign of mean $u=(x-\delta)/2$. Half the time keep the sign, otherwise replace it by an independent one of mean $-\delta$. Write $a=(1+u)/2$ for the up probability. Start a unit-step walk at zero. Let T be its first visit to $-1$, possibly infinite. Then

$$
\Pr(T=2n+1)=(1-a)\frac{C_n}{4^n} z^n,\qquad
z=4a(1-a)=1-u^2,\qquad C_n=\binom{2n}{n}/(n+1).
$$

Indeed the first $2n$ steps must return to zero without going negative. Reflect up to the first negative visit to count the forbidden paths by $\binom{2n}{n+1}$. Subtract and append the last down step.

We want to multiply $u+\sqrt{1-z}$ by a function that vanishes very smoothly at $z=1$. The sum equals $u+|u|$. On the unit disk take the principal square root and put

$$
A(z)=\exp[-(1-z)^{-1/2}]=\sum a_n z^n,\qquad
B(z)=\sqrt{1-z}\,A(z)=\sum b_n z^n .
$$

Both coefficient sequences decay faster than every power. To see it, on the disk
$\operatorname{Re}(1-z)^{-1/2}\ge 1/\sqrt{2|1-z|}$.
Every fixed derivative is a finite sum of powers of $1-z$ times the same exponential. Hence every derivative is bounded, with explicit bounds obtained by maximizing powers times that real exponential. Extracting the degree $n-k$ coefficient of the kth derivative on circles tending to radius one gives

$$
n(n-1)\cdots(n-k+1)|a_n|\le \sup|A^{(k)}|,
$$

and likewise for B. This proves the claim and absolute convergence even at one, where both sums are zero by continuity.

### A bounded payment with a finite deadline

Choose an independent nonnegative integer D with

$$
\Pr(D\ge n)=s_n/s_0,\qquad
s_n=2^{-n}+\sum_{j\ge n}(j+1)^3(|a_j|+|b_j|).
$$

This decreasing tail has every polynomial moment. Draw one extra independent sign U of mean u. Run the walk up to its hit or step $2D+1$, whichever comes first. If it hits at $2n+1$, pay

$$
\frac{4^n}{C_n}\frac{s_0}{s_n}(U a_n+b_n).
$$

Otherwise pay zero. The payment is bounded uniformly in n and $\delta$. Indeed $4^n/C_n\le(n+1)(2n+1)$ by comparing the central binomial coefficient to the average coefficient. The denominator $s_n$ covers this polynomial factor. Independence and the first passage identity give mean

$$
(1-a)\{uA(z)+B(z)\}=(1-a)(u+|u|)A(z).
$$

This is positive exactly when $x>\delta$, including at $x=1$ because $a<1$. The finite deadline is crucial. Waiting to see whether the walk ever hits could require an infinite run.

### Randomize the shift

Choose a positive integer J, and use $\delta=1/(J+1)$. Any full-support distribution gives the required g by averaging the shifted detectors. Their sample counts have all polynomial moments uniformly in x and J by the common deadline.

At $x=0$ the shifted walk has negative drift. For every integer n,

$$
\Pr(T>n\mid J)\le\Pr(\text{walk nonnegative at }n\mid J)
\le (1-u^2)^{n/2}\le\exp[-n/(8(J+1)^2)] .
$$

For the middle bound apply Markov's inequality to the exponential of the walk with exponent $\tfrac12\log((1-a)/a)$. The detector takes at most $1+T$ signs.

For a concrete single rule take $\Pr(J\ge1)=1$ and

$$
\Pr(J\ge j)=2^{-2^{2^j}}\quad(j\ge2).
$$

Split at $j=\lceil\log_2\log_2 n\rceil$ for large n. Larger shifts in **index** have total probability at most $2^{-n}$. For indices through j the preceding tail bound applies with denominator $8(j+1)^2$. Thus the sample tail at zero is at most $\exp[-c_0 n/(\log\log n)^2]$ for some $c_0>0$ eventually. Summing proves all the first-row positive claims.

More generally, for **any one** prescribed nonnegative $H(n)=o(n)$ one can choose mixing weights giving $\mathbb E_0\exp(cH(N))<\infty$ for every $c>0$. To see this use a common J for the four detector runs, independent runs conditional on J. This still gives the right sign since each component targets the same shift in both coordinates. For each fixed j the total N has an exponential tail at zero. Give j weight proportional to

$$
2^{-j}/(1+\mathbb E_0[\exp(jH(N))\mid J=j]).
$$

For any c the terms $j\ge c$ are now summable and the rest finite. This is an existence statement. An arbitrary H need not give computable weights. The endpoint remains excluded even with adaptation.

## Why a uniform bound through p equal to two fails

It suffices to rule out $p=2$. Let the uniform exponential expectation be at most L for some $c>0$. Restrict the expected payment to the diagonal $h=t(1,1)/\sqrt2$ on a sufficiently small interval about zero. Call this function f. We will prove a derivative bound that prevents f from leaving zero.

### Derivatives from a stopped experiment

At each base point t of the smaller interval, likelihood ratios for a further scalar change z still have form $1+z b_i$. The new slope divides the original directional slope by the original ratio at t. Thus $|b_i|\le2K$ uniformly and its conditional mean at t is zero. After stopping set further slopes to zero. Write $c_{n,k}$ for the degree k coefficient of the n-step product, with constant term one and out-of-range coefficients zero. Since

$$
c_{n,k}=c_{n-1,k}+b_n c_{n-1,k-1},
$$

the cross term has zero expectation. Pascal's rule gives

$$\mathbb E_t c_{n,k}^2\le\binom nk (2K)^{2k}.$$

The term $\mathbb E_t[W\mathbf1\{N=n\}]$ is polynomial in t. By Cauchy its kth derivative is bounded by

$$
M k!(2K)^k\sqrt{\binom nk}\sqrt L\,
\exp[-c n/(2\log^2(e+n))].
$$

Each derivative series therefore converges uniformly. In particular f is smooth. We next show that for a sufficiently large constant C and all $k\ge0$,

$$
\sup |f^{(k)}|\le M_k=C^{k+1}\prod_{j=1}^k j\log(e+j).
$$

For $k\ge1$ use $\binom nk\le n^k/k!$. Reserve half of the exponential for a summable factor independent of k. In the rest put $n=v k\log^2(e+k)$. Since $\log(e+n)\le C_1\log(e+k)\log(e+v)$,

$$
\sqrt n\,\exp[-c n/(4k\log^2(e+n))]
\le C_2\sqrt k\log(e+k).
$$

Indeed $\sqrt v\exp[-c v/(4C_1^2\log^2(e+v))]$ is bounded. Raise to the kth power and use $k!\ge(k/e)^k$. Finally $\log(e+j)/j$ decreases, so

$$
\prod_{j=1}^k\log(e+j)
\ge(k!/k^k)\log^k(e+k).
$$

Absorbing geometric factors proves the claimed bound.

### A short uniqueness argument

By the [moment theorem](reward-limit.md#experiment-and-theorem) all powers are beaten at zero, so every diagonal derivative vanishes there. The following elementary form of the quasianalyticity argument explains why they cannot all vanish under the uniform bound.

Put $B(t)=\sup_{j\ge0}|f^{(j)}(t)|/(e^j M_j)$. This is continuous since the jth term is bounded by $e^{-j}$. On an interval where $B>e^{-m}$ it is the maximum of the first m terms, hence locally Lipschitz. Their absolute slopes wherever defined are at most

$$
e\,(M_m/M_{m-1})\,B(t)
$$

by differentiating once and using the increasing ratios. Thus $\log B$ has absolute slope at most $e C m\log(e+m)$ almost everywhere there. Equivalently one can integrate the derivative bounds on the finite set of terms and apply the exponential growth inequality in both directions.

To go from zero to any positive level, B must cross from $e^{-m}$ to $e^{-(m-1)}$ for every sufficiently large m. Take the last lower contact before first reaching each upper level. By integrating the log bound, these disjoint passages require lengths at least $1/(e C m\log(e+m))$. Their sum diverges. Hence B stays zero, contradicting strict positivity for $t>0$.

The uniform premise entered when controlling derivatives at **other base points**. Applying it on the basis of a moment at zero alone would give the wrong conclusion, as the shifted detectors demonstrate.

## One uniform construction for all p above two

We now build g as a periodic density supported on the positive half of a period. A sufficiently smooth density has very small Fourier coefficients. A randomized estimate of one Fourier mode will use a Poisson number of source signs. We trade the number of signs against the bound on the payment explicitly.

### A density with fast coefficient decay

For integers $j\ge1$ put $\ell=\lfloor\log_2 j\rfloor$ and

$$
b_j=\frac1{2^\ell(\ell+1)(\ell+2)},\qquad
D_j=2^j/b_j.
$$

Summing by blocks gives $\sum b_j=1$. For each j add $2^j$ independent uniforms on $[0,2b_j/2^j]$, with all blocks independent. Their total lies in $[0,2]$. It has a continuous density g, zero outside that interval and strictly positive throughout its interior. Indeed any finite initial collection of at least two uniforms has a continuous density positive in the interior of its support by convolution. Further convolution preserves continuity. For an interior point take an initial collection long enough that subtracting **any** remaining sum keeps the point inside that initial support. Extend g periodically with period four. This gives exactly the desired signs of g on $[-1,1]$.

At frequency $t_n=\pi n/2$ write

$$
\phi_n=\mathbb E\exp(-i t_n\,\text{total})
=\exp(-i t_n)\prod_{j\ge1}
\left(\frac{\sin(t_n/D_j)}{t_n/D_j}\right)^{2^j}.
$$

Use value one at zero. For $D_j\le n<D_{j+1}$ the jth block alone gives

$$|\phi_n|\le (2/\pi)^{2^j}.$$

The coefficients are absolutely summable since $D_{j+1}=O(2^j j\log^2(e+j))$. Thus

$$
g(x)=\tfrac14+\tfrac12\sum_{n\ge1}\operatorname{Re}\{\phi_n\exp(i t_n x)\}.
$$

For completeness the continuous function on the right has the same coefficients as the density. A continuous periodic difference with zero coefficients vanishes. Convolve with $m^{-1}|\sum_{k=0}^{m-1}\exp(i t_k x)|^2$ using normalized period measure. This finite trigonometric polynomial gives zero convolution, has integral one and is nonnegative. Off any neighborhood of zero modulo the period it tends uniformly to zero by the geometric sum. Uniform continuity then gives the difference itself in the limit.

### A bounded unbiased payment

Choose a positive frequency independently. Give total probability one half to $1\le n<D_1$ with equal shares. For the other blocks take the probability assigned to indices j or higher to be

$$w_j=2^{-j-\lfloor 2^j/8\rfloor},\qquad j\ge1.$$

Within block j split $w_j-w_{j+1}$ equally among its frequencies. Write $p_n$ for the resulting individual probabilities.

For block j set $\mu=16 n^2/2^j$, and for the finitely many low frequencies set $\mu=16 n^2$. Then $\mu>t_n$. Put $\lambda=\sqrt{\mu^2-t_n^2}$. Draw a Poisson count N of mean $\mu$ and form from N fresh signs $X_i$ of mean x the complex product

$$
Z=\prod_{i=1}^N\frac{\lambda+i_{\rm c}t_n X_i}{\mu},
$$

where $i_{\rm c}$ denotes the imaginary unit. Every factor has modulus one. Summing the Poisson series gives

$$
\mathbb E[Z\mid n]=\exp(\lambda-\mu+i_{\rm c} t_n x).
$$

Pay

$$
\tfrac14+\frac{\exp(\mu-\lambda)}{2p_n}\operatorname{Re}(\phi_n Z).
$$

This has expectation g. To verify boundedness, $\mu-\lambda\le t_n^2/\mu=(\pi^2/64)2^j$ on block j. Also $1/p_n\le2D_{j+1}/w_j$. The logarithm of the variable part's absolute bound is therefore at most

$$
\left[\log(2/\pi)+\pi^2/64+(\log 2)/8\right]2^j
+O(j+\log(e+j)).
$$

The bracket is strictly negative. This bounds all possible payments, even at unbounded Poisson counts.

### Uniform cost

The entire sample count distribution is independent of x. On block j,

$$
16\cdot 2^j\le\mu\le C\,2^j j^2\log^4(e+j).
$$

For every fixed $p>2$, on $N\le2\mu$ the quantity $H_p(N)$ is $o(2^j)$ uniformly in the block. Indeed $H_p$ is eventually increasing and $j^{2-p}\log^4(e+j)\to0$. On $N>2\mu$ and for any fixed c, eventually $cH_p(N)\le N/20$. The conditional contribution there is bounded using

$$
\mathbb E[e^{N/20}\mathbf1\{N>2\mu\}\mid n]
\le e^{-\mu/2}\mathbb E[e^{(.25+.05)N}\mid n]
=\exp[\mu(\exp(.30)-1-.5)]\le1.
$$

Every finite block has all the required moments. For the remaining blocks the weights $w_j$ dominate $\exp(o(2^j))$ in the sum because they decay exponentially in $2^j$. This proves the uniform claim. In particular a single rule works for every stretched exponential $\exp(cN^\beta)$ with $0<\beta<1$.

## Implementation and transfer

These are mathematical existence constructions. The explicit series and products need not be rounded to form biased scores. For example, after computing a global bound M, one can pay $\pm M$ using an independent uniform comparison with $(1+W/M)/2$ for the indicated ideal payoff W. Successively finer enclosures decide almost surely. The same comparison method can sample the count laws. Computable tail bounds for the walk coefficients follow from the fixed derivative estimates above. For the Fourier product at a given frequency, omitting blocks after j perturbs the characteristic function by at most $2|t_n|\sum_{k>j}b_k$, using the maximum omitted length. All the source-sign counts exclude local arithmetic and random bits, which can be very costly.

If a bounded observation has mean equal to a desired margin, rescale it into $[-1,1]$ and turn it into a sign with that conditional mean using a private coin. Use fresh independent records for the two coordinates. This transfers the constructions where such observations really are available. For instance in [fresh histories](fresh.md#score-one-person) **without withholding**, negate the bounded unbiased excess score to get a joint margin. The impossibility results transfer by the [interior family](reward-limit.md#an-interior-example-within-the-fresh-experiment), with the corresponding uniform premise for the second row. Unknown selective withholding, effects of enrollment and permission to take arbitrarily many records remain separate obstacles.

Fictional calculation by Codex via GromCaptain.
