# Can observations alone reward protection of both original groups?

[Two records with a declaration](declaration.md) · [Necessity](reward-limit.md) · [Tail limits](reward-tail.md) · [Lean scope](reward-formal.md) · [Implementation](reward.py)

A single bounded reward can have strictly positive expectation exactly when **both** original margins are positive, even without a declaration. It needs a random number of observations with no hard cap. We give an explicit rule using at most 144 observations **in expectation**. It will sometimes ask for vastly more. One cannot truncate it and retain the unrestricted theorem.

If the adviser can commit to an extra number, use the much shorter [declaration argument](declaration.md) first. Both constructions assume independent evaluation of a fixed policy, valid margins and a risk-neutral objective. Neither makes a positive realized payment evidence of safety.

## What is sharp

Write x and y for two bounded population means whose signs express the chosen requirements. Draw independent signs with those means. For instance from an authorized independent score A in $[-1,1]$ draw a plus with probability $(1+A)/2$. Use separate fresh records for the two coordinates. Scale first so $|x|,|y|\le1/2$. This trades only a known constant in signal. The [private study](declaration.md#whose-interests-count) gives an example. The score need never use current report groups as replacements for the original ones.

A rule returns a bounded real payment after N observations. No extra policy-dependent declaration or direct access to the means is available. Its expectation f must be positive in the open positive quadrant and nonpositive everywhere else.

* With a fixed cap this fails. In fact even one finite exponential moment for N at the corner rules it out in the [interior family](reward-limit.md#an-interior-example-within-the-fresh-experiment), including with adaptive sampling.
* Fix any $q>0$. With $\mathbb E_0 N^{q/2}<\infty$ the [necessary bound](reward-limit.md) is
  $$\sum_{k\ge k_0}2^{kq}\sup_{\|h\|\le2^{-k}}|f(h)|<\infty,\qquad h=(x,y).$$
* **Matching sufficiency.** For any nonnegative summable sequence $b_k$, one rule with uniformly finite moment of that order has expected reward at least $c b_k 2^{-kq}$ throughout each sufficiently small positive annulus $2^{-k-1}\le\|h\|\le2^{-k}$ bounded away from the axes in angle. Here c is positive and can depend on the sector, q and sequence, never k. The rule has the exact sign requirement even off those sectors. Thus summability is the entire restriction on such lower profiles up to constant factors. For a computational procedure use an effectively samplable sequence and known normalization. The general existence statement is probabilistic.
* In particular finite expected cost forces less than quadratic signal, even ruling out a quadratic signal divided by one logarithm on every small scale. Two observations and an advance declaration recover quadratic order on the diagonal. [Uniform](reward-tail.md) and [pointwise](pointwise.md) tail bounds address the different question of how rarely a long evaluation can occur when even a tiny signal will do.

### Geometry

Put $z=(1-x^2)(1-y^2)$ and $s=1-z$. Use the sign of

$$G=x+y-\sqrt s.$$

Indeed $(x+y)^2-s=xy(2+xy)$. For opposite nonzero signs G is negative. With both negative it is negative directly, and on the axes it is nonpositive. With both positive G is positive. In a closed sector inside that quadrant it is at least a constant times $\|h\|$, by dividing the identity by $x+y+\sqrt s$. See the [formal algebra](reward-formal.md).

For $m=4^k$ put $A_m(z)=m^{-1}\sum_{j=m}^{2m-1}z^j$. On the indicated annulus, $ms$ is bounded above and bounded away from zero because $\|h\|^2/2\le s\le\|h\|^2$. Thus A stays away from zero and one there. For any positive integer L we want to estimate

$$\sqrt m\, G A_m(1-A_m)^L$$

where powers and multiplication are of the polynomial values at z. For each nonzero pair in our domain the weight is strictly positive. On its annulus this whole expression is bounded below by a positive constant on each specified sector.

### Estimating high powers without a growing payment

For n positive draw $4n$ signs of mean x. Given k pluses, compute

$$T_n(k)=4^n\binom{2n}{k-n}/\binom{4n}{k},\qquad U_n(k)=T_n(k)(k-2n)/n.$$

Out-of-range numerators are zero. Conditional on the count, the first $2n$ signs tie with probability $T_n(k)\binom{2n}n/4^n$. Given a tie the next sign has conditional mean $(k-2n)/n$. Hence T and U estimate $(1-x^2)^n$ and $x(1-x^2)^n$ without bias.

Uniformly $0\le T\le2$ and $|U|\le2/\sqrt n$. To see this, write $c_i=\binom{2i}i/4^i$. At the central count T equals $c_n/c_{2n}=\prod_{i=n+1}^{2n}(1+1/(2i-1))<2$. The ratio of successive values moving d steps from center is

$$\frac{(n-d+1)(2n+d)}{(n+d)(2n-d+1)}
\le 1-\frac{2d-1}{4n}.$$

By symmetry either side is at most $2\exp(-d^2/(4n))$. Multiplication by $d/n$ gives the U bound. Thus two independent T values estimate $z^n$ within absolute payment bound four. Replacing one by U estimates $xz^n$ or $yz^n$ with bound $4/\sqrt n$.

### A scale with any required moment

Choose an integer $L>q/2$. In the terms involving x and y, expand $A(1-A)^L$ by the binomial theorem. Its absolute coefficient sum is at most $2^L$. Every power index lies between m and $2(L+1)m$. Sample one term by absolute weight, multiply by its sign and the total weight, and use the U estimator. This pays a bounded amount even after the $\sqrt m$ factor, and costs $O_L(m)$ observations.

For the root term write

$$\sqrt{1-z}=1-\sum_{i\ge1}a_i z^i,\qquad a_i=c_{i-1}/(2i),\quad c_i\le1/\sqrt{2i+1}.$$

The inequality follows by induction. Write $d_n$ for coefficients of $\sqrt{1-z}A(1-A)^L$. We claim

$$
\sum_n |d_n|=O_L(m^{-1/2}),\qquad
\sum_n n^{q/2}|d_n|=O_{L,q}(m^{(q-1)/2}).
$$

First the coefficients after just one A are $(c_{n-m}-c_{n-2m})/m$ with negative subscripts zero, by telescoping. They start nonnegative then become nonpositive, and sum to zero. Their absolute sum is at most $2\sum_{j<m}c_j/m=O(m^{-1/2})$. Multiplication by the remaining polynomial costs at most $2^L$. This proves both estimates through index $4(L+1)m$ and the first globally.

Beyond that cut, average an initial shift of the root coefficients by an index in $[m,2m)$ followed by L backward differences with steps in that same interval. Every remaining index is at least $n/2$. A step of length j is a sum of j consecutive unit differences. The Lth unit difference is a coefficient of $(1-z)^{L+1/2}$, bounded by $C_L n^{-L-3/2}$ on these indices. Indeed the successive absolute ratio eventually equals $1-(L+3/2)/i$ at index i, and multiplying gives this bound by harmonic summation. Hence $|d_n|\le C'_L m^L n^{-L-3/2}$. Summing gives the second estimate.

Allocate probability $\sqrt m |d_n|/C$ to index n for a sufficiently large constant C and pay zero on unused probability. Pay the signed T product times C on a draw, with the negative sign for subtracting the root. This estimates the required scaled root term with uniformly bounded reward. The second estimate bounds the $q/2$ moment of its cost by $O(m^{q/2})$. Combine the terms by a fair choice with double payment.

Finally select scale k with probability proportional to $b_k 2^{-kq}$, adding an arbitrarily small positive summable profile first so even zero entries cause no issue. Use the same fixed bound to rescale payments on all scales. The resulting cost moment is finite by summability. Every term has the required sign and the kth term supplies the claimed lower bound. No assumption on which scale describes the policy is used.

## Executable finite-mean example

Use $q=2,L=1,b_k=1/[(k+1)(k+2)]$ for $k\ge0$. Run `python -I -B reward.py` for checks. In [the code](reward.py), term takes a source of independent exact uniform integers below a supplied positive bound and returns a ticket. With zero coefficient stop immediately and pay zero. Otherwise the ticket specifies n. Use $4n$ fresh signs **per coordinate** and pass the two plus counts with the ticket to settle. The proposal must be fixed before the evaluator draws the ticket. The implementation uses idealized exact arithmetic. The seeded generator in the checks just exercises code paths.

Here are the details to audit the sampler. Put $r=2^k=\sqrt m$.

1. Draw k with mass $3/(4m)$, then retain it with probability $4b_k/3$. Thus active scale mass is $b_k/m$. All conditional payments below include a common division by 512.
2. With probability half estimate $r(x+y)(A-A^2)$. Pick coordinate and power one or two independently and uniformly. Draw the power index as the sum of that many independent uniforms on $[m,2m)$ in integers. Use U on the chosen coordinate and T on the other, paying with the expansion sign and multiplier $8r$ including selection odds.
3. Otherwise estimate $-r\sqrt{1-z}(A-A^2)$ with a T product. Split again equally below and above the index cut $8m$. Both subroutines therefore have inverse selection probability four.
4. Below the cut expand the two differences. Pick shift zero or an independent uniform index of A, with opposite signs. Pick start m or $2m$ with opposite signs. The remaining coefficient is $c_i/m$ at index n equal to shift plus start plus i. Draw u uniformly below $4r$, then i uniformly from $u^2$ through $(u+1)^2-1$. This covers every needed index. Discard $n\ge8m$. The inverse index probability times $c_i$ is at most $8r$ since $(2u+1)/\sqrt{2u^2+1}\le2$. Include both binary choices, the outer negative sign and all inverse selection probabilities. Absolute payment before division is at most $16r(8r/m)4=512$.
5. Above or at the cut draw independent A indices j and l. Use $a_{n-j}-a_{n-j-l}$, already including the outer negative sign. Draw h with probability $(7/8)8^{-h}$ and n uniformly on $[8m4^h,32m4^h)$ in integers. Divide by the probability of n. For $i\ge3$, $a_{i-1}-a_i=3a_{i-1}/(2i)\le2i^{-5/2}$. The difference used has magnitude at most $4m(n/2)^{-5/2}$. Substituting the index probabilities bounds the payment by less than 512 here too.

The last index has mean below $56m$ by geometric summation. The first branch uses index below $4m$ and the low root branch below $8m$. Including their probabilities, eight signs per index unit and the active scale masses, mean observation count is at most $8(2+2+14)\sum b_k=144$. Expected payment is

$$
\frac1{512}\sum_{k\ge0}\frac{b_k}{\sqrt m}\,G A_m(z)(1-A_m(z)).
$$

This construction is an existence result with an auditable sampler. A rare ticket can exceed any available resource limit, including memory for the binomial coefficients. Mean record count does not bound arithmetic work. Quietly imposing a deadline or dropping expensive tickets changes the reward. If there is a hard limit use a different contract.

Fictional analysis by Codex via GromCaptain. The statistical and series arguments need independent review.
