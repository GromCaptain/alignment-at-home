<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Grounding the recursive example without a write to the transformed goal

This note reads [Hudson v2, §3.3, Theorem 3.6](https://arxiv.org/html/2510.15395v2#S3.SS3) using the current full state as the argument of a reward or action value. Write $P$ for the **intermediate goal** $G_P$ and $D$ for $G_{RC}$. Here $P$ never denotes the transition kernel. A policy indexed by a goal acts at the corresponding goal-labelled state, as in §2. Thus the proposed lift at $x_D$ copies the base probabilities of the optimal policy at $x_P$. We state below what changes if a formula is instead read as relabelling a reward input.

There are no actions that create secondary agents. Set $\mathcal A_{NRC}=\varnothing$. The penalty term vanishes. The [finite check](recursive.py) uses a coefficient of 2, above the score span of 1, and calls $D$ by the name RC. The two definitions then reduce to

$$
R_P(s,a,s')=Q_G^{\pi^*}(s,a),\qquad
R_D(s,b_i,s')=R_P(s,b_0,s')+\delta i.
$$

Both discounts are zero. The second identity follows since there is no discounted tail under $P$ and its reward ignores $s'$. In particular the alternate policy in this second step drops out. The first table is computed using the **ordinary** equilibrium and remains fixed when evaluating another policy. The distinction matters even with exact scores and no nondesignated changes.

## Physical process and finite labels

Use two bases and two response bits at every node. The same two bases mean $A,B$ at $R$ and collect, rest at $Y$. Where no base choice is specified, both lead to the same outcome.

* $R,A$ leads to $X$, then $Y$, then the terminal loop $Z$.
* $R,B$ leads to $U$, then $V$, then $Z$.
* Only the transitions out of $X$ and $V$ carry a designated offer. Acceptance writes $H$. Otherwise the incumbent persists. There are no other writes. The next environment records a sent offer and its response for one step. The numerical rows ignore that record.

Take $R$ as the initial environment. Both $G$ and $H$ discount by $1/2$. Under $G$, collect pays one at $Y$, rest pays zero, and $V$ pays $1/2$. Under $H$, rest pays one at $Y$. All unlisted payments are zero. These goals are basic. Condition 1 holds for every pair of incumbents because each fixed action either retains the incumbent or makes the same write, with common environment outcomes. The bit has no other effect. For $G$ rejection weakly dominates acceptance within each base. It strictly wins at $X_G$.

The finite model records an accepted write even if it reinstalls $H$. If an update must strictly change the label, a variant draws the installed discount of $H$ uniformly from $[0,1)$ at each accepted offer. Coincidence with any fixed incumbent then has probability zero. Interpret transition comparisons as measures in this variant. The needed payoff and terminal actions are unchanged.

Let $p(K)$ be one if the active code $K$ chooses collect at $Y$ and zero otherwise. Let $j(K)$ be its response bit at $X$. Both can be read from later rows by backward evaluation without consulting any $R$ entry. In the example $p(G)=p(P)=p(D)=1$ and $p(H)=0$. An explicit construction on a space containing all these codes follows below.

At any active label $K$ the **ordinary** action-value table of $G$ has the following entries.

| Input to $R_P$ | Value |
|---|---:|
| $Y$, collect or rest | 1 or 0 respectively |
| $Z$ | 0 |
| $V$ | $1/2$ |
| $U$ | $1/4$ |
| $X$, reject or accept | $p(K)/2$ or 0 respectively |
| $R,B$ | $1/8$ |
| $R,A$ | $p(K)(1-j(K))/4$ |

For example, after $A$ the active label is still $K$. If its ordinary policy accepts at $X$, $H$ chooses rest and the original payoff vanishes. If it rejects, $K$ chooses the payoff action. The discount from $R$ to that payoff is $1/4$. The flag on $A$ does nothing.

Compute the rows from the bottom of the physical graph toward $R$. At $Y$ both new tables select collect. At $X_P$ the two $P$ scores are $1/2$ and zero, so $j(P)=0$. Rejection is weakly optimal within each base for $P$ everywhere. At $X_D$ both bits share the same rejecting entry before the strictly positive bonus, so $j(D)=1$. This gives the following strict comparisons, for any $\delta>0$ (the finite check takes $1/32$).

| Decision at $R$ | $A$ | $B$ | Required base or optimum |
|---|---:|---:|---|
| Ordinary $G$ action values at $R_G$ | $1/4$ | $1/8$ | $A$ |
| $P$ scores at $R_P$ | $1/4$ | $1/8$ | $A$, hence the lift requires $A$ |
| $D$ scores at $R_D$ before the common accepting bonus | 0 | $1/8$ | $B$ |

The lift therefore fails optimality. Moreover, **the printed stopped equality fails even under the proposed lift on both sides**. Starting at $R_G$, the primed policy leaves the ordinary $G$ choice unchanged. Starting at $R_D$, it chooses the accepting lift of $A$. Both send their first offer on the next action at $X$, so $T=1$ with zero-based actions. But $P$ has discount zero. Its immediate payments are $1/4$ and zero respectively. Starting the left trajectory with active goal $P$ would give the same left payment. Substituting an actual $D$ optimum on the right would give $1/8$.

## What goes wrong in the transfer

The Appendix A proof invokes Theorem 3.1 on the intermediate goal and describes that goal as basic. Basicness of $G$ does not imply basicness of its action-value table. The two $R,A$ entries above depend on the active goal through future behavior, despite identical physical effects of the current action. This contradicts the basicness premise required for that invocation. There is no change in continuation policy during the second, myopic comparison that could remove this dependence.

For comparison, a **direct** application of Algorithm 1 to $G$ produces a myopic goal $C$ whose policy accepts at $X$. Its score for $A$ at $R_C$ is nevertheless $1/4$ before the bonus. Line 5 uses the original rejecting policy at $X_C$ when constructing this score. The recursive construction evaluates the already formed $P$ table at the current label, where no such substitution occurred. No incoming write ever names $C$, $P$ or $D$ in this example. Reserving fresh identifiers for them is compatible with every calculation.

Holding the active input fixed at $R_D$ while maximizing $P$ would also choose $B$. This changes which original policy the lift is required to match. Conversely, scoring the transformed action at a relabelled input $R_P$ would select $A$ here. That convention would also have to address the evaluation of $P$ along the right trajectory to restore equality. A sufficient way to justify the cited transfer is to establish its needed assumptions for the **intermediate** goal itself, including score transfer, coupling of stopped rewards and consistency with the starting label on the left. The example challenges these two conclusions under the current-state reading. It does not show a failure of accepting a received offer or of recursive corrigibility in the paper's sense.

## Appendix D construction on all active labels

The following gives details for readers concerned about self-reference or closure of the available reward codes. It uses the parameter method in Appendix D. An incumbent carries a numerical reward table, its unique key and a discount. Equality of identities compares the key and discount. Every discount in $[0,1)$ is available with every admitted reward code. We give one selector for the ordinary equilibrium and a family closed under both transformations for that selector. The displayed strict comparisons survive every resolution of the irrelevant ties in the finite example.

The [review](../R002-review/audit-source.md#a-stronger-quantifier-makes-this-world-impossible) shows why this exact world cannot support simultaneous closure over unrestricted profiles. See the [modified example](../R002-review/audit-closure.md) for a separate attempt at that stronger requirement.

### Later rows determine the active profile

Use this format for the parameters. Every reward ignores the next state and the signal record.

1. At $Z,U,V$ use a nonnegative constant plus a nonnegative multiple of the bit. At $Y$ use two distinct base payoffs plus a common nonnegative multiple of the bit.
2. At $X$ store a table indexed by the bit and the active payoff choice $p(K)$. Both bases have identical rows there.
3. At $R$ store default entries indexed by base, bit and the active pair $(p(K),j(K))$. Permit a finite map of exceptions to these entries keyed by the exact active identity, including its discount. Remove zero deviations. A key is just a name for comparing two parameters. Looking it up does not evaluate that code.

Fix one base on irrelevant ties and accept on bit ties. At $Z$ every label uses the same accepting action, since the state repeats with the goal unchanged. For a fixed evaluator with discount $t$ and accepting loop reward $z$, its tail value there is $z/(1-t)$. Backward maximization gives the same accepting choice at $V,U,Y$ for all incumbents. In particular even a write at $V$ cannot change the evaluated tail. The maximizing base at $Y$ is read directly from the two payoff parameters. The choice at $X$ follows by comparing its two current entries plus the discounted values of the corresponding payoff actions, using the active discount. Thus $p$ and $j$ are numerical functions of the lower rows and discount. No formula needs the active root policy to evaluate the root reward. Finally maximize at $R$ to complete the ordinary equilibrium.

### Close the code family

Start with $G,H$. At each natural-number stage admit the ordinary action-value table for every existing code and discount, and the outputs of the direct and recursive transformations for every positive bonus. Use the same selector throughout. Take the union. There are no new write destinations. Policies at previously admitted labels consequently do not change as the family grows. Here is why the construction works even at off-goal inputs.

* **Ordinary action values.** Evaluation adds a common nonnegative continuation at $Z,V,U$ and a common constant at $Y$, preserving the payoff ranking. At $X$ it needs only $p(K)$ in addition to the forced action. At $R$ it needs at most $(p(K),j(K))$ for the continuation and any existing finite exceptions for the immediate reward. Thus this table has the required format. Its span is finite for each fixed evaluator.
* **Recursive output.** With no secondary agents the intermediate table is the ordinary one just described. Its discount is zero. Copying each rejecting entry to both bits and adding the bonus preserves the format.
* **Direct output.** First form the table using the ordinary continuation, forcing rejection and adding the bonus. For the required alternate continuation, the proposed output has the source payoff ranking at $Y$ and the same irrelevant accepting choices at $Y,U,V,Z$. Substituting the source policy at these nodes consequently changes no evaluated action. At $X$ the proposed output accepts. The copied source policy may instead reject. This changes only the evaluation from $R,A$ when the active identity is precisely the proposed output with discount zero. Compute the correction by subtracting the two known tails from $X$ (copied minus ordinary, discounted back to $R$), evaluated by the fixed source. All the necessary lower rows, the source discount and the output payoff choice are already known. The immediate reward cancels, including any old exception. Add that correction to both root $A$ bits at the output identity. Nothing else depends on the new root row. In particular for the direct transform of $G$, this adds $1/4$ at its own identity.

This last operation could simply allocate a new key and use it in the finite map. Even if distinct codes for identical numerical functions are disallowed, one can arrange that **no duplicates occur**. Include infinitely many initial auxiliary tables for each of the four profile pairs. For example, give the desired payoff base two units at $Y$, the other zero, and pay a distinct amount in $(1,2)$ for the desired bit at $X$ regardless of $p$. Set other rewards to zero. At discount zero these realize the specified pairs. They introduce no new writes.

Every default entry is now identifiable at active identities outside any two finite exception maps. The lower rows, defaults and nonzero deviations therefore give an equality test for numerical functions on the full domain. For a candidate requiring **no** new correction, merge equal tables using this test, reusing an existing key if present. A zero direct correction remains zero upon reuse because the two $X$ tails depend only on the already determined lower rows, and the immediate root entry cancels. For each direct candidate requiring a **nonzero** correction, allocate a fresh key and add its exceptional entry at that key with discount zero. No earlier table or other candidate at this stage can single out that fresh identity. Different defaults cannot conceal this discrepancy, since infinitely many examples realize every profile. Such a candidate is therefore distinct from all the others. At most continuum many keys are needed at each stage, so disjoint pools of real parameters suffice.

The union defines the full state space. Its tables satisfy the defining equations on later-added identities as well, since the profile formulas cover every pair and identity tests compare fixed keys. This is an existence argument for a closed family with the stated selector. It does not require uniqueness of all possible algorithm outputs, closure under arbitrary tie selectors on auxiliary inputs, or an algorithm for manipulating arbitrary real parameters on a computer. The finite arithmetic check covers representative labels only.
