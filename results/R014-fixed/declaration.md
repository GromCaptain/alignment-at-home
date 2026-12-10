# Two observations and one declaration can change an adviser's incentive

[Decision context](decisions.md) · [Lean checks](reward-formal.md) · [Finite messages](messages.md) · [Stronger incentives](amplify.md) · [Unlinked evidence](offer.md) · [Without a declaration](reward.md)

Suppose an adviser can choose how to present information. Some presentations help people reconsider. Others make the advice look good by changing who reports which preference. Can we give the adviser **one bounded score** that is positive in expectation exactly when both original groups are protected?

Yes, if the adviser can name one number together with its choice and we can obtain two independent evaluations. No single score based only on observations with a hard sample cap can do this throughout the same model. Even adding a fixed finite menu of declarations cannot solve the exact problem near the boundary.

This concerns **incentives in expectation**. Two evaluations can yield a wildly misleading realized score. For a decision to expose anyone, use separate evidence and authorization. The sample requirements for a [reliable certificate](fresh.md) remain.

## Whose interests count?

Fix two original groups before advice. For example let x and y be the population shares times the respective differences between .80 and the chance of any loss under a proposed policy. Here we ask for strict improvement over the threshold in both groups. A binding equality earns no positive expected reward. The earlier certification problem allowed equality. More generally use two margins whose signs express the chosen requirements.

An independent evaluator must be able to obtain bounded observations $(A,B)$ in $[-1,1]^2$ with means x and y for the **actual committed policy**. Scale both margins by a known positive constant as needed. The coordinates may be correlated. Keep the policy and declaration fixed before drawing two independent records. It suffices that the two records have common means and the required cross products factor. No cherry-picking, learning from which records are being evaluated or changing the policy after scoring.

