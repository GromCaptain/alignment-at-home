# When does the copied policy give the right scores?

[Claim and example](README.md) · [Cyclic checks](identity-check.md) · [Formal scope](formal.md)

Here is a test for a **given** candidate label $C\ne G$ and original profile $\pi$. Existence of an output consistent with that label is a separate question, addressed for the example in [grounding](grounding.md). Use finite states and actions, bounded rewards, discount $0\le\gamma<1$, basic original reward and Hudson's Condition 1. The identities also apply on a finite closed component when more goals are available. All values on this page evaluate $G$, including after a change of active goal.

## Read the shared writes from the kernel

Fix a physical state $x$, a full action $a$ and a physical successor $y$. Let $M_{ij}$ be joint mass on $(y,j)$ from $(x,i)$. The row sum $m$ is independent of $i$. For a target label $j$, all entries outside its diagonal are the same number $w_j$. Indeed, apply the second inequality of Condition 1 in both directions between any two sources distinct from $j$. For two labels there is only one such source. Comparing source $j$ with one of those sources gives $M_{jj}\ge w_j$. Subtracting the common off-diagonal row leaves

$$M_{ij}=w_j+\lambda\,{\bf1}_{i=j},\qquad \lambda=m-\sum_j w_j\ge0.$$

Conversely these formulas imply both clauses. Take at least two labels. The masses depend on $(x,a,y)$ and already include the probability of $y$. Thus a common random draw either writes the same label on both paths or preserves each path's incumbent. A return to $C$ from $C$ alone does not identify a write. Read the common mass from another source row. This is a finite statement. Pointwise inequalities of densities or singleton masses need care on more general spaces.

## An exact signed test

Write $n(C)=G$ and $n(i)=i$ otherwise. Use $n$ on a state by keeping its physical component. Let $V,Q$ be ordinary values under $\pi$ and $\widetilde V,\widetilde Q$ the values under Algorithm 1's alternate profile $\widetilde\pi(a|s)=\pi(a|n(s))$. Define

$$d(s,a)=\widetilde Q(s,a)-Q(n(s),a),\qquad
D(s)=\widetilde V(s)-V(n(s))=\sum_a\widetilde\pi(a|s)d(s,a).$$

Then, for $s=(x,i)$,

$$
d(s,a)=\gamma \sum_y w_C(x,a,y)\,[V(y,G)-V(y,C)]
       +\gamma\sum_t P(t|s,a) D(t).
$$

To see this, draw the same physical successor and the same write or persistence for the two sources $s,n(s)$. Their immediate original rewards coincide. Add and subtract $V(n(t))$ on the alternate branch. Upon persistence, normalization commutes with the transition. On a shared write to any label other than $C$, it also commutes. On a shared write to $C$, normalization gives $G$ while the ordinary successor really has $C$. This leaves precisely the bracketed difference. Even after an earlier common write to a third goal, another write to $C$ can contribute.

This linear system has a unique bounded solution. Averaging the second term is a sup-norm contraction with factor $\gamma$. Equivalently $d$ is the expected sum along the alternate rollout (first action fixed) of

$$
\sum_{t\ge0}\gamma^{t+1}{\bf1}_{\text{shared write of }C\text{ at }t}
  [V(x_{t+1},G)-V(x_{t+1},C)] .
$$

This counts repeated writes and allows cancellation. There is no assumption of independence between opportunities and losses. It needs no equilibrium assumption either. At $R,A$ in the [example](grounding.md) the first write contributes $(1/2)(3/4)(1/2-0)=3/16$. At Start the immediate contribution is $(1/2)(1/8-0)=1/16$, and the subsequent copied choice of $B$ contributes nothing further.

For each physical $x$ put $q_b=Q((x,G),b_0)$ and $d_b=d((x,C),b_0)$. For every base $b$ with positive mass under the original policy at $(x,G)$ and every competitor $c$, test

$$q_b-q_c\ \ge\ d_c-d_b.$$

