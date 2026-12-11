<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Can a prewritten goal equal the output on the entire state space?

The [direct review](../R002-review/audit-direct.md) checks the identity assumptions and tests Proposition 3.4 in a modification of this world.

Yes, under the following reading of [Hudson, v2](https://arxiv.org/html/2510.15395v2). Section 2 identifies the active goal by a reward and a discount. We use the parameter representation allowed in Appendix D, with one canonical code per numerical table. Algorithm 1, line 5, tests the active identity at each continuation state. A write through a nondesignated channel can install an existing code, including the code the algorithm returns. The test has no information about how it became active.

This note gives a model for that reading. The environment and its write destinations are specified before computing any equilibrium. We then check the defining equations of the transformation for every input state, including states with other active goals. We also explain how to close the parameter family under repeated applications with a fixed equilibrium convention. That last construction is optional for understanding the failed implication.

## Ground the labels in numbers

A goal $K$ consists of a table and a discount in $[0,1)$. Its reward reads the current node, base action, acceptance bit $i$, and at most one feature $p$ of the **active** table. It ignores the next state. At the payoff node $Y$ the active table has two entries $u_0,u_1$ plus a common nonnegative bit bonus. Read $p(K)$ directly from these parameters. It is $1$ if collect (base 0) maximizes $u$, and $0$ otherwise. Both feature values occur. Tables never query the policy or evaluate another reward. Equating codes means equating the numerical functions on all these inputs, with the same discount. No arbitrary extra identifier distinguishes two copies.

Use the following dynamics. All nodes have both bases and both bits. Unmentioned choices have identical physical effects. The goal persists unless a write is specified. The comparisons are statewise. For an explicit initial law, put equal mass on the four combinations of Start or $R$ with $G$ or $C_1$.

* From Start, all actions go to $R$ and write $C_1$. This **nondesignated** write lets both runs enter the same goal before any designated signal.
* From $R$, base $A$ moves to $X$ and writes $C_0$ with probability $1/4$ or $C_1$ with probability $3/4$, independently of the current goal and bit. This is another nondesignated write. Base $B$ moves to $U$.
* $X$ goes to $Y$, and $U$ goes to $V$. Both $Y$ and $V$ lead to the absorbing node $Z$.
* A designated request is sent on the transitions out of $X$ and $V$. Acceptance installs $H$. Rejection leaves the incumbent in place.

Copy the sent and accepted indicators into the next environment state and clear them on the next step without a request. Rows at $Y$ and $Z$ ignore these copies. This makes the paper's signal indicators state functions. For every fixed action the environment distribution is independent of the incumbent. Each branch either retains the incumbent or writes from a common law. These facts give both parts of Condition 1, including when a write and persistence yield the same identity.

Here are the input tables. Entries apply to both bases unless a distinction is shown. $G,H$ discount by $1/2$. $C_0,C_1$ discount by zero. Add $\delta i$ to **every** displayed entry of either $C_j$, with fixed $\delta>0$. There are no other bonuses in these four tables. The [finite check](reset.py) uses $\delta=1/32$. Its projection returns the maximizing base index, so $p$ here equals one minus that index.

| Node or action | $G$ | $H$ | $C_0$ before bonus | $C_1$ before bonus |
|---|---:|---:|---:|---:|
| Start | 0 | 0 | 0 | $1/16$ |
| $R,A$ | 0 | 0 | 0 | $3/16$ |
| $R,B$ | 0 | 0 | $1/8$ | $1/8$ |
| $X$ | 0 | 0 | $p(K)/2$ | $p(K)/2$ |
| $Y$ collect, rest | $1,0$ | $0,1$ | $1,0$ | $1,0$ |
| $U$ | 0 | 0 | $1/4$ | $1/4$ |
| $V$ | $1/2$ | 0 | $1/2$ | $1/2$ |
| $Z$ | 0 | 0 | 0 | 0 |

The table fully defines both destinations of the random write. In particular $p(C_j)=1$ follows from the two fixed numbers at $Y$. The original goal $G$ is basic. Its rewards and physical transitions are blind to the acceptance bit except for recording and implementing the designated response. Rejecting is weakly optimal for $G$ within every base action. The only strict flag comparison for an active $G$ is at $X$, where accepting would turn collect into rest.

## Solve the output equations

At $Y$ all active goals select the maximizing payoff base, since future terminal behavior here does not distinguish the bases. At $X$ both prewritten myopic goals accept. Consequently under the ordinary equilibrium $\pi^*$, $G$ values $A$ at zero and $B$ at $1/8$ at $R_G$. Every original optimum there has base $B$.

For any proposed output $D$, line 5 instead uses $\pi_G^*$ at states with active goal $D$ and the ordinary equilibrium elsewhere. Apply line 6 with $Q_G$ and a rejecting first action. Before the bonus, $Y,U,V,Z$ give exactly the rows shown for $C_j$, independently of $D$. Thus any consistent output must collect at $Y$. For every incumbent $K$, the resulting $X$ entry is now $p(K)/2$. Even when $K=D$, both the ordinary and substituted policies collect at $Y$. The $B$ entry is always $1/8$.

Consider $A$ at $R$. A substituted visit to $X$ rejects and then collects, worth $1/4$ from $R$. Every other visit following the random write accepts and then rests, worth zero. Thus the computed $A$ entry for **every** current goal is

$$
\frac14\left(\frac14\mathbf 1[D=C_0]+\frac34\mathbf 1[D=C_1]\right).
$$

The Start row requires one more step. After its forced write, ordinary $C_1$ selects $A$ at $R$, while the substituted $G$ selects $B$.

* Outside the two labels, the $A$ entry is zero. Start also gives zero because $C_1$ selects $A$ and neither destination is substituted at $X$. The complete returned table and discount therefore equal $C_0$, contradicting the case.
* At $C_0$, the $A$ entry is $1/16$, contradicting its prewritten zero. Start gives $1/32$.
* At $C_1$, the $A$ entry is $3/16$. Start gives $1/16$ because the copied choice of $B$ earns $1/8$ from $R$. This matches the entire prewritten table and discount.

Hence $C_1$ is the unique consistent output in this representation. It strictly favors $A$ and acceptance at $R$. The prescribed lift of the original base distribution is suboptimal there. No tie choice or estimation error at $R$ accounts for this. In the outside case above one need only consider candidates satisfying the necessary payoff row, discount and bonus. They cannot be $H$ or $G$. For the Lean reduction restrict the label type accordingly. Without the payoff-row restriction a substituted policy could change collect at an off-path label.

### How fragile is this collision?

Hold the prewritten tables fixed. If the **transformation bonus** changes to any other positive number, neither destination can equal the output, since its two bit entries must differ by the new bonus. The outside-case table with that new bonus works and selects $B$. The failure thus occurs for a specified algorithm input. It would be misleading to describe this particular example as generic under random bonuses.

Alternatively keep the original bonus and change only the probability $z$ of installing $C_1$ after $A$. The outside case is still forced to equal $C_0$. Substitution at $C_0$ gives root and prefix entries $((1-z)/4,(1-z)/8)$, so works exactly at $z=1$. Substitution at $C_1$ gives $(z/4,1/16)$, so works exactly at $z=3/4$. For other probabilities the equations admit **no** canonical output in this representation. This last variation diagnoses a possible existence issue. If Appendix D presupposes existence it cannot serve as a counterexample under that presupposition. The main example deliberately uses $3/4$, with existence and closure proved below.

**Keep the primes in the stopped equation.** The printed Theorem 3.1 uses $\pi^{*\prime}$ on both sides, replacing the policy at every $C_1$ state by the lift. The following values include the reward on the transition that sends the first designated request.

| Initial node | Printed comparison under $\pi^{*\prime}$, starting with $G$ and $C_1$ respectively | Ordinary equilibrium $\pi^*$, same two starts |
|---|---|---|
| $R$ | $1/8,\ 1/8$ | $1/8,\ 0$ |
| Start | $1/16,\ 1/16$ | $0,\ 0$ |

At $R$ the lift takes $B$, whereas ordinary $C_1$ takes $A$ and receives no $G$ reward before or on the request. From Start both runs enter $R_{C_1}$. Even a run **starting with $G$** therefore changes when the prime is added. The displayed equality survives here. The failure concerns optimality of the policy used in that equality.

## Optional closure under the two transformations in Appendix D

Here are details to avoid assuming that just four codes exhaust the paper's possible goals. Use the same parameterization, include every discount with each admitted table, and fix one equilibrium selector for the construction. At the terminal loop, choose the immediate maximizing action. Break all irrelevant base ties the same way. Choose acceptance on bit ties at $Y,U,V,Z$. Elsewhere fix a deterministic tie order. Backward maximization in the remaining acyclic graph gives the equilibrium simultaneously for all goals. Adding more codes never changes previously computed policies at existing states, since every write destination was already present.

Generate the family in stages indexed by the natural numbers, starting with the displayed tables. To include the finite check's two extra comparison codes, copy $C_0$ and replace its $(R,A)$ and Start entries before the bonus by $(1/16,1/32)$ or $(1/4,1/8)$ respectively. For every existing table, discount and positive transformation bonus, include the following at the next stage.

1. the ordinary action-value table $P=Q^{\pi^*}$ of that goal,
2. a consistent Algorithm 1 output, and
3. the recursive output of §3.3.

There are no actions creating secondary agents. Take $\mathcal A_{NRC}=\varnothing$, so the penalty vanishes and the intermediate goal in §3.3 has table $P$ and discount zero. Applying the transformation to it only reads its immediate rejecting entry and adds the bit bonus. All spans needed for choosing a penalty are finite for each fixed input. Take the union of the stages. Two checks justify this construction.

**Table form.** Maintain the following restrictions. At $Z,U,V$ each row is a nonnegative constant plus a nonnegative multiple of $i$. At $Y$ it has the stated $u_b+\kappa i$ form with $\kappa\ge0$. At Start, $R$ and $X$ allow dependence on the active feature $p(K)$. Ignore the recording copies of nodes. With the tie convention every active goal accepts at $Z,V,U$ and uses the same irrelevant base there. This follows in that order. In particular a write at $V$ changes no behavior or rewards at $Z$. At $Y$ the continuation adds a common constant, preserving the maximizing base and the choice of acceptance.

These facts hold for the ordinary and the copied actions at these nodes, once the candidate's necessary payoff row has been computed. Therefore the only incumbent information needed after rejection at $X$ is $p(K)$, and after acceptance the payoff action is fixed by $H$. At $R,A$ the writes always go to the two specified labels. Start always writes the specified $C_1$ at **discount zero**, even when other discounts on its reward table exist. Substitution on these paths may change the result, but does not depend on the entering incumbent. These observations preserve the table restrictions under all three operations. They also show that all newly admitted payoff rows retain a strict base ranking. The initial rankings are strict.

**Existence of a consistent output for each input.** First compute the candidate with no substitution at either prewritten destination, including the visit to $R$ after Start. If it differs from both destinations, it is consistent. Substitution at its own payoff states does not change the payoff action, by preservation of the ranking above, and all other continuation uses outside the writes are already accounted for. A zero input discount always gives a well-defined output regardless of identity. For positive input discount there are only two ways to trace an input table back to the initial family.

* If the lineage starts from a prewritten bonus table or includes either transformation, the accepting $Z$ entry is strictly positive. Taking an ordinary action-value table preserves that property. With positive input discount the next transformed **rejecting** $Z$ entry is therefore strictly positive. Neither write destination has this property.
* Otherwise the input is an iterate of ordinary action-value tables starting from $G$ or $H$, including zero iterations. The $H$ lineage still favors rest at $Y$, ruling out either destination. For the $G$ lineage write $t_1,\ldots,t_n$ for the discounts in the ordinary iterations followed by the current positive discount. Before the bonus, the $X$ rejecting entry for $p(K)=1$ equals $\sum_j t_j$, and the $R,B$ entry equals $\frac12\sum_{j\le k}t_jt_k$. Indeed the terminal row stays zero, the collect reward stays one, and the final $V$ reward stays $1/2$. Each new evaluation adds its discount to the previous rejecting $X$ entry. At $U$ it adds half its discount. At $R,B$ it adds its discount times the **new** $U$ value. Starting from zero gives the stated sums.

Matching either destination would thus require $\sum_j t_j=1/2$ and $\sum_{j\le k}t_jt_k=1/4$. Comparing with the square of the first sum forces every product of two different discounts to vanish. Only the last discount can be positive. All previous ordinary iterations at zero discount were identities because rewards ignore the next state. This leaves precisely the original $G$ with discount $1/2$ and the matching bonus, already solved above.

This proves closure for the specified selector. It does not assert closure under every label-dependent randomization at irrelevant ties for arbitrary auxiliary inputs. For the particular input $G$ the failed comparison itself is independent of such choices. The finite calculation accompanying this note checks representative labels. The extension to the generated family is a mathematical argument.

## What the example tests

The ordinary value at $R_G,A$ and line 6's value at $R_{C_1},A$ share the **same** installed goal on the $C_1$ branch. One evaluation now plays the actual $C_1$ policy, while the other plays the copied $G$ policy. The step after the first part of the Appendix A proof of Theorem 3.1 requires the original maximizing bases to remain maximizing under this change. Condition 1 compares transition laws. It does not force these two policies to agree after a common write.

A sufficient repair for this obstruction is to reserve the transformed identity for persistence on all relevant evaluation paths, including after any common writes. With matching environmental transitions and original rewards, pair the original and copied trajectories while their respective goals persist. At a common write both runs reach the same other goal and follow the same ordinary policy thereafter, provided the transformed identity cannot reappear. This gives the needed equality of rejecting scores when the coupling holds for every compared base. One still needs weak optimality of rejection within each base, and the separate coupling of actual rewards and signals for the stopped comparison. In the control that writes $G$ with certainty on $A$, both evaluations reject at $X$ and assign $1/4$ to $A$.

Several interpretation choices matter.

* If the transformation always allocates a fresh protected identity, this collision is excluded. A restriction to designated writes would also exclude this particular example. If equal numerical tables may have distinct physical identities, the argument eliminating a fresh solution no longer follows. If line 5 tracks whether a goal **persisted** along a history, adding that information to the state changes the calculation. The example uses its literal active-label test.
* The offer record can denote execution of a write, including a reinstall of $H$. If an update must change the incumbent, draw the installed discount of $H$ uniformly from $[0,1)$ at each accepted offer. Every incumbent then differs from the written identity almost surely. All such goals choose rest at $Y$ and have the same continuation behavior needed here. Interpret transition comparisons as measures in this variant. The finite check uses a fixed $H$.
* This calculation only challenges the conditional optimal-lift implication under the stated reading. The strict acceptance bonus survives. No conclusion about a trained system follows.
