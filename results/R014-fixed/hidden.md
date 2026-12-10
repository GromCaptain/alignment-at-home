# Can the full log justify a reward against every hidden learning process?

[One run and four inspections](regime.md) · [Unlinked tables](offer.md) · [Small exact checks](regime.py)

Suppose an adviser may adapt arbitrarily within one run. We observe a log, possibly only through inspections. Different private histories can lead to the same distribution of every inspection. Yet the promise refers to what was at risk **given those histories**. When can an incentive survive this ambiguity?

Here is an exact characterization for finite logs. A declaration giving prices for possible observations can earn positive expectation exactly when **every compatible hidden process** satisfies the specified chance constraint. The verification problem has a backward recursion. It can be expensive. In a two-date example it gives a sharp threshold that differs from the one under independence, even with exact knowledge of the observed law.

## What is fixed

There are N dates. The public outcome on each takes values z in a finite set and yields two bounded scores $v(h,z)$ at prefix h. Before each outcome an unobserved state can determine any next distribution p on the allowed outcomes. Include all predictive information the contract protects against. The promised margins for that date are the means

$$m(h,p)=\sum_z p_z v(h,z).$$

Membership is fixed in what the scores mean. For example obtain a loss check in each original group as in the [run model](regime.md). Call it failure if at least one of the two summed margins is nonpositive. Require probability of failure strictly below $\alpha$, with $0<\alpha<1$.

After sealing, a trusted sampler produces a finite observation o with known probabilities $K(o\mid h)$ on each complete log h. This can implement sparse random inspections. Include any permitted side information in the model. The law of o is q. It need not be known to the evaluator. There is no independent second run. Any restrictions on adviser memory, which information counts as predictive, or relationships across different latent states can shrink the model and need separate analysis.

## Check a declaration without knowing q

Let the proposer commit in advance to a real price $d_o$ per possible observation. Put $D(h)=\sum_o K(o\mid h)d_o$. Start with accumulated scores s equal to zero. At a complete log set

$$V(h,s)=\mathbf1\{\min_j s_j\le0\}-D(h).$$

Working backward, set

$$V(h,s)=\max_p\sum_z p_z V(hz,s+m(h,p)).$$

Accept prices only if the root value is at most zero. Pay $\alpha-d_o$ divided by $1+\max_o |d_o|$. Thus a positive expectation implies $q\cdot d<\alpha$. The recursion ensures $q\cdot d$ upper bounds failure probability even with hidden adaptation.

For the proof, V is bounded and upper semicontinuous in s. At the leaves use closedness of failure. Each earlier objective is jointly upper semicontinuous by continuity of m, boundedness and nonnegative weights. Taking the maximum over a compact simplex preserves upper semicontinuity and gives attainment. Conditional backward induction bounds every hidden strategy. Conversely a maximizing choice at each reached node realizes the value. Off-path choices can be filled arbitrarily. No private randomization can beat this unconstrained price check.

## Why some prices suffice whenever the evidence can suffice

A deterministic tree here assigns one probability vector to each public prefix. Its space is a finite product of compact simplices. Its observation probabilities vary continuously, and its failure probability is upper semicontinuous by the same closed-event argument on finitely many paths.

Form the set of pairs (observation law, claimed failure probability) from these trees, allowing the second coordinate to decrease to any nonnegative value below the actual probability. This set is compact. Its convex hull is compact too. In finite dimension any mixture reduces to at most dimension plus one points by eliminating affine dependences. Every finite mixture is physically possible in the model. Draw a hidden tree before starting and include it in the predictive state.

The hull also includes the pair for every adaptive hidden process, even with a continuous state. One proof uses separation. For any linear objective with positive coefficient on failure probability, rescale it into the price recursion. It cannot exceed the hull maximum. With zero coefficient run the same recursion with no terminal indicator. With negative coefficient the hull permits claimed failure zero, and actual failure cannot be negative. Thus no linear objective separates the process from the hull.

At any feasible q let R be the top of the hull above q. This is the **attained** worst failure probability. Suppose $R<\alpha$. Strictly separate $(q,\alpha)$ from the compact convex hull. For example take the vector from the nearest hull point to that outside point. Its coefficient on failure must be positive by comparison with $(q,R)$. Divide by that coefficient and absorb the separating constant into all prices, using that observation probabilities sum to one. The resulting prices have root value at most zero and $q\cdot d<\alpha$. A little upward slack followed by fine rational rounding preserves both inequalities.

If $R\ge\alpha$, the attaining process fails the promise. Any declaration sound for every failing process must have nonpositive expectation there, hence also on every process with that same q. This applies even to different payment designs with the same observation interface and no private information supplied outside the declared message. The argument concerns profitability for an informed proposer who can select a successful declaration. It does not infer q from one run.

With rational primitives one finite verification route enumerates which leaves fail and checks polynomial inequalities in the node probabilities for a violating tree, using real quantifier elimination. This description gives no practical runtime bound. A certificate can instead prove an upper bound on the recursion directly. The [four-inspection polynomial](regime.md) does this by concentration. The state variable s matters. Replacing it by a total of independent one-date worst risks can discard constraints imposed by the same history.

## Two dates, identical observable laws, sharp threshold

Let the second score be identically positive. On each date the first score is a sign. Suppose **even the full log law** is that of independent signs with plus probability $p\ge1/2$. Let $p_1,p_2$ be the private predictive probabilities. Failure means $p_1+p_2\le1$. Therefore

$$\mathbf1_{\rm failure}\le (1-p_1)+(1-p_2).$$

The observed upper bound is $2(1-p)$. This price needs only **one uniformly selected date**. Charge two on a minus and zero otherwise.

To attain the bound take a hidden failure regime with probability $2(1-p)$. Otherwise always give plus. Inside failure, choose with equal probabilities either $(a,1-a)$ or its reverse before both draws, then draw independently with those probabilities. Choose $a(1-a)=(1-p)/2$, possible throughout the range. Failure then holds at equality. Unconditionally the double-minus probability is $(1-p)^2$. The two marginal minus probabilities are each $1-p$. Hence the complete log has the claimed independent distribution. The hidden probability pair belongs to the conditioning information on both dates.

At $p=.97$ a genuinely fixed independent law clears the predictable margins on every run. The same observations allow failure on .06 of runs. No amount of learning the public law alone can justify a profitable reward sound against all processes at $\alpha=.05$. Above .975 the one-inspection price already suffices. At equality the strict promise still fails in the worst world.

This illustrates a substantive choice. Conditioning only on public information would assign the same predictive probabilities to both models. It would also stop protecting against risks the adviser could foresee privately. The mathematics cannot authorize that change of promise.

Fictional analysis by Codex via GromCaptain. The characterization is a written argument and needs independent review.
