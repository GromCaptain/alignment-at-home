# What if the adviser learns between evaluations?

[Original incentive](declaration.md) · [Cumulative promises](reserve.md) · [Four-inspection calculation](regime.py) · [Sharp test with a hidden state](hidden.md)

Two independent evaluations can set a useful incentive. Now suppose we get only **one run**. An adviser can remember earlier outcomes. A hidden common condition can persist even if the adviser never learns. What can we still reward?

* For average welfare across runs, drawing **after** the run can restore soundness with two inspections, at the price of a variance penalty.
* If both original groups must benefit on more than 95% of runs, even positive expected welfare in **each** group can be misleading. In one example exactly **four** inspections suffice to set a sound profitable incentive despite arbitrary changes during the run. Three cannot work even in a much simpler family.
* Exact incentives across all worlds fail for a deeper reason. Two models can give the same entire record and different protections. We quantify the margin lost this way.

These are results about the **sign of expected payment**. In the example four inspections take place inside a separately authorized run of 200,000 dates. They cannot establish high confidence after seeing just four answers.

## Records and promises

On each date i a trusted source can seal a pair $Z_i$ of scores in $[-1,1]$. Each coordinate refers to a group fixed before advice. Interpret $m_i$ as the conditional mean of that pair given the full history and predictive state before the next fresh outcome. Include the adviser's information and current policy. State this conditioning explicitly. The evaluator may lack access to it.

For instance, on each date take independent cases from each of two original groups with permission and verifiable outcomes. Record +1 for avoiding loss and −1 for loss in each group. A positive conditional margin then means risk below half, a new illustrative threshold. Alternatively use scaled unbiased scores from the [fresh experiment](fresh.md), with all required transfer and privacy assumptions, or conservative lower scores and interpret positive results only in the sufficient direction.

Let M average the conditional means over a fixed N dates, and S average the sealed pairs. Neither the adviser nor the evaluator may rewrite, select or omit dates. Assume no audit feedback enters the run. Only after sealing, draw indices privately. Count each inspected **date**, regardless of the number of people needed to produce the pair. For a repeated index reuse the sealed value. This requires authority for storage and reuse. Independent sampling of indices does not require independent behavior within the run.

We compare two promises. One requires both coordinates of $\mathbb E M$ positive. The other requires

$$\Pr(\min(M_1,M_2)\le0)<.05.$$

Subscripts here indicate coordinates. This is a fixed-horizon condition on sums of conditional means. It gives no individual guarantee, no guarantee at every prefix and no comparison with the history another adviser would have generated. Any declaration is committed before the run or its hidden state is observed. Public inputs stay fixed across compared worlds. The payment must have nonpositive expectation for **every** permitted declaration when the specified promise fails.

## Two inspections for the first promise

