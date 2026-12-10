# Can the cyclic examples be embedded in a larger goal space?

There is a positive answer under **physical code identity**, one reading of [Hudson v2, Appendix D](https://arxiv.org/pdf/2510.15395v2#page=23). This argument applies to the [grid](routes.md) and the [small cyclic examples](regions.md). It is separate from the [two-path construction](recursive-grounding.md), which can even enforce one key per numerical function. Here distinct stored programs may implement the same numerical reward. If equality of numerical functions alone defines identity, keep the grid and region results as checks on their specified components. The two-path objection does not need this latitude.

The difficulty with loops is that a table evaluated at the code being constructed may depend on that very code's ordinary policy. One must supply a simultaneous equilibrium. Merely adding more possible reward functions without specifying what they do on these inputs would leave a gap.

## Assumptions and codes

Use a finite physical process and finite common action set. Include absorbing states. Every transition either keeps its incumbent or writes the fixed primitive replacement $H$. There are no other writes and no secondary agents. Start with bounded primitive rewards, here $G$ and $H$, independent of the incumbent. Fix the ordinary behavior of $H$ to waiting (with a fixed irrelevant response bit), optimal for its myopic wait reward. For the physical projection used in the examples, rewards and the projected transition law ignore the last receipt. Lift the policies back to all receipt copies. A one-step deviation on a copy faces the same comparison. Keep the receipt when identifying signal times.

Use distinct finite constructor expressions as code keys. Include every discount in $[0,1)$ for each code. For each source pair $(F,t)$ admit

* a code paying its ordinary full action value, denoted $Q(F,t)$,
* a code for its direct transformation at each positive bonus.

The recursive code can be the direct transformation of $(Q(F,t),0)$ because the excluded set is empty. Record all parameters in the key. A particular transformation names its output at discount zero, even though the same reward can be paired with other discounts as a possible incumbent. The constructors are a mathematical parameterization, allowing real constants. The argument below supplies the numerical parameters for evaluating the rewards. It requires no algorithm for selecting an exact real solution.

## Define the numbers without an infinite lookup

At an arbitrary active pair $K$ use its code key, discount and a candidate stationary mixed action law $u$ on the finite physical states. Regard $u$ as a numerical parameter held fixed **even when evaluating a deviation**. At the end we will associate one such parameter with each key and discount. It is determined by the selected equilibrium, with no free choice once that selector is fixed. It can equivalently be stored alongside the representation of the active pair. The code at $H$ always uses its fixed law.

For any evaluator expression, calculate its reward rows at $K$ and $H$ by induction on **expression depth**.

1. Primitive rows are known.
2. For $Q(F,t)$ use the already calculated rows of $F$ at these same incumbents. Force the indicated first action and use $u$ on a continuing $K$ and the fixed policy on $H$. Evaluate the discounted tail with discount $t$. If $K=H$, use just the fixed policy throughout.
3. For a direct code use the same procedure with the rejecting first bit and add the bonus. There is one change to the continuation. If the incumbent pair equals this direct output at discount zero, copy the selected ordinary policy of the **source pair** instead of $u$. This test compares finite keys. The copied law is available from a strictly shallower source. Keep using the rows of $F$ at the actual incumbent, with the original parameter $u$ in those rows. This last distinction implements the frozen inner table. At $H$ the test always fails.

All needed transitions stay in these two labels. Each tail evaluation in this recursion uses fixed numerical rewards and a stochastic matrix $M$. Its inverse operator $(I-tM)^{-1}$ exists by discounting. For each fixed key and discount the rows are continuous in $u$, since the identity test is then constant, action mixing is continuous and discounted evaluation is continuous. Each fixed evaluator also has a uniform finite reward bound over **all** incumbents. Induct from the primitive bounds, dividing by $1-t$ per evaluation and adding any bonus. Thus a penalty above the required span can always be chosen.

## Select ordinary policies by depth

At depth zero choose the prescribed primitive equilibrium. In the examples $G$ can reject everywhere to attain the physical optimum and $H$ waits. Suppose all shallower pairs have selected policies. For a new pair $K$, consider the product of the action simplexes over physical states. Given $u$ there, compute the rows of its own code as above, freeze them, and evaluate each possible first action under its own discount with ordinary continuation $u$ at $K$ and the fixed behavior at $H$. Call the resulting scores $J_x(a,u)$. These too are continuous in $u$.

For each positive integer $n$, replace the law at each $x$ by the distribution proportional to $\exp(n J_x(a,u))$. This is a continuous self-map of the compact convex product. Brouwer gives a fixed point. Take a convergent subsequence as $n$ tends to infinity. Any strictly suboptimal action at the limit eventually has a positive gap bounded away from zero, so its limiting weight is zero. The limit therefore meets the statewise ordinary equilibrium criterion with the resulting frozen rows. Use one such solution or any other verified solution. Pairs at the same depth do not need each other's policies.

The selection can itself be made definite from the parameters. Outside the finitely specified choices below, take the lexicographically least solution in a fixed state and action order. The solution set is closed in the product of simplexes. For example, each action probability times its gap below the maximum must vanish, a continuous equality. Successively minimizing each coordinate on the remaining compact set therefore selects a unique vector. To determine it, only the primitive behavior and shallower source laws are needed. There is no recursive query to the as-yet undetermined policy of this pair.

Take the union of the finite depths. Every code now has numerical rows at every input. An earlier code's row at a later active label is evaluated by the same formulas with that later label's selected parameter. Earlier choices remain optimal at their own states since no transition leads to the new label from those states. This proves closure under both indicated transformations for the selected profile, with all discounts. It is an existence result for a representation and selector. It does not assert closure for arbitrary changes to previously frozen tie choices.

## Keeping the calculated policies

For the grid choose the verified policies at $P$, direct $C$ and recursive $RC$ at discount zero. Their first-action comparisons at their own labels depend only on themselves, the replacement and, for the direct copy, the selected original behavior. The [calculation](routes.md) verifies precisely these conditions. At zero hazard the two output names can remain distinct codes. For the small region examples choose the indicated ordinary intermediate optimum and any of the exhibited recursive completions. The outer direct copy of the intermediate policy has zero coefficient there. Thus adding the other codes does not select away a mixture or cure a strict reversal.

The construction permits numerical policy parameters indexed by the whole active pair, including its discount. They can be taken as fixed functions of the pair in the reward lookup. If the intended model requires an effective compiler with no such parameters, this existence argument supplies no such compiler. The finite examples give explicit tables and use only a few active labels.