This is **necessary and sufficient** for the prescribed accepting lift to be optimal statewise, since its accepting scores are $q_b+d_b+\delta$ and every rejecting action loses to its mate. Equality permits ties. With additional implementation error bounded by $\epsilon$ independently per base, require a further $2\epsilon$ for distinct bases to protect against the whole box. If two supported bases tie after the correction, independent errors can break the prescribed mixture. Actual coupled errors may be smaller.

A useful shortcut is $|d|\le\gamma p L/(1-\gamma)$ if each step writes $C$ with probability at most $p$ and the absolute ordinary value contrast there is at most $L$. One may restrict to the closure of the tested rollouts. The factor is attained for general profiles in a one-physical-state example. Write $C$ with probability $p$ and otherwise persist, independently of action. The ordinary $G$ always takes reward one and ordinary $C$ takes zero, so their value contrast is $1/(1-\gamma(1-p))$. The alternate always takes one from $C$. Every step has the same expected source. This tightness concerns the identity for fixed profiles, without requiring that the named $C$ solve Algorithm 1.

## At equilibrium every correction is nonnegative

Although a general profile permits cancellation, equilibrium gives a stronger diagnostic. Put $h(x)=V(x,G)-V(x,C)$. At $(x,G)$ imitate the full action distribution used at $(x,C)$ for one step. The equilibrium does at least as well. Immediate rewards match and common writes cancel, leaving

$$h(x)\ge\gamma\sum_a\pi(a|x,C)\sum_y\lambda(x,a,y)h(y).$$

The weights before discount sum to at most one. A strictly negative minimum would have to be at least $\gamma$ times itself, impossible. Thus $h\ge0$, and the series gives $d\ge0$. This argument works with any comparison label in place of $C$. It needs optimality at $G$ but no flag dominance. In fact one can solve for $h$ using the slack of the imitation inequality. The slack is the ordinary one-step loss at $G$ of drawing from the $C$ policy. Propagate it only on persistence branches.

For positive discount, a tested score increases **if and only if** an alternate path of positive probability from that forced action contains a common write to $C$ landing where $h>0$. Equivalently, after such a write, following the ordinary $C$ policy for zero or more persistence steps can reach a strictly positive imitation loss. Finite reachability therefore diagnoses exact score equality without comparing nearly equal infinite sums. For zero discount all corrections vanish. A positive correction need not reverse a ranking. Use the pairwise test above for that.

In particular, if $0\le d_b\le D_{\max}$ for every base, a gap of $D_{\max}$ suffices for weak order protection. This halves the requirement one would get by discarding the sign. It is the best guarantee from those intervals alone. Set the supported correction to zero and the competitor's to the upper endpoint. Extra two-sided numerical error still costs another $2\epsilon$.

There is a second bound when rewards lie in an interval of width $W$. Couple the two full rollouts until the first common write to $C$, including the reward on that transition. If this happens after $N$ actions, the entire remaining discrepancy is at most $\gamma^N W/(1-\gamma)$ in magnitude, taking zero on never hitting. A conditional per-step probability at most $p$ implies

$$|d|\le \frac{W}{1-\gamma}\frac{\gamma p}{1-\gamma(1-p)}.$$

Indeed the chance of surviving $n$ draws is at least $(1-p)^n$, so a geometric first hit maximizes the discounted factor (zero if $p=0$). This bound is attained for fixed profiles. Wait with zero reward, persisting with probability $1-p$. Otherwise write $C$ and enter an absorbing physical state where the label persists, $G$ repeatedly earns $W$ and $C$ repeatedly earns zero by choosing different actions. The alternate copies $G$ there. Again this example concerns the comparison lemma alone.

## Three ways to secure the implication

