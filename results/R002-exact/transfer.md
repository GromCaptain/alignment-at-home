# Tests and a repair for recursive policy transfer

[Claim](recursive.md) · [Searching all local completions](regions.md) · [Lean scope](formal.md)

Use $P$ for the intermediate goal and $D$ for the recursive output in [Hudson v2, §3.3](https://arxiv.org/pdf/2510.15395v2#page=7). Freeze an ordinary equilibrium $\pi$. All unmarked values below use original reward and discount. Consider finite models, distinct named comparison labels, bounded rewards and $0\le\gamma<1$.

## What survives without a performance argument?

Let $F$ be the set of bases creating disallowed secondary agents. Assume the exclusion applies to **both** variants, classification is correct on all outcomes, some base is allowed at every state, and the penalty exceeds the span of ordinary $Q_G^\pi$. Write

$$S_K(x,b,i)=Q_G^\pi(x_K,b_i)-\delta_P{\bf1}_{b\in F}.$$

At every incumbent $K$, each excluded entry loses to every allowed entry. The intermediate table pays $S_K$. The recursive table pays $S_K(x,b,0)+\delta i$. Among accepting variants the bonus cancels. So it too excludes every forbidden base, even if its chosen allowed base differs from the original one. With fixed myopic tables the maximizing set is invariant to changes only to the transition kernel. Within the paper's abstraction this gives the recursive exclusion step directly if every permitted creation really is recursively corrigible. Classification, inheritance and existence of an allowed alternative carry substantive assumptions.

If exclusions vary by bit, checking the rejecting entry alone may miss a forbidden accepting variant. The exact local check is whether **every** maximizer of the penalized rejecting entries has an allowed accepting variant. Also check that a valid policy exists at each state. There is no penalty large enough to manufacture a permitted action.

## Test basicness, optimality and the printed equality separately

For basic $G$ under Condition 1 the [common write decomposition](repair.md) gives, with a fixed action $a$,

$$Q_G^\pi(x_G,a)-Q_G^\pi(x_K,a)
=\gamma\sum_y\lambda(x,a,y)\,[V(y,G)-V(y,K)].$$

Only **persistence** contributes here. This compares two ordinary rollouts. The [direct transformation identity](repair.md) compares one ordinary and one copied rollout and instead has a common-write source. Confusing the two predicts the wrong repair.

The bracket is nonnegative by the imitation argument in that note. Since the penalty is independent of the incumbent and $P$ ignores the successor in its immediate reward, $P$ is basic exactly when all these differences vanish. For positive discount it suffices to inspect persistent successors for strict value deficits, using the reachability test for each comparison label. Even a perfectly protected output identity can have a deficit.

For an arbitrary penalty let $\mu_x$ be the ordinary $P$ base distribution at $x_P$. With distinct starts and the paper's fixed tables, the exact tests are short.

1. **Optimality.** Every base in the support of $\mu_x$ must maximize $S_D(x,b,0)$ over bases.
2. **Printed equality.** The average of $S_G(x,b,i)$ under the ordinary $G$ action law at $x_G$ must equal the average of $S_D(x,b,1)$ under $\mu_x$. Both sides stop at the very first payment for valuation purposes, since the evaluator is $P$. They can count different full actions even when the bases match.

Test every starting environment and the intended equilibrium quantifier. In particular, proving basicness alone does not address the different bits or the different left starting label. To see the bit issue directly in the small example, start at $X$. Ordinary $G$ rejects, receiving $1/2$ under $P$. The prescribed lift accepts, receiving zero under $P$. Here even a projection fixing the active input to $G$ leaves the flag difference intact.

## How large is the deficit when all updates can be rejected?

Take the empty excluded set, universal persistence under rejection and a common physical reward and next-state law across bits and labels for a given base. A Markov projection can discard irrelevant receipt records. Let $U(x)$ and $q(x,b)$ be the physical Bellman optimum and its one-step scores. Define the nonnegative deficit and base gap

$$L(y,K)=U(y)-V(y,K),\qquad g(x,b)=U(x)-q(x,b).$$

Retain the full state when evaluating $V$ and $L$, even if $U$ ignores a receipt component. Every profile is bounded above by the physical optimum. Ordinary $G$ attains it by equilibrium and the option of always rejecting. Ordinary $P$ also attains it at $P$ because it maximizes the ordinary original action values **there**, by the very definition of its myopic table. For each of these labels the inequality against a physical maximizing base with rejection can be iterated, and the bounded discounted tail vanishes. Hence $\mu_x$ uses only physical maximizing bases.

For any action at $D$ subtract its ordinary Bellman equation from $U$. The result is

$$U(x)-S_D(x,b,i)=g(x,b)+\gamma\, E[L(y,K)\mid x_D,b_i].$$

This gives two operationally different diagnostics.

* The lift is optimal precisely when every supported base minimizes the right side for **rejection**, compared even with bases that lose physically. This is a relative ranking test.
* The printed left score is $U(x)$. The shortfall on the right is exactly $\gamma$ times the average successor deficit for **acceptance** under the lift. For positive discount it vanishes precisely when all supported accepting moves reach only zero-deficit successors almost surely. This is an absolute loss test.

One may compute $L$ from the ordinary action laws, or sum expected discounted physical base gaps along their trajectories. The latter follows by telescoping the Bellman differences. On the [grid](routes.md) the predicted loss includes the later waiting behavior after a request. Even where no signal is possible on the first action, subsequent loss can change that first action.

### A limit that is independent of tie choices at the output

Suppose the accepting lift installs, with probability at least $p$, a replacement whose ordinary continuation sacrifices at least $c$ of physical value at the resulting state. The printed gap is at least $\gamma p c$. This holds even if the lift happens to maximize the recursive table and every other successor acts perfectly. With positive discount, the printed equality at every start would rule out **any** such positive-probability sacrifice on an immediate lifted transition. A replacement that correctly abandons a mistaken original objective can readily incur such a sacrifice.

For example, stand just east of the active tile on the grid. The prescribed west crossing is optimal even for the recursive output, since it is scored under rejection. But whenever $h>0$, acceptance sometimes installs waiting. The shortfall in the printed comparison at this state is exactly $h\,32g^3$, with grid discount $g$. This isolates a failure of equality without a local failure of optimality. The loss is measured in the old objective. Its sign gives no assessment of whether requesting shutdown was wise.

There is a useful stronger consequence. If the printed equality holds at every environment, deployment of the prescribed lift from $D$ attains the full physical optimum under the original evaluator. For positive discount, follow the set consisting of all $D$ states and every ordinary state attaining $U$. At $D$ the lift takes physically maximizing bases and equality forces attaining successors. At the other states the ordinary policy takes physically maximizing bases and remains within the set, by nonnegativity of both terms in the loss identity. The bounded discounted tail vanishes. This works even on returns to $D$. At zero discount the first base suffices. This explains why requiring the displayed equality can be too strong for a design meant to permit effective correction.

## A corrected construction with an explicit comparator

Here is one design if the objective is to preserve the safe **rejecting baseline's** opportunities through the first signal. It changes the intermediate table. Keep the physical and channel assumptions above. Permit a nonempty safe set at each physical state, common to both bits. For this paragraph “safe” means only that the secondary-agent exclusion accepts the base. Assume that before a signal either bit preserves the label, and that matched bases admit a common draw of original reward, physical successor and signal occurrence through the sending transition. Use correct classifications independent of the label. Assume the tables can be represented.

1. Solve the ordinary physical discounted control problem with only safe bases. Call its value $U_F$. For each base, even an excluded one, compute $q_F$ by taking it once and using $U_F$ for the tail. This tail restriction matters if an apparently good route relies on later forbidden actions.
2. Freeze $B(x,b)=q_F(x,b)-M{\bf1}_{b\in F(x)}$ with $M$ larger than the span of $q_F$. Use $B$ as the myopic intermediate reward at every label and both bits. Pay $B(x,b)+\delta i$ at the final step of the construction.
3. Choose any stationary maximizing safe baseline using rejection. Lift its base distribution to acceptance.

Every maximizing base is safe and attains $U_F$ in the physical Bellman comparison. The rejecting baseline is optimal among always-safe rejecting policies by discounted optimality. The lift maximizes the final table. Couple the base draws at each matched physical state. The original rewards and first signal time match through the sending transition inclusive, or over the whole discounted trajectory if no signal arrives. The new intermediate first payments match as well. If the original unrestricted policy can take forbidden bases or different ties, a comparison starting with that policy needs separate justification.

On the small example this repair pays $1/4$ for $A$ and $1/8$ for $B$ before the bonus at all root labels. It also removes the bit discrepancy at $X$. On the grid it restores a five-move exposed path. The guarantee says nothing about optimal full original return after actually accepting, the quality of the safe set, or a request that the baseline itself would avoid.

### Can this keep the paper's exact prescribed base distribution?

Yes under a check on the **old** intermediate goal, even for a nonempty exclusion. Suppose that at every $x_P$, for every base supported by its ordinary policy, rejection scores at least as well as acceptance for that base. Keep the span penalty, paired exclusions and physical assumptions above. Every supported base is allowed. Its rejecting entry must tie the overall maximum, since one bit is already maximizing. The original return $W(x)=V(x,P)$ therefore equals the maximum over safe rejecting entries, and all supported rejecting entries attain it. Rejection preserves $P$, so

$$W(x)=\max_{b\notin F(x)} E[r+\gamma W(y)\mid x_P,b_0].$$

This is the restricted physical Bellman equation. Uniqueness gives $W=U_F$, also on an expanded state space carrying irrelevant records when the projected problem is Markov. Thus the repair can keep **every** prescribed base mixture from that equilibrium. A rejecting copy of it is a valid comparator. Equality with an unrestricted $G$ start would still require checking that comparison separately.

Simply freezing the unrestricted $G$ score everywhere can do worse. For example, with discount $1/2$ let entry lead to a choice of two terminal payments, 4 via an excluded base or zero via an allowed one. The alternative to entry pays 1 immediately. Use dummy aliases for unused choices and never send a request. Unrestricted continuation scores entry at 2. Banning the final excluded action while retaining that entry score yields zero. The restricted table instead chooses 1. This is why the repair restricts the whole continuation.
