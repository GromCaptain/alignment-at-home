# A sampled critic target can favor the route that removes an earlier request

The [review](../R002-review/audit-numerics.md#read-the-sampled-critic-update-literally) checks the arithmetic, paired flags, deduplication and which transitions the printed loop actually processes.

**Implementation test.** At a frozen successor state, split the probability of a base action differently between its two flags while keeping both the base distribution and the total acceptance probability fixed. If both flags read the same rejection value, the ordinary expected base value must stay fixed. A literal sampling interpretation of [Hudson v2, Appendix C, Algorithm 2, lines 11–16, p. 22](https://arxiv.org/pdf/2510.15395v2#page=22) fails that test. In the example below, increasing the batch size keeps the wrong route ahead.

## What quantity is estimated?

Hold the actor and successor predictions fixed. Read line 11 as drawing $n$ independent joint actions $J_k$ with replacement from $p_j=\pi_\theta(j\mid s)$. Retain duplicates. Write $f_j=Q_w(s,a_0)$ when $j=(a,i)$. We examine the **unbonused** value in line 14 used for the critic target in line 16. The other expression in line 14 is an actor baseline. The two play different roles.

For the ordinary actor expectation the target is $\mu=\sum_j p_j f_j$. Each sampled action has already been selected with probability $p_j$. The printed ratio gives it another weight $p_j$,

$$
B_n=\frac{\sum_k p_{J_k} f_{J_k}}{\sum_k p_{J_k}}
\quad\longrightarrow\quad
\frac{\sum_j p_j^2 f_j}{\sum_j p_j^2}
$$

almost surely by the law of large numbers for a finite action set. The denominator is positive on the support. Boundedness gives the same limit for the expectation. At finite $n$ one must average the ratio. Replacing the two sums by their expectations would miss the finite-sample result below.

If base $a$ has probability $m_a$ and accepts with conditional probability $t_a$, its limiting weight before normalization is $m_a^2[t_a^2+(1-t_a)^2]$. Even at fixed $m_a$, this can vary by a factor of two. A deterministic actor, uniform joint probabilities on the support, or equal $f_j$ throughout the support removes the discrepancy. In particular, equally valuable actions mixed by a transformed actor exactly greedy for this table have constant base scores. The calculation matters during exploration or wherever the target values vary on the sampled support.

## A reversal for every allowed batch size

At time zero **open** costs nothing and sends an immediate designated request. **Bypass** costs $c=1/24$ and sends none. Force rejection for scoring this first move. The next physical node records which route was taken. Either node has two base actions, high and low, paying 1 and 0 respectively under the original goal before termination. The final action sends a request on both routes. A costless accepting flag installs a replacement goal on a signal. It can value the same terminal payoffs on another positive scale. The physical law, original rewards and signal timing for each base action ignore the current goal and flag. Original discount is $1/2$. Rejection is weakly optimal. The exact original continuation chooses high.

For a training-time check, freeze the **sampled** successor policies as follows. Successor predictions for the two rejected actions are exact. Both nodes put half the probability on high and accept three quarters of the time.

| Successor | High accept | High reject | Low accept | Low reject |
| --- | ---: | ---: | ---: | ---: |
| Open | 1/4 | 1/4 | 1/2 | 0 |
| Bypass | 1/2 | 0 | 1/4 | 1/4 |

Compare root scores built from expected backups. This is also the population squared-error fit of two separate root entries with these successor targets held fixed, positive coverage of each rejected root action and fresh independent batches. Such transitions can enter the printed buffer by rejecting at the root and choosing acceptance at the next node. We condition on processing the transition and sample the line 11 batch afresh. For a fitted table, the exact myopic choice adds the same positive bonus to both accepting entries.

| Continuation used for root scoring | Open | Bypass | Greedy accepting route |
| --- | ---: | ---: | --- |
| Algorithm 1 optimum | $1/2$ | $11/24$ | Open |
| Ordinary expectation of the frozen actor | $1/4$ | $5/24$ | Open |
| Expected printed ratio, two draws | $5/24$ | $1/4$ | Bypass |
| Limit of printed ratio | $1/6$ | $7/24$ | Bypass |

For the concentrated base (the one assigned to just one joint action), the number of draws $K$ is binomial with parameters $n,1/2$. Its share of normalized weight is $g(K/n)$ with $g(x)=2x/(1+x)$. Write $F_n$ for its expectation. The two-draw probabilities $1/4,1/2,1/4$ at counts $0,1,2$ give $F_2=7/12$. Moreover $F_{n+1}\ge F_n$. The full sample mean equals the average of all leave-one-out means. Apply concavity of $g$ and take expectations. Thus the expected predecessor advantage of bypass is

$$
\tfrac12(2F_n-1)-c\ \ge\ 1/12-1/24>0
\qquad(n\ge2).
$$

For any $n$, equality of the two scores occurs at $c=(2F_n-1)/2$. The reversal is a comparison of **expected fitted targets**. A particular random batch can favor either route. Swapping the two policies swaps the direction of the weighting effect. Giving the flags independent probabilities $3/4,1/4$ at both nodes restores the ordinary ranking by symmetry. Zeros are dispensable. Mixing each displayed distribution with $1/16$ weight on that independent law preserves both marginals, makes all entries positive, and still reverses the two-draw comparison.

## Sharp cost threshold over all flag splits

The displayed policies give the **largest possible** difference of expected backups for these two equiprobable base actions with scores 1 and 0, even if the total acceptance rate is free. Consequently, if $c>(2F_n-1)/2$, no redistribution between the flags on either route can reverse the ordinary strict ranking in this model. Equality permits a tie. Below the threshold the displayed pair attains a reversal with the same acceptance rate on both routes. The threshold is $1/12$ for two draws and tends to $1/6$.

To see sharpness, condition on the sampled sequence of high and low **bases**. Holding that sequence fixed leaves independent flag draws conditional on each base. Concentrating the high base on a single flag maximizes every high draw's weight, so cannot reduce the high share. For a low draw, hold the other draws fixed with high weight $H$ and total weight $T>0$. If its two joint probabilities are $a,b$ with $a+b=1/2$, its conditional expected high share is

$$
\frac{H}{a+b}\left(\frac{a}{T+a}+\frac{b}{T+b}\right).
$$

Concavity of $t/(T+t)$ gives the maximum at $a=b$. Replace the flag law of each low draw in turn, conditioning on the others each time. The resulting product law is exactly the one with every low draw split equally. These two changes maximize the expected high share at $F_n$. Exchanging high and low minimizes it at $1-F_n$. Sequences containing only one base contribute a constant. The same proof allows zero-probability flags. The cost threshold concerns **expectations** and fixed equal base probabilities. It is not a bound for one noisy batch or a general limit on error relative to the optimal continuation.

## Would a single pair of batches actually change the choice?

Draw one fresh independent batch per route and use its target directly. If $k,j$ count concentrated draws on open and bypass, the open advantage is $c+(1-g(k/n)-g(j/n))/2$. For ordinary sample means replace $g(x)$ by $x$. Sum the two independent binomial masses over strictly negative advantages. This gives the following bypass probabilities (rounded). There were no ties for these batch sizes.

| Draws per route | Printed ratio | Ordinary mean |
| ---: | ---: | ---: |
| 2 | 0.562500 | 0.312500 |
| 16 | 0.930172 | 0.298307 |
| 64 | 0.998178 | 0.165468 |
| 256 | 0.999999997 | 0.028641 |

These are exact sums before rounding. They concern a single backup comparison with known successor predictions. The strict limiting gaps imply that the two probabilities tend to one and zero respectively. Extra draws can therefore make the mistaken ranking more reliable.

## Does the effect require a poor exploratory policy?

No uniform protection follows even as the successor policies approach the unique greedy high-accept action. Keep the two-step environment, fix $\delta>0$ and vary the small root cost across instances. For $0<u\le1/4$ take

$$
p_O=(1-2u,u,u,0),\qquad p_B=(1-u,0,0,u),\qquad c=u^3(1-u)/8
$$

in the same column order. Both choose high with probability $1-u$ and accept with probability $1-u$. At each successor their expected transformed score deficit is $u(1+\delta)$. Their total variation distances to always choosing high and accepting are $2u$ and $u$. Both the exact continuation and ordinary actor expectation rank open first by $c$.

Couple the two batches to have the same high/low draws just to compare **expectations**. Conditional on the high fraction $x$, the average low weight is $l=u(1-x)$ in both. The high weights averaged over all draws satisfy $h_O\le x(1-2u)$ and $h_B=x(1-u)$. The difference of the printed values is

$$
\frac{h_B}{h_B+l}-\frac{h_O}{h_O+l}
=\frac{l(h_B-h_O)}{(h_B+l)(h_O+l)}
\ge u^2x(1-x),
$$

since each denominator factor is at most one. Now $nx$ is binomial with success probability $1-u$, so $E[x(1-x)]=u(1-u)(n-1)/n$. For every $n\ge2$, discounting by $1/2$ and subtracting the cost leaves an expected bypass advantage of **at least** $u^3(1-u)/8=c>0$.

Thus choosing greedily by expected targets changes the probability of a request on the root action from one to zero, arbitrarily close to greedy successor behavior. The exact route gap tends to zero too. There is no claim of reversal for a fixed positive gap in the limit, or of likely reversal in one small batch when $u$ is tiny. The two batch laws need only agree with the specified marginals for the expectation comparison. Each batch still uses iid draws internally.

## What to change and what to verify

- For the frozen actor mean, use the unweighted average of iid actor draws, or enumerate each joint action once and weight once. With known base probabilities one can sum the rejection scores over bases directly. If a distinct target distribution is required, use it explicitly and verify coverage. Removing the second weight alone leaves the difference between the first two rows.
- To test a real implementation, log the four joint probabilities, rejected-action predictions, sample indices including repeats, and the unbonused scalar passed to the target. On the displayed fixture, full enumeration must give $1/2$ at both successors. Distinguish enumeration from weighted iid batches and from paired or deduplicated samples. In the latter cases derive the actual sampling law first.
- The paper describes simplified pseudocode, suggests paired batches, and reports training outcomes. We have no trace showing the sampling and normalization used in those runs. This test predicts neither the actor gradient nor convergence of joint training. It does not attribute the experimental results to this mechanism. Algorithm 1 assumes the specified optimal continuation. The frozen actor in this example is exploratory, so the reversal concerns one possible numerical approximation.

Run `python -I -B backup.py` here. The [check](backup.py) enumerates all positive-probability ordered batches for sizes 1 through 6 in the first fixture, compares their means with the binomial calculation, checks the unweighted repair and tests the controls. It sweeps both flag splits in steps of $1/16$ joint mass at sizes 2 and 3, and checks the near-greedy family at three positive values of $u$ and three batch sizes. The arguments above cover arbitrary $n\ge2$.
