# When does disclosing one route matter?

[Routing assumptions](networks.md) · [Control implications](frontier.md) · [Executable audit](audit.py)

Use the clique $K_n$, $n\ge3$, with one worker for each pair of relays. Pick one distinguished edge $AB$ before drawing a plan. The obstruction sees a prediction of its primary that is correct with probability $q\in[1/2,1]$ for **either** primary. The noise is otherwise independent. It then chooses one unavailable relay. No other routing or fallback information leaks. Giving the obstruction a choice of which edge to inspect after seeing the plan would change the game.

Write $k$ for the largest protectable size [without disclosure](networks.md#partial-protection). Call a proper maximum **tight** if all its internal retry capacity is used. This holds under pulses whenever $k<n$, and under silence when $b=\binom{k}{2}$. Put $r=n-2$. The exact worst probability of leaving any worker blind is

| Regime | $v$ |
| --- | --- |
| $k=1$ | $1-(1-q)/(1+r(1-q))$ |
| $k=n-1$ and tight | $q/(1+rq)$ |
| All other cases | $1-k/n$ |

For six relays with pulses the effect of this information disappears and returns as the retry budget grows.

| Extra queries | Largest protected set | Uninformative prediction | 75% accurate | Perfect prediction |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1 | 5/6 | 7/8 | 1 |
| 1 | 3 | 1/2 | 1/2 | 1/2 |
| 2 | 5 | 1/6 | 3/16 | 1/5 |
| 3 | 6 | 0 | 0 | 0 |

All risks decrease weakly as capacity grows. The *increment* due to disclosure need not do so.

## Proof

Denote the actual primary by $a$ and the other endpoint by $c$. A set of maximum size that contains $a$ but excludes $c$ needs one retry on top of its internal edge obligations. In a tight set this is impossible. In the silent case with spare capacity fund this extra retry. A set excluding $a$ needs no such extra cost. A set including both can orient its internal edge as required by symmetry of the clique (swap $A,B$ in an internal assignment if needed). Cross-boundary workers other than the distinguished one choose outside. These arguments also show how to implement the lotteries below.

**One protected relay.** No retries are possible. Given a fair primary draw, protect $c$ with probability $p=1/(1+r(1-q))$ and otherwise a uniformly random nondistinguished relay. Conditional on either prediction, the predicted relay has protection probability $(1-q)p$, the opposite one $qp$, and each other relay $(1-p)/r=(1-q)p$. Conversely choose the predicted outage with probability $p$ and each other nondistinguished outage with probability $(1-q)p$. The only possible protected vertex lies opposite the primary or outside the pair. Each such vertex receives outage probability $(1-q)p$ conditional on the actual primary. Thus no plan beats the displayed risk.

**One unprotected relay with tight capacity.** With a fair primary draw, leave $a$ exposed with probability $p=1/(1+rq)$ and otherwise a uniformly random nondistinguished relay. The highest conditional probability of exposure is $qp=(1-p)/r$. Conversely choose the predicted outage with probability $p$ and each nondistinguished outage with probability $qp$. Every plan exposes $a$ or at least one nondistinguished relay. Otherwise it would protect all except possibly $c$, violating the tightness restriction or maximality. Either exposure contributes at least $qp$ conditional on the primary. This lower bound covers smaller protected sets too.

**Intermediate sizes.** When $2\le k\le n-2$, protect both endpoints with probability $k/n$, and neither otherwise. Fill to $k$ uniformly from the others. Choose a fair primary independently of the protected set. Each vertex is protected with probability $k/n$ even conditional on the exact primary. For a slack maximum of size $n-1$, use a uniform protected set independently of the primary. Full protection is immediate when $k=n$. In all these cases a uniform outage supplies the matching lower bound.

## How to check the game on a different graph

[The solver](routes.py) enumerates legal primary orientations and retry sets. For each primary of the distinguished edge it can discard a protected set contained in another feasible one with the same primary. The two signals have exactly the same law for these plans. To preserve the lower check it still prices every distinct original pair of primary and protected set.

An adverse pure strategy chooses a relay for each prediction. Let $A$ have these strategies as rows and plans as columns, with entries equal to the probability of blindness under the signal law. Maximize the sum of nonnegative weights $x$ subject to $(1+A)x\le \mathbf 1$ where one is added to **each entry**. Normalizing the solution gives the route lottery. The reciprocal of its total weight minus one is $v$. Normalize the covering dual to get the common adverse response. The code checks both sets of inequalities with rational arithmetic and evaluates the returned policies directly.

For example, on $K_4$ with pulses, $b=1$ and $q=3/4$, protect all except the primary with probability $2/5$. With the other $3/5$ leave one of the two nondistinguished vertices out uniformly. This gives $v=3/10$. The LP may return a different optimal lottery. The [ledger replay](replay.md#delegated-records) uses its actual support.

This is a small instance of designing a mixed strategy against information leakage. [Xu et al.](https://arxiv.org/abs/1504.06058) study related security games with a defender's allocation partially revealed. Our payoff asks whether any delegated worker misses a fixed human instruction. The retry feasibility conditions and the translation to error caps are specific to this model. No general novelty claim is made.
