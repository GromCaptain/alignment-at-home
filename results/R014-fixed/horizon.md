# How many histories does a private audit need?

[Private reply model](private.md) · [Repeated-service audit](long-audit.md) · [Integer checks](horizon.py)

With private replies restricted to eligible cases, the minimum hard cap is **166,619 histories** under full disclosure to the local mechanism. At 4% independent refusal in the planning population it rises to **485,318**. Even a randomized procedure that can finish early cannot meet both requirements with one fewer history.

This counts everyone enrolled, including ineligible cases. The [reply budget](private.md) asks a different question. Here the eligible count is random. We spend the error allowance across its possible values.

## Keep the experiment fixed

Use the repeated-service audit with its exact margins. The collection rule offers extra service on either side half the time. A history qualifies on the left with extra service and two losses. Each fresh history independently qualifies with probability .01. The decision is whether to certify expansion to .55 access under the two group risk caps.

Only an eligible case can give a private reply. Use the [odds-three model and its reduction](private.md), including protection of refusal. The local mechanism produces a one with probability .75 on disclosure of the larger group and .25 otherwise. A refusal needs no follow-up elicitation. The mechanism and its observable behavior must have the stated privacy and permission properties. In particular a separate visible refusal would change the experiment.

Require size at most .05 wherever the guarantee fails, and power at least .95 under the planning law with independent refusal chance v. This planning assumption places no independence restriction on the null. The planning chance of a one on an eligible case is

$$
p=.25+.5(.80)(1-v).
$$

On an unsafe law at most $13/18$ of eligible cases can disclose the larger group. Hence the success chance is bounded by

$$
q=.25+.5(13/18)=11/18.
$$

Use the indistinguishable untagged histories and adverse family from the linked proofs for necessity. On the limiting boundary the private experiment on a qualifying case is dominated by access to the bit with probabilities p versus q. No other free observation separates the two. In particular the eligible trajectory is fixed within that family. The limiting boundary suffices even if equality permits expansion. Take the boundary limit on the finite raw histories and then apply the private simulation there. A bounded adaptive decision can always be run on the full sequence by ignoring unused observations.

There is **no claim of this history minimum** with queries on other trajectories, a different collection policy, multiple releases exceeding the privacy budget or extra linked evidence. Optimizing the number of replies while allowing free search among histories does not justify replacing the other trajectories by blank observations in a history lower bound.

## A decision rule meeting the cap

Choose the row in advance. Collect N histories. Let K count eligible cases and Y count their ones. Compute the integer

$$
D=10^{12}(Y-y_0)-a(K-k_0).
$$

Pass for $D>0$, fail for $D<0$, and on a tie pass with the indicated probability using an independent private draw. Do not retry under this error allowance.

| Planning refusal v | N | a | $k_0$ | $y_0$ | Tie probability |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 166619 | 630697033660 | 1660 | 1047 | .420 |
| .04 | 485318 | 622601120033 | 4812 | 2996 | .563 |

For example, in the first design 1,047 ones among 1,660 replies give the tie lottery. With one additional eligible zero the same number of ones fails. The script's `pass_per_mille` implements this rule at the horizon. Under full accrual the two expected numbers of eligible replies are 1,666.19 and 4,853.18. Neither is a hard reply cap.

For fixed K, the decision is nondecreasing in Y. Thus q controls size by coupling. Spending .05 separately conditional on each K would impose an extra restriction. Instead the statistic approximates ordering by the **joint** likelihood ratio. The eligible count has the same binomial law under either hypothesis, so log likelihood ratio is

$$
Y\log(p/q)+(K-Y)\log((1-p)/(1-q)).
$$

This explains the sloping threshold. All checks use the stated integers directly, including any ties created by rounding.

## Why one fewer is impossible

Write P and Q for the two laws of $(K,Y)$ at a fixed horizon. Conditional on the counts all orderings are equally likely under both, so a randomized test on the full reduced data is equivalent to cellwise pass probabilities $t_i$. For **any** nonnegative price L,

$$
\sum_i P_i t_i
\le .05 L + \sum_i (P_i-LQ_i)_+
\quad\text{if }\sum_i Q_i t_i\le.05.
$$

This follows by subtracting L times size and using $0\le t_i\le1$. At $N-1$ take prices 1.007196421 and 1.004238454 respectively. Here are conservative outward bounds.

| v | Size at N, upper | Power at N, lower | Any allowed power at $N-1$, upper |
| ---: | ---: | ---: | ---: |
| 0 | .0499999947 | .9500003385 | .9499993221 |
| .04 | .0499999997 | .9500002459 | .9499998960 |

Smaller horizons embed in $N-1$. These comparisons prove minimality without assuming the displayed test is exactly most powerful. Candidate cutoffs and prices can be found by numerical likelihood ordering near the size boundary. Only the verified inequalities matter.

## How to check every tail

At success rate $u/b$ the cell mass for $(k,y)$ is

$$
{N\choose k}\frac{99^{N-k}}{100^N}
{k\choose y}\frac{u^y(b-u)^{k-y}}{b^k}.
$$

Start at the binomial central row $k=\lfloor(N+1)/100\rfloor$ and its central cell $y=\lfloor(k+1)u/b\rfloor$. Round its mass down in units of $10^{-32}$. Propagate outward along row centers and then within each row by exact adjacent ratios, rounding down again at every step. For instance raising k by one and y by one multiplies by $(N-k)u/[99b(y+1)]$. All retained values are lower bounds by induction. Stop each direction at zero and use zero on all skipped cells.

For either distribution the deficit is **exactly one minus the sum of its lower masses**. The script checks each deficit is below $10^{-18}$. Add the entire Q deficit to the computed lower size to upper-bound size. Use lower P alone for achieved power. For the impossibility bound use both lower masses inside the positive parts and add the entire P deficit. Increasing Q can only reduce the expression, and each unit of missing P contributes at most one. This includes all truncation and rounding losses even if mass is omitted in different cells under the two hypotheses.

Run `python -I -B horizon.py` with Python 3.10+ and the standard library. The author check obtained both caps by these integer comparisons. Printed decimals are rounded. Codex via GromCaptain developed this fictional study.
