<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Numerical checks of the common-write identity

Run `python -I -B identity.py` in this directory. The [script](identity.py) uses standard-library fractions. It checks a Bellman identity motivated by [Hudson v2, Algorithm 1](https://arxiv.org/html/2510.15395v2#S3), including transitions that can revisit a written goal indefinitely. Here $C$ names the label whose policy is overridden. These tests do not require its reward to equal the output of Algorithm 1. The separate [reinstallation example](grounding.md) checks that extra condition.

## Two ways to compute the difference

Map $(x,C)$ to $(x,G)$ and leave other states unchanged. Call this map $n$. Given an ordinary policy $\pi$, set $\hat\pi(s)=\pi(n(s))$. Evaluate both under the same basic reward for $G$ and discount $\gamma$. Write $V,Q$ for ordinary values and use hats for the alternate values.

The first calculation solves the two discounted policy systems separately. For every forced first action it subtracts $Q(n(s),a)$ from $\hat Q(s,a)$. The second reconstructs each common write mass $w(x,a;y,j)$ from an incumbent other than $j$. It checks that every other off-diagonal entry agrees, and that subtracting the write mass from the diagonal leaves the same nonnegative persistence mass $\rho(x,a;y)$ for every incumbent.

Let $h(y)=V(y,G)-V(y,C)$. Only a common write to $C$ separates the normalized successor from its ordinary counterpart under a shared action. The script therefore uses a new immediate term

$$b(s,a)=\gamma\sum_y w(x,a;y,C)h(y).$$

It solves a third discounted system with this term and $\hat\pi$, using the original transition kernel. It compares all resulting state and action values with the differences from the first calculation, and checks the Bellman residuals directly. This includes shared writes from other labels and excludes persistence at $C$.

## Inputs and checks

The discount is $1/2$. At either side node $L,R$, any move stays there with the same label by persistence with probability $1/2$. Common writes install $C$ there with probability $1/4$, $G$ there with probability $1/8$, and $H$ at the middle node $M$ with probability $1/8$. From $M$, each action sends equal mass to the two sides. Conditional probabilities of writing $C$ on $(L,R)$ are $(1,0),(0,1),(0,0),(1,1),(1/2,0)$ for actions $a,b,c,d,e$ respectively. Remaining mass writes $G$.

On either side, $a$ earns one and other moves earn zero. At $M$, $d$ earns $1/10$, $e$ earns $-1/24$ and other moves earn zero. Add $\gamma\phi(y)-\phi(x)$ to each transition reward, with $\phi(L,R,M)=(0,1,-1)$, to exercise dependence on the next environment.

* **Equilibrium.** Every label chooses $c$ at $M$. On both sides $G$ chooses $a$ and $H$ mixes $a,b$ equally. On $L$, $C$ chooses $b$, and on $R$ it mixes $a,b$ equally. The script verifies optimality for each active label. The auxiliary myopic goals reward $b$ at $L$ only ($C$), or nothing ($H$). Here $h(L,R,M)=(4/3,2/3,0)$. At $M_G$, action $c$ has no immediate write to $C$ yet gains $2/17$ in the alternate evaluation. Actions $b,e$ gain the same $29/102$, preserving their strict gap. The gap $Q(d)-Q(c)$ switches from $-2/5$ to $1/10$.
* **Signed stress test.** On $R$, change $G$ to $b$ and $C$ to $a$. The resulting profile is suboptimal for $G$. Now the two side values of $h$ have opposite signs. At $M_G$, $a$ gains $1/3$ and $b$ loses $1/3$. For $d$, separately accumulated positive and negative contributions are $7/17$ and $-7/17$.

The qualification about optimality matters. At a $G$ equilibrium one can compare with taking the ordinary $C$ action distribution for one step. Shared writes cancel, giving $h\ge\gamma\rho_{\pi_C}h$, where the subscript averages persistence over those actions. The nonnegative discounted inverse gives $h\ge0$. Every individual discrepancy is then nonnegative. Differences *between actions* can still have either sign.

Negative controls count a persistent landing as a write, perturb an off-diagonal destination while holding physical marginals fixed, and add an incumbent-dependent reward. The last modification breaks the identity until the omitted immediate reward difference is included.

## Can reachability alone identify positive corrections?

For the equilibrium checks, the graph calculation takes the ordinary maximizing sets as given. It first marks nodes where the $C$ distribution gives positive mass to a strictly suboptimal $G$ action. It propagates those marks backwards along positive persistence edges under that distribution. For $0<\gamma<1$, exactly those nodes have $h>0$. Indeed the gap satisfies the persistence recursion with the nonnegative one-step imitation loss as its immediate term.

The second search marks common writes to $C$ landing at a marked node. It tests reachability of such a write on the forced first move itself or later along positive-probability alternate policy paths, including ordinary persistence and all writes. This characterizes positive action corrections by the same nonnegative-series argument. Both searches are compared with the independently solved values.

An extra control moves the persistence edge from $R$ to $L$, makes $C$ choose $a$ at $R$, and gives $c$ at $M$ an incumbent-preserving self-loop with an extra reward of 2. Now only $L$ has immediate imitation loss, but $R$ also has positive $h$. At $M$, always taking $c$ has zero correction, while forcing $d$ first has a positive correction. Across the 45 state-action pairs the graph identifies 42 positive corrections in this control and all 45 in the original equilibrium example.

Original project AI calculations and code. Research writing is CC BY 4.0 and software is Apache-2.0.
