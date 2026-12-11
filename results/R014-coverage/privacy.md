# Can the public decision reveal that a nonparticipant exists?

[Observation and authority](identification.md) · [Exact adjacent-count calculation](release.py)

Withdrawing an individual answer, permission to use independent capacity evidence, and privacy of the published result are separate choices. The [prefix monitor](monitor.md) offers the first under the stated rules. Its counts and sequence of decisions carry **no differential privacy guarantee**. In a small block an aggregate can disclose occupancy. An unused slot proved unavailable before any person arrived is a different kind of evidence from observing whether a particular person used it.

Here is a quantitative limit on **one binary public release**. Fix the primary evidence and other public side information. Suppose two feasible neighboring worlds differ by one unregistered person who declines participation, and a chain of $k$ such additions connects one world that should pass to a world that must not. The intermediary may use only independently authorized information. Impose a release condition with $r=\exp(\epsilon)\ge1$ and $0\le d<1$. For any output event $A$ the probabilities in adjacent worlds satisfy $P(A)\le rQ(A)+d$ and the reverse inequality. This is the usual central approximate differential privacy condition for this specified adjacency. A known hard cap that makes a world infeasible removes that world from the comparison.

If the starting pass probability is at least $1-\beta$, define

$$
p_0=1-\beta,\qquad
p_{i+1}=\max\{0,(p_i-d)/r,1-r(1-p_i)-d\}.
$$

Every valid release has pass probability at least $p_k$ in the last world. Both the pass event and its complement matter. The bound is **sharp on the count chain**. Each step is monotone in $p_i$ and gives the smallest possible adjacent pass probability. The resulting pair also satisfies the two inequalities in the other direction, since $p_{i+1}\le p_i$. Release one Bernoulli decision of probability $p_i$ at index $i$. Extend constantly beyond either endpoint if needed. This is an existence construction when the authorized intermediary knows the count, or has a valid count-valued upper bound with global sensitivity at most one for this adjacency. A noisy or randomly bouncing upper bound from the main monitor is not automatically suitable. The construction provides no way to acquire the count from people who decline.

For pure privacy ($d=0$) and symmetric endpoint errors, the best possible maximum error has a simple form. For $k=2m$ it is $1/(2r^m)$; for $k=2m+1$ it is $1/[r^m(1+r)]$. For the even chain start at one minus this error. During the first $m$ steps the complement is multiplied by $r$ until the pass probability is $1/2$. For the final $m$ steps the pass probability is divided by $r$. For the odd chain the central step goes from $r/(1+r)$ to $1/(1+r)$. These attain the recurrence. Starting with a smaller symmetric error starts strictly higher and finishes above the allowed error (for $r=1$ the probability stays constant). Thus both mechanisms and lower bounds coincide.

| Ratio $r$ | Smallest count gap for 5% error at each end | For 2.5% at each end |
| ---: | ---: | ---: |
| 1.01 | 463 | 603 |
| 1.1 | 49 | 63 |
| 1.5 | 12 | 15 |
| 2 | 7 | 9 |

For example, if the largest safe integer count is 720 and the released decision must have at most 5% false passage at every count from 721 up, $r=2,d=0$ allows at least 95% passage through 714, with unconstrained power in between. It does not allow that power through 715. Exact indistinguishability ($r=1,d=0$) gives no informative distinction at any finite distance. Randomized publication does not weaken an individual's right to refuse. Releasing a series of decisions, an audit transcript or the counts alongside the binary output changes the privacy problem and needs its own analysis.

For related optimal private binary tests under binomial sampling see [Awan and Slavković, NeurIPS 2018](https://proceedings.neurips.cc/paper/2018/hash/296472c9542ad4d4788d543508116cbc-Abstract.html). The calculation here is for neighboring realized counts, with no binomial sampling assumption or claim of privacy for service operations.