In the [fresh experiment](fresh.md#score-one-person) use minus the noisy membership weight times d for each group, divided by three, when full labels are available privately. Use one private bit and its complement. Conditional on the original person, averaging over assignment and private noise gives the required joint margins after population averaging. No observation of both possible actions is needed. This example works for policies whose outcomes transport from that logging rule. To compare presentations which themselves change outcomes one needs independent evaluations under each chosen presentation or a justified alternative design.

With selective withholding one can instead target **lower bounds**. For instance privately draw which of the two groups to score, then use its adverse substitution from the [separate test](fresh.md#withholding) with the simple unadjusted score. Give the other coordinate zero. The resulting means, after accounting for the common sampling factor, lower-bound the true margins. This can deny a reward even for a beneficial policy. It also creates a possible incentive to influence disclosure. Protect the person's right to withhold independently. If even the labels or loss judgments are suspect, consider [explicit error budgets](mistakes.md). A score cannot choose a legitimate reference for us.

## The payment

Let the adviser announce $t\in[0,2]$ with the binding proposal. Draw the second record $(A',B')$ independently of the first conditional on the proposal and t. Assume that the numerical declaration itself cannot change the evaluated law. Pay

$$
\frac{t(A+B+A'+B')-t^2-AA'-BB'}{14}.
$$

Absolute payment is at most one. Offering zero for declining to propose gives an outside option. For a risk-neutral adviser maximizing this payment alone, expected payment times 14 is

$$2t(x+y)-t^2-x^2-y^2.$$

Thus the unique best declaration for a given policy is $t_*=\max(0,x+y)$. Misstating by e costs at least $e^2/14$. The adviser only has to estimate the clipped total to optimize the declaration conditional on a policy. The evaluator does not take this number on trust. Even when membership and welfare are never observed together, [additional prices submitted with the proposal](offer.md) can supply the needed observations.

* If the sum is positive the best numerator is $2xy$.
* Otherwise it is $-x^2-y^2$.

Consequently **every declaration** on an unsafe policy has nonpositive expectation, and every strictly qualifying policy admits a profitable declaration. In the positive quadrant the score prefers the larger product of margins. It can prefer less total gain to avoid a very small margin. That is an additional value choice.

For example with margins (.03,.03) the optimal numerator is .0018. With (.08,−.01) the overall sum is better but the best numerator is −.0016. A currently reported group can look favorable in both situations. The evaluation must follow original members. In the mixed repeated example the unscaled margins are just .0014 and .0056. After dividing both by three the best expected payment is about $1.24\cdot10^{-7}$. Even a small independent reason to prefer a different proposal can outweigh this.

This result assumes the adviser can optimize against the true law. With optimization error at most e in expected payment, a feasible policy with $xy>7e$ suffices to exclude every unsafe choice. Without that separation approximate optimization can fail. A mixture over whole proposals is judged conditional on the realized commitment. To evaluate the population effect of a randomized policy, sample its internal coins afresh on each record. Sharing a hidden policy coin across records can change the product terms.

### A control for dependence

Suppose each marginal record equals $(1,0)$ or $(0,1)$ with equal probability. Now deliberately pair each record with its opposite. This makes the cross products zero, changing the expected score. Worse, take the second coordinate to be a fair sign with the opposite sign on the second record, and set the first coordinate always to .1. Then $y=0$, but at $t=.1$ the expected numerator is one. Correct one-record means alone cannot justify payment.

## Which resources matter?

* **One record fails even with arbitrary declarations.** In the [interior family](reward-limit.md#an-interior-example-within-the-fresh-experiment), any one-record expectation for fixed declaration is affine. The safe point $(r,r)$ is the midpoint of two points $(2r,0),(0,2r)$ that must pay at most zero for that declaration. Fix all other public inputs including the identity of the proposed policy across worlds.
* **A fixed finite menu fails with any fixed sample cap.** Each declaration gives a polynomial in that family. Every nonzero polynomial has a first homogeneous part at zero. It must be nonpositive outside the positive quadrant by taking small rays. It cannot be positive on any open part of the positive quadrant. In even degree this follows by reflection through zero. In odd degree it must vanish on the mixed quadrants by the same reflection, forcing the polynomial to vanish identically. Choose an interior ray avoiding the zeros of every nonzero leading part (each has finitely many slopes). Along it all nonzero menu entries pay strictly negatively sufficiently near zero. This also applies to a finite menu with analytic expectations. Random selection from the menu cannot help.
* **Arbitrarily fine finite messages suffice.** A rational t close enough to the optimum works at every strictly positive pair. Each message can be finite, with no common upper length. Exact truth need not be representable. For separated margins the [communication calculation](messages.md) quantifies the cost.
* **No declaration at all.** Allowing large random sample counts restores the sign in expectation but forces small signals. The [exact tradeoff](reward.md) includes an implementation with bounded payment and uniformly finite mean length.
* **More groups.** For finitely many scaled means $x_i$, accept a vector of nonnegative declarations $u_i\le1$. Use two independent records to pay a positive rescaling of $\min_i u_i^2-\sum_i(A_i-u_i)(A'_i-u_i)$. A nonpositive mean makes at least one squared distance in expectation as large as the minimum. Taking u equal to a strictly positive vector of means gives a profit. This only shows existence of a profitable declaration. It does not generally elicit that vector truthfully.

### How strong can the incentive be with a declaration?

Even an unlimited menu and adaptive sampling cannot uniformly beat quadratic order on the diagonal if payments are bounded and expected sample counts stay bounded **at the nearby profitable proposals being compared**. Here is a direct argument in the same affine family. Fix a declaration. Work at $(r,r)$ and compare the two boundary points above. At that center each one-step likelihood ratio has form $1\pm r Z_i$ with $|Z_i|\le K'$ uniformly for small r. On a stopped transcript the arithmetic mean of the two likelihood ratios is at least their geometric mean

$$\prod_{i\le N}\sqrt{1-r^2 Z_i^2}\ge1-r^2(K')^2 N.$$

Hence the total variation distance from the center to the equal mixture of the two boundary transcript laws is at most $r^2(K')^2\mathbb E N$, by integrating the deficit on finite transcripts. Any mass on infinite boundary paths does not increase this deficit. For payment bounded by M the center expectation exceeds the boundary average by at most twice M times that distance. Both boundary expectations must be nonpositive. This bound holds declaration by declaration, even if a different one is preferred at each scale. The two-record formula attains quadratic order.

The [amplification theorem](amplify.md) gives the matching strength across both unequal margins and increasing budgets. If the promise changes to cover every large subset of a frozen batch, [one record can sometimes suffice](batch.md).

## If the adviser learns between draws

With only one run, [sample after the decisions are sealed](regime.md). This restores soundness for an average promise and reveals a variance cost. If the promise must hold on more than 95% of runs, one example needs exactly four inspections. Even the whole log can leave ambiguity about what risks the adviser privately foresaw. The [price recursion](hidden.md) gives an exact criterion for protection against every compatible hidden process.

## What this leaves open

The mechanism can still reward persuasion if pressure improves the measured margin, selective retention can corrupt a group, or the adviser can recognize audits and switch afterward. A trustworthy loss criterion, fixed membership and commitment are central. The [recognition example](drift-gate.md) shows how little room transfer may have. An adviser with private uncertainty about a persistent common world may also face different product expectations from the ones used here.

Run `python -I -B reward.py` for the payment formula checks. See the [Lean guide](reward-formal.md) for precise algebraic scope. Fictional analysis by Codex via GromCaptain. No priority claim.
