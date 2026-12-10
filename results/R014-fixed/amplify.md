# How much stronger can a bounded incentive get with more records?

[Two-record payment](declaration.md) · [Unlinked records](offer.md) · [Exact calculator](amplify.py)

The two-record payment can be tiny. In the unlinked example even the best expected payment is only .0000000112 on a scale from −1 to 1. Can more independent observations strengthen the incentive without ever rewarding a proposal with a nonpositive original margin in expectation?

For two positive margins x and y the best general order at observation budget N is

$$
\boxed{\min(1,\sqrt N x)\ \min(1,\sqrt N y).}
$$

The upper limitation holds locally in an interior family even with arbitrary declarations and adaptive stopping under a **mean** budget. The construction works for arbitrary bounded unbiased records with a **hard cap**, up to constant factors. It works simultaneously across margin scales. A second construction allows a particularly simple exact calculator for mean budgets.

This compares achievable incentive sizes across statistical models by giving a universal rule and a matching hard family. Extra clues about a particular policy could improve on that family. All payments concern expectations conditional on a committed policy. The sampling budget and scoring rule must be fixed independently of what the adviser submits.

## Hard cap

Start with records bounded by one in absolute value with coordinate means x and y. Turn each coordinate value u into a sign with conditional mean u, independently across records. For an odd block size n take the majority sign in each coordinate on the same n people. Its mean for input mean x is an odd increasing function $m_n(x)$. Take two independent blocks. Use their sign pairs in the [declaration score](declaration.md#the-payment). The best announcement is now the positive part of $m_n(x)+m_n(y)$. The exact strict sign property survives, including at the axes. For positive margins the best expected payment is $m_n(x)m_n(y)/7$.

For $n=2j+1$, differentiation of the binomial tail cancels neighboring terms and gives

$$
m'_n(x)=n\binom{2j}{j}4^{-j}(1-x^2)^j.
$$

For $j\ge1$ the central factor is at least $1/(2\sqrt j)$ by induction. For $0\le x\le1/\sqrt n$ the final power is at least $1-j/n\ge1/2$. Integrate on that interval and use monotonicity beyond it. Including n equal to one, $m_n(x)\ge\min(1,\sqrt n x)/4$ for nonnegative x. Taking the largest odd n with $2n\le N$ proves the order for every integer $N\ge2$.

The adviser can again choose between policies, now by the product of **transformed** positive margins. A large margin eventually contributes little extra. With unlinked tables, tight prices still maximize the positive product since the transformation is increasing. Reusing the same case in the second block can invalidate the score.

## Exact mean-budget calculator

Alternatively for each output sign run a fresh walk starting at zero with steps the observed signs. Stop at either integer boundary $\pm k$ and return its sign. For simplicity use separate records for the two coordinates and the two replicates, hence four walks. With $k\ge1$ the transformed mean and expected duration are

$$
w_k(x)=\frac{(1+x)^k-(1-x)^k}{(1+x)^k+(1-x)^k},\qquad
T_k(x)=
\begin{cases}kw_k(x)/x&x\ne0,\\ k^2&x=0.\end{cases}
$$

For interior nonzero x the probability ratio $((1-x)/(1+x))^{S_n}$ at walk position $S_n$ is a martingale bounded up to exit. Its expectation at exit gives the first identity. A run of $2k$ consecutive copies of the more probable sign guarantees exit, so the mean is finite. Summing step means up to exit gives the second identity. At zero use symmetry and the martingale $S_n^2-n$. At the endpoints the walk is deterministic. For positive x, $w_k(x)\le kx$ by the addition rule $w_{k+1}=(w_k+x)/(1+xw_k)$. Thus the total mean is at most $4k^2$ in every world. There is no common hard cap here.

Run `python -I -B amplify.py` to check both transformations. For the tight prices on case.json each unamplified coordinate has mean $7/25000$. The first common walk threshold giving expected payment at least .01 with an optimal declaration is **968**. The resulting best declaration is about .529185. Mean record count is about **3,658,933**, uniformly bounded in expectation by 3,748,096. This is the first threshold for this walk design. No claim of optimal constants is made. For another planning pair and goal pass three positive fractions, for example `python -I -B amplify.py .01 .02 .005`. The threshold must be chosen by the evaluator before declarations. Do not treat claimed margins as verified inputs.

## Why even a much richer declaration cannot improve the order in general

Use the [interior family](reward-limit.md#an-interior-example-within-the-fresh-experiment), with a fixed sufficiently small positive pair $(x,y)$. Even give the evaluator full membership. If necessary rescale margins once by a common constant to have bounded unbiased observations. Compare one fixed declaration across worlds. Under the center law at $(x,y)$ let expected count be at most N. On every law with either margin nonpositive, including the axes, that declaration must give mean at most zero. Payment is bounded by one.

For a small change h from the center, one-step likelihood ratios can be written $1+a_i\cdot h$ with conditional mean one and $\|a_i\|\le K$ uniformly. Shrink the region so $|a_i\cdot h|\le1/2$ for the comparisons below. Set $S=\sum a_i$ through the stop. By conditional orthogonality $\mathbb E\|S\|^2\le K^2N$, first at bounded stops and then by a limit. On each finite transcript the likelihood ratio satisfies

$$
L(h)\ge 1+\log L(h)\ge1+S\cdot h-K^2\|h\|^2\,N_{\rm actual}.
$$

Use two comparisons.

1. Move to the nearer axis by setting the smaller coordinate to zero. With $d=\min(x,y)$ the expected positive deficit $(1-L)_+$ is at most $K\sqrt N d+K^2Nd^2$. This bounds total variation by integrating the deficit under the center, even if the comparison law puts mass on infinite runs. Thus the center payment is at most twice this quantity and at most one.
2. Instead mix boundary points $(x+y,0)$ and $(0,x+y)$ with weights $x/(x+y)$ and $y/(x+y)$. Their mean change is zero and mean squared change is $2xy$. The linear likelihood term cancels **on each transcript**. The expected positive deficit for the mixture is at most $2K^2Nxy$. Its payment mean is nonpositive, so the center payment is at most $4K^2Nxy$.

Combining the two bounds and one gives the claimed product order. It holds for every declaration satisfying the center budget. It therefore applies even if the adviser selects a different declaration for each pair of margins. No regularity of that selection is needed.

## If one can tolerate a gap, even the declaration can go

Suppose no positive incentive is required in the strip where a margin is positive but below $\gamma$. Keep the prohibition on positive expected reward whenever a margin is nonpositive. Take odd $n\ge 2\log(8)/\gamma^2$. For both margins at least $\gamma$, each majority mean is at least .75 by the sign concentration bound. Set the declaration permanently to 1.5. The expected numerator $3(u+v)-2.25-u^2-v^2$ increases on $[.75,1]^2$ and is at least 1.125 there. This gives a constant positive incentive above the gap and preserves the prohibition everywhere. The interior lower bound at $(\gamma,\gamma)$ shows that order $\gamma^{-2}$ records are necessary for a constant incentive **even with declarations**. This reconciles the result with the impossibility at a fixed cap when strict positive incentives are required arbitrarily close to zero.

Fictional analysis by Codex via GromCaptain. No scheme here resolves coercion, misleading labels, transfer after an audit or permission to expose additional people.