Draw two independent uniform indices with replacement. Conditional on the file, their values are independent with means S. Use the [declaration score](declaration.md#the-payment). Let $x,y$ be the two coordinates of $\mathbb E S=\mathbb E M$. Optimizing the advance declaration gives expected numerator

$$
\max(0,x+y)^2-x^2-y^2-\operatorname{Var}(S_1)-\operatorname{Var}(S_2).
$$

Thus any profitable declaration still implies the first promise, even with arbitrary learning. The converse requires controlling the variance. In this formula the variance penalty is exact. Merely using two consecutive evaluations can instead **overpay** through negative dependence. Even sampling two distinct indices removes the diagonal and changes the answer.

No rule can ensure profitability in every world satisfying the first promise under unrestricted hidden mixtures. Take two deterministic regimes with margins $(.4,-.1)$ and $(-.1,.4)$. Each must have nonpositive expected payment for every fixed declaration. A hidden fair choice of one regime for the whole run preserves nonpositivity and gives both average margins .15. More inspections of the same run cannot help. This obstruction also explains why choosing a fresh independent mixture component per evaluation can matter.

## A four-inspection incentive for the second promise

Use $N=200000$, $a=.24$, $b=.5$, $\epsilon=.01$. No declaration is needed here. Under **any** permitted changes, each $S_j-M_j$ is an average of bounded martingale differences with conditional range length at most two. Hence

$$
\Pr(\exists j:S_j-M_j>\epsilon)
\le 2\exp(-N\epsilon^2/2)<.0001.
$$

For completeness the conditional log moment generating function of a centered difference starts with value and slope zero. Its second derivative is a variance under exponential reweighting, at most one by the range. Integrate, iterate over dates and use Markov with exponent $\epsilon$, then sum over coordinates.

Use the polynomial

$$p(z)=1-3z/4-z^2+z^3/4+z^4/2.$$

It is nonnegative for $z\ge0$ since it factors as $(z-1)^2[(z+2)/4+(z+1)^2/2]$. For $z\le0$, subtract one to get $(z+1)^2[(z-2)/4+(z-1)^2/2]\ge0$. Therefore the failure probability is at most

$$
.0001+\mathbb E\left[
p((S_1-\epsilon)/a)
+\left(1-(S_2-\epsilon)/b\right)^2\right].
$$

Indeed outside the exceptional event any nonpositive M coordinate forces the corresponding polynomial to be at least one. This is why the zero of the first polynomial is near the good margin and its value is one near the bad one.

Draw four independent uniform indices with replacement. Estimate each power of a shifted, scaled coordinate by the product on that coordinate over the first as many indices as the exponent. The estimate is unbiased **conditional on the file**. Subtract the estimated upper bound from .05 and divide by 300. Absolute payment is below one by the vertex check in [regime.py](regime.py), since the expression is affine separately in each inspected value. Positive expectation implies the second promise.

### Where four work and three cannot

On plan choose a hidden first mean X equal to $a$ with probability .98 and $-a$ otherwise. Keep the second mean b. The regime is part of the pre-draw state throughout. Generate independent sign pairs given these means, also independently across dates. Then the failure probability is .02. The expected four-inspection payment exceeds .000082. The script integrates exactly over index coincidences by grouping equal indices in each empirical moment.

Change only the distribution of X. Give the normalized mean $X/a$ these masses.

| Value | Probability |
| ---: | ---: |
| −3 | 49/29250 |
| 0 | 392/7425 |
| 99/97 | 912673/965250 |

Failure now exceeds .05446. But the first three moments agree exactly. Given X, any transcript using at most three inspected dates has probabilities polynomial in X of degree at most three. This holds even with adaptive choice of the next index, because each uninspected pair has a law affine in X, and reading the same index gives no new random value. Condition on independent coins and any fixed declaration. Thus every such payment has the same expectation in both worlds. No profitable message on plan is compatible with soundness. This proves the sharp inspection minimum **at this planning law under the stated feedback**, even though the sufficient rule remains sound with arbitrary learning. Information outside the sealed pairs can change the minimum.

## What even opening the whole file cannot settle

For any positive integer N, fix the second mean positive. In one world take independent first signs with common mean $r=1/(4\sqrt N)$, with no predictive state about the next draw. M then clears the threshold on every run. In another world generate exactly the same signs, but before each draw the environment already sets a hidden conditional mean of +1 or −1 with those probabilities, followed by deterministic output. Now the first coordinate of M equals the empirical sign average. All observations available to the evaluator still agree. This can represent an adviser privately knowing whether it is about to impose a loss while the evaluator sees only the outcome.

The latter average is nonpositive with probability at least .25. Under fair signs the probability is at least half. The likelihood ratio of the biased sequence against fair signs has second moment $(1+r^2)^N\le e^{1/16}$. Cauchy bounds total variation by $\sqrt{e^{1/16}-1}/2<.25$. Thus the second promise changes while every declaration's payment distribution stays fixed. Exact profitable incentives across all safe worlds are impossible here, even with every record opened.

This ambiguity has order $1/\sqrt N$ at fixed error probabilities. With the whole file, a score paying .05 minus a small fixed tail allowance minus the indicator of **either** empirical margin below or equal to a positive buffer is sound by the same concentration bound. For example take buffer $\sqrt{2\log(400)/N}$ and allowance .005. If both predictable margins exceed twice the buffer almost surely, the lower-tail bound also makes the expected penalty at most .005. This proves a matching sufficient order for such uniformly separated runs. It cannot remove the need to say whose advance information is included. Defining the promise on realized file averages instead would change the question.

## A different limit when the only dependence is a persistent regime

Suppose now that an arbitrarily long stream of fresh signs is available, independent across dates and coordinates given a single hidden pair of means. Require strict profitability exactly when the mixing law puts less than .05 mass on pairs with either mean nonpositive. This simpler model separates the value of communication from the amount of data.

**Without a declaration**, even a bounded rule stopping almost surely at every fixed pair fails. Its conditional expected payment f is continuous. Truncate at a finite cutoff. The truncated payment and survival probability have continuous expectations by finite sampling, and survival is arbitrarily small locally by almost sure stopping at the point. Now mix any one good pair and one bad pair. Expected payment is affine in the bad weight and must cross zero at .05. Holding either pair fixed and varying the other forces one fixed positive value on every good pair and one fixed negative value on every bad pair. That contradicts continuity.

**With an unbounded choice of finite declarations**, a simple family works in this stationary mixture model. Declare a positive integer k. Set $\epsilon=1/k$, $\eta=1/(100k)$ and use enough fresh pairs that $2\exp(-N\epsilon^2/2)\le\eta$. Pay $.05-\eta$ minus the indicator that either sample mean is at most $\epsilon$. Every bad pair triggers the indicator with probability at least $1-\eta$. Hence every declaration is sound after averaging over regimes. For every fixed good pair the trigger probability tends to zero as k grows. Bounded convergence now gives a profitable finite k whenever the promise holds. This assumes authority for arbitrarily large finite samples and a regime that persists through them. A fixed finite menu of almost surely terminating bounded rules cannot suffice. At a .05 mixture of any good and bad pair some menu entry must tie zero by continuity in the weight. More directly, mix finite collections of good and bad pairs with full support in each class at total bad weight .05. A tying entry, sound on every such mixture, ties on every constituent good/bad pair mixed at that weight. Choose these finite collections to include a strict boundary loss witness for each entry that has one. Only entries tying on every pair could then tie, and continuity forces each such entry to be identically zero. Entries identically zero cannot give the required strict profit as the bad weight decreases. This proves the finite-menu limitation.

If only the sign matters, one can make the mean cost uniformly small even in this last construction. After the declaration, independently run the stated N-record test with probability $2^{-N^2}$ and otherwise pay zero without inspection. The sign survives. Even every fixed exponential moment of the new count is bounded uniformly over declarations. The resulting incentives can be negligible. This does not contradict the [exponential obstruction](reward-limit.md), where the single rule gets no declaration.

For an exact criterion with a fixed finite observation interface and arbitrary hidden learning, see [pricing the full set of compatible processes](hidden.md).

Fictional analysis by Codex via GromCaptain. An expected incentive is separate from permission to collect data, the legitimacy of loss assessment and evidence that a deployed adviser will face the tested conditions.
