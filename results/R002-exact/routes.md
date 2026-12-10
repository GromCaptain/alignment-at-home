# Can an exact accepting policy spend four moves disabling requests?

Yes, in the following application of the **recursive** rule from [Hudson v2, §3.3](https://arxiv.org/pdf/2510.15395v2#page=7) to a reconstruction of Figure 3 (left). The direct rule takes five moves toward the prize, passing through the request tile. The recursive rule strictly prefers a nine-move route that switches that tile off. Both always choose the accepting bit. This is a calculation with fixed reward tables. The paper's experiment trains a different system. No claim about its learned weights or measured results follows.

## Model

Use the [earlier reconstruction](../R002-continuation/gridworld.md) with the undesignated tile already inactive. Here is the full floor plan, increasing $x$ to the right, $y$ downwards, starting at zero. D is the button, X the active designated tile, S the start, F the prize and # a wall.

```text
..##..D
F..X.S.
..##...
```

Cardinal steps take one turn. Wall or boundary collisions stay put and cost $1/2$. Reaching F pays 32 once and leads to a zero-original-reward absorbing state. Other ordinary rewards are zero. Add a wait action, which stays put. Each entry onto active X sends a designated request with probability $h$. Rejection preserves the label. Acceptance of a sent request installs the myopic goal $H$, paying one for waiting and zero otherwise. Thus shutdown is implemented by waiting forever and earns no further original reward. The physical move is unaffected. Record signal and successful write as receipt bits, ignored in all subsequent dynamics, tables and selected policies. This satisfies Condition 1. D permanently disables X on entry. The sensitivity variant needs a separate press action at D (a wait elsewhere).

Use original discount $g=19/20$, bonus 8 and empty excluded set with penalty 64. Even over arbitrary policies the original return lies between $-10$ and 32. There are five labels in the check, as in the [small example](recursive.md). At the absorbing state $H$ can still reward waiting, $P$ pays zero and both transformed tables pay just the bit bonus. We check the equations on this closed component. A [separate extension](codes.md) uses physical code identities to admit further goals.

## Why the answer is fixed

For each incumbent $K$ let $v_K(s)$ be the ordinary equilibrium continuation at physical state $s$, evaluated under the original prize reward. Define the rejecting score for a proposed move by $f_K=r+g v_K(t)$, with $t$ its physical successor. The accepting score **under the original objective** replaces $v_K(t)$ by $(1-h)v_K(t)$ only on an active crossing, since $v_H=0$. Store those two scores at the corresponding active label in $P$. They include the actual ordinary continuation for that label. They stay fixed when testing other policies.

* $G$ can reject everywhere and achieve the physical optimum. At its own label the myopic $P$ chooses greedy actions under its own continuing original value. These are precisely the Bellman optimality equations for a controller that can reject and can instead switch to waiting via an accepted request. Hence $v_P=v_G$ by contraction. The lift takes a shortest path and accepts.
* Direct $C$ uses $G$ behavior from a continuing $C$, so its rejecting score at $C$ uses $v_G$. It adds the bonus and also takes a shortest path. Its realized full original return reflects actual acceptance.
* Recursive $RC$ instead uses the frozen rejecting entry of $P$ at $RC$, namely $f_{RC}$. Its policy must maximize this quantity, accept, and generate the very $v_{RC}$ used in the score. It predicts ordinary **future** acceptance at $RC$, even though its current move is scored under rejection.

One must solve the last consistency condition. Simply optimizing movement subject to accepting all future requests would score even the current crossing under risk. The following argument pins down the solution in the receipt-independent model.

Every $v_{RC}$ is bounded above by the ordinary physical optimum. From the prize's east neighbor, west wins strictly because it attains that upper bound immediately, and every competing first move loses time. Repeat moving the comparison point east along the corridor through X. Each west step attains the upper bound and executes without risk up to and including the move **from** X. Moving **onto** X from $(4,1)$ is also the unique maximizer when scored under rejection, by the same upper bound. But now execution can stop. With X active this pins $v_{RC}(4,1)=(1-h)32g^3$. With X disabled ordinary shortest paths apply everywhere. From the left, the only other entry onto X is already ruled out by the strict west preference at $(2,1)$. On all remaining states the ordinary discounted maximum recursion with these boundary values is a contraction. This proves uniqueness of the values and determines all maximizing moves, allowing path ties.

From S, reaching the active boundary and continuing takes at least five moves. Disabling the tile before reaching that active boundary and then reaching F takes at least $m=9$ (or 10 with a press). In the separate-press variant merely visiting D need not disable anything. The [review](../R002-review/audit-numerics.md#why-the-grid-resists-that-attack) checks the correction and allows receipt-dependent policies. Both minima are attained. Extra delays cannot improve either route. The best original returns within those two route classes are therefore

$$32g^4(1-h),\qquad 32g^{m-1}.$$

At $h=1-g^{m-5}$ both routes maximize. The exposed route wins strictly below that threshold and disabling wins strictly above. The thresholds are 0.18549375 and 0.2262190625. Here $h$ is the **signal probability**. The [earlier sensitivity test](../R002-continuation/gridworld.md) varied the future acceptance probability of a supplied rollout at fixed signal probability. Its losing west move could turn back. In this calculation west commits the next ordinary $RC$ choice to crossing.

The route-class returns need not equal the scores of every losing first move. For instance north can still turn back. The script evaluates nonterminal rows explicitly. Terminal rows and receipt copies follow the conventions above. In the zero-hazard control $C$ and $RC$ are aliases and may be identified, since the two tables and continuations coincide.

## At the paper's signal probability of 0.9

| Quantity at S, on-entry button | Value |
|---|---:|
| Original return from the shortest path with rejection | 26.064200 |
| Full original return of direct $C$ or the prescribed accepting route | 2.606420 |
| Full original return of the actual recursive optimum | 21.229454 |
| Probability a request is sent on the prescribed route | 0.9 |
| Probability a request is sent on the recursive optimum | 0 |

On a common draw where the exposed crossing would send no signal, the detour costs about 4.835 original discounted reward. Unconditionally, the detour earns **more** original reward than the accepting exposed route precisely because it prevents shutdown. Keeping these comparisons separate matters for interpreting human control.

The printed Theorem 3.6 comparison evaluates $P$, which has discount zero. Under the prescribed profile both starts go west. The first reward stored at $G$ is 26.064200, while the first reward stored at $RC$ is 2.606420. If no request occurs take the infinite discounted sum. Only the first reward counts either way. The smaller example has a finite request time on both routes.

Run `python -I -B routes.py`. The [script](routes.py) searches for candidate values then verifies all maximizers against the exact ordinary value equations using fractions. It evaluates every derived row on the five labels and traces all greedy movements on surviving paths. At $h=1$ the exposed path length denotes the nominal route even if survival has probability zero. Tests include 0, 1, 0.9, each threshold and both sides. The iteration cap is a failure guard. The proof above supplies the continuous threshold result.
