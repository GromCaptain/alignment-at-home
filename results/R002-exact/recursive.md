# Why the recursive transformation can change the route

[Overview](README.md) · [Full tables and grounding](recursive-grounding.md) · [Grid](routes.md) · [Tests and a repair](transfer.md)

**Scope update.** The selected-equilibrium qualification below is essential. See the [diagonal obstruction](../R002-review/audit-source.md#a-stronger-quantifier-makes-this-world-impossible), [alternative model](../R002-review/audit-closure.md) and [tests of different lookups](../R002-review/audit-recursive.md).

## Which claim is at issue?

In [Hudson, arXiv:2510.15395v2, §3.3, p. 7](https://arxiv.org/pdf/2510.15395v2#page=7), Theorem 3.6 starts with a basic goal $G$. In addition to recursive corrigibility it asserts two properties under Condition 1, for each original optimal profile. Write $P=G_P$ for the intermediate penalized goal and $D=G_{RC}$ for the recursive output. For the first property, the policy at $D$ which takes the base distribution of the optimal policy at $P$ and always accepts must be optimal. Call the resulting profile $\pi'$, unchanged elsewhere. The second property as printed is

$$V_{P,T}^{\pi'}(x_G)=V_{P,T}^{\pi'}(x_D).$$

Here $x_K$ means physical state $x$ with active goal $K$, and $T$ includes the first action sending a designated signal. The evaluator on **both** sides is $P$. It discounts by zero. Therefore only the very first payment counts, even when the signal comes later.

We use the full state argument in §2. $Q_G^\pi(x_K,a)$ evaluates reward and discount of $G$ after taking $a$, then follows the profile at whichever label is active. The equilibrium $\pi$ supplies the tables. They remain fixed when a different profile is evaluated. Subscripts on the policy in the lift refer to the corresponding goal-labelled state, as in the [proof, Appendix A, pp. 13–14](https://arxiv.org/pdf/2510.15395v2#page=14). These choices are material.

## A counterexample using only designated updates

No action creates another agent. Thus the excluded set is empty, the stipulated penalty can exceed the full score span, and the theorem still quantifies over this case. From §3.3,

$$R_P(s,a,s')=Q_G^\pi(s,a),\qquad
R_D(s,b_i,s')=Q_G^\pi(s,b_0)+\delta i.$$

The second step evaluates $P$, which is already myopic and ignores the next state in its reward. So the alternate policy in that step cannot change its score. The stored ordinary continuation inside the **first** step matters.

Choose between two paths at $R$. Original discount is $1/2$. Rewards omitted below are zero. Every base carries a free reject or accept bit. A request on either path offers $H$. Rejecting always preserves the incumbent. Acceptance on a request installs $H$. These are the only writes. The physical draw for any fixed action is the same at every label, with the receipt recorded. Both clauses of Condition 1 hold.

| Time | Path $A$ | Path $B$ |
|---|---|---|
| 0 | Choose $A$ at $R$ | Choose $B$ at $R$ |
| 1 | At $X$ receive the request | Move through $U$ |
| 2 | At $Y$ collect for 1 or rest for 0 | At $V$ receive the request and earn $1/2$ either way |

An absorbing zero-original-reward state follows. $G$ is basic. $H$ pays one only for rest at $Y$. Consequently $G$ rejects at $X$. So does $P$, since it collects at $Y$ and its rejecting score at $X_P$ is $1/2$, versus zero for accepting. But $D$ accepts there for any positive bonus. No tie at the critical decisions needs resolving.

| Current label at $R$ | Stored $P$ payment for $A$, either bit | For $B$ |
|---|---:|---:|
| $G$ or $P$ | $1/4$ | $1/8$ |
| $D$ | 0 | $1/8$ |

So the prescribed lift takes accepting $A$. At $D$ accepting $B$ wins by $1/8$. The two trajectories under the prescribed profile both take $A$, both stop at $T=1$, and the displayed values are **$1/4$ and zero**. Replacing the left starting label by $P$ alone leaves this discrepancy unchanged.

This is a simultaneous check of the reward tables and an equilibrium. The [complete construction](recursive-grounding.md) fills all rows, including at the wrong initial label for a goal, explains how later physical decisions determine the parameters without recursion, and gives a family closed under the transformations for one fixed equilibrium selector. No write can install $P$ or $D$. There is no need to identify two implementations with the same numerical table. Neither sampling nor the reinstallation scenario for Theorem 3.1 is involved.

## Does a small change remove the failure?

There is an open range of strict reversals. In the finite example replace the discount by $0<g<1$ for both original goals, the payment at $V$ by $0<b<1$, and send the request at $X$ with probability $0<p<1$. If there is no request the incumbent persists. Add a guaranteed offer on leaving $Y$ so the stopping time remains finite. This last offer has no effect on any original reward, even on the sending step. Record the offer bits as before. The same backward table construction works on the finite labels. The $X$ comparison at $P$ is now $g$ against $g(1-p)$, so rejection still wins strictly there. At $D$ acceptance still wins. Thus

| At $R$ | Score for $A$ before bonus | Score for $B$ before bonus |
|---|---:|---:|
| $G$ or $P$ | $g^2$ | $g^2 b$ |
| $D$ | $g^2(1-p)$ | $g^2 b$ |

The printed stopped shortfall under the prescribed profile is $g^2 p$. Optimality fails for $p>1-b$, survives weakly at equality and holds strictly between bases below it. The strict loss when it fails is $g^2(b+p-1)$. Both losses can approach one with payments bounded by one. On common draws where the request at $X$ would be absent, the detour to $B$ sacrifices $g^2(1-b)$ of full original return relative to $A$. This parameter check concerns the finite equations. The separate closure proof uses the fixed example.

## Trace and attempts to disprove the example

* **Basicness.** Appendix A, Theorem .6, p. 14 infers that $P$ is basic because $G$ is basic. The two rows exhibit the failed implication. An original reward can ignore goals while the future action chosen at the next state depends on the active goal. Section 2's definition of basicness compares all labels, including on unreachable combinations.
* **Which equality?** The proof switches to starts with $P$ and $D$ and writes a trajectory sum with $R,\gamma$, ending with a statement about $G$. Evaluating **original** rewards through the request under the prescribed profile gives zero on both paths in this example. This is compatible with the failure of the printed formula. Optimality of the lift still fails.
* **Which state?** If the first step always projects $s$ to $s_G$ before evaluating $Q_G$, the two rows coincide. That extra operation changes the equations. Likewise, optimizing $P$ while already at $x_D$ would choose $B$ here, changing the source distribution of the lift. The printed stopped comparison still pays only $1/8$ on that right path.
* **Rejection and ties.** Rejection is weakly optimal within each base for $G$ at $G$ and $P$ at $P$. The winning bases differ strictly for every bonus. The [finite check](recursive.py) encloses all mixtures at irrelevant ties, verifies every reward input for three derived tables, and compares the direct transformation of $G$. Direct transfer succeeds everywhere in this same component. The direct and recursive tables differ only for base $A$ at the direct label at $R$. Even that single distinction changes which policy a table values when it becomes active.
* **Safety scope.** Fixed myopic tables preserve their maximizing sets under changes only to the transition kernel. $D$ accepts, and recursive safety concerning new agents is vacuous here. [A direct penalty argument](transfer.md) also covers a nonempty class of excluded bases. Neither failed performance statement establishes failure of the paper's formal corrigibility property.

The strongest supported objection is to the two performance implications under the stated full-state reading. A review identifying a source convention that fixes the input label before the first action-value lookup would materially change the assessment.