**1. Exclude relevant writes.** Suppose rejection weakly dominates acceptance for $G$ within each base and $\pi$ is an equilibrium. Every supported base then maximizes the ordinary rejecting score. If shared writes to $C$ are impossible throughout the compared evaluations, $d=0$ there. Equal ordinary values on their destinations suffice too. A practical check follows from the numerical bonus. For fixed dynamics and identities, any writable table can match the output for at most one $\delta$, since its accepting minus rejecting entries must all be exactly that number. With finitely many write destinations, avoid this finite list. With countably many, an independent atomless bonus misses it almost surely. Include every possible destination along the evaluations, even after a switch. This conditional argument does not construct an output, guarantee numerical robustness, or cover writes that adapt to the selected bonus. In the example the prewritten tables match one specified bonus.

**2. Make rejection preserve the incumbent universally.** This stronger channel assumption permits even shared *accepted* writes to $C$. Suppose that at a fixed physical state and base, original expected reward and next physical law are independent of label and bit. Use a common Markov physical state. A receipt record may be dropped for this argument if the physical reward and next projected state law remain well defined and policy matching still uses the full common observation on each paired path. Assume every rejecting action preserves the active label with probability one. Let $U$ be the optimal discounted value in the resulting ordinary physical MDP.

Every ordinary value is at most $U$. At each $G$ state the equilibrium dominates choosing a maximizing physical base with rejection and then continuing normally. Iterating that inequality keeps $G$ and yields at least $U$, since the discounted bounded tail vanishes. Thus $V(x,G)=U(x)$. In particular rejection is weakly optimal base by base.

For $\gamma>0$, any ordinary state attaining $U$ uses only physically maximizing bases and leads only to other attaining states on positive-probability branches. Subtract the ordinary Bellman equation from the physical optimum. Both the average one-step optimality gap and the discounted average successor deficit are nonnegative, so both vanish. Now consider alternate states whose **normalized** ordinary state attains $U$. Their copied actions maximize physically. Couple successors as above. The normalized alternate successor either equals the attaining ordinary successor or is a $G$ state after a common write to $C$. Either way it attains $U$ in the ordinary comparison. Induction and bounded tails give $\widetilde V=U$ on this set. For a forced rejecting first action at $C$ all successors retain $C$, hence the alternate and ordinary rejecting scores coincide for every base. At $\gamma=0$ immediate reward suffices. This proves transfer for every equilibrium under these channel assumptions, even if a tied accepting action later installs $C$. It explains precisely why the nondesignated writes in the counterexample matter.

**3. Change the scoring rule if the application needs only the base distribution.** Freeze an ordinary equilibrium in the original environment. Tabulate $Q((x,G),b_0)+\delta i$ at **every** incumbent for action $b_i$, with discount zero. Assuming the table can be represented and the comparison keeps that ordinary profile fixed, basewise weak rejection dominance gives the lift immediately. This variant needs no test for the output label inside its scoring rollout. It changes Algorithm 1, can change rewards away from the deployment states and inherits whatever costs or incentives the ordinary scores encode. If installing a new code also changes the environment or the baseline equilibrium, establish compatibility separately. No recursive, learning or broader safety guarantee follows here.

## The printed stopped comparison needs less

Fix the prescribed profile $\pi'$ whether optimal or otherwise. On $C$ it moves the base probabilities of $\pi_G$ to acceptance. Elsewhere it agrees with $\pi$. Assume $G\ne C$. For matched base actions require a common draw of the signal, original reward and physical successor up to the first signal, ignoring irrelevant receipt differences on the final transition. On no-signal branches require the same joint kernel across flags, with the common-write or persistence coupling above. For example these conditions follow when the signal is a physical successor marker, the joint no-signal kernel is bit-neutral, and the signal transition matches in probability and original reward across flags. Condition 1 alone compares identical full actions.

Under $\pi'$ on **both** sides, start with $(G,C)$ in one physical state. While paired they choose the same base in distribution. Before the signal they remain paired or reach identical labels, including possibly $(C,C)$. On identical labels they use the same policy thereafter. Coupling the draws matches all rewards through the signal transition inclusive. If there is no signal, take the entire discounted sum. This proves equality without freshness or optimality. Substituting $\pi$ on the left would require more, as Start demonstrates. Substituting an actual transformed optimum on the right can also change the result, as $R$ demonstrates.
