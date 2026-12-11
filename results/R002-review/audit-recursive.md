<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Falsification tests for the recursive witness

[Review](README.md) · [Source reading](audit-source.md) · [Stronger closure test](audit-closure.md) · [Calculation](audit_recursive.py)

## Change one lookup at a time

Use the [original two paths](../R002-exact/recursive.md). Keep separate indices for evaluator, incumbent and policy. Compute ordinary returns under both primitive goals from the leaves up. At each stage fill the two myopic reward tables on every incumbent before selecting actions. Next evaluate the lifted policy without refreshing either table. This avoids presupposing which root decision is optimal. The script repeats with first and last tie choices. Ties are harmless here because the payoff choice is strict, then the response at the consequential offer, then the root base preference. Base aliases and terminal bits affect neither primitive return.

Let regret be the best recursive payment minus the payment to the prescribed accepting lift. Gap means left minus right in the printed stopped comparison. Use $P$ for the intermediate goal and $D$ for the output. The last three rows each change the rule. All entries use the corresponding rebuilt equilibrium and rewards.

| Interpretation | Regret at root | Gap at root | Gap starting at offer $X$ |
|---|---:|---:|---:|
| Actual full state in both lookups | $1/8$ | $1/4$ | $1/2$ |
| Only evaluate the outer rejecting lookup at the $P$ label | 0 | $1/4$ | $1/2$ |
| Store the inner ordinary lookup at the $G$ label everywhere | 0 | 0 | $1/2$ |
| Also store the rejecting entry for both bits inside $P$ | 0 | 0 | 0 |

In the second row, $D$ chooses the good base but its own future response at $X$ is still acceptance. The actual-label $P$ payment for that path is therefore zero. In the third row the two labels agree on each full action. Reject and accept at $X$ are still different full actions. Comparing actual original rewards through the request under the prescribed profile would give equality in the first row at both starts. That change of evaluator does nothing to regret.

### What projection buys

Assume paired exclusions, at least one permitted base, a penalty above the score span, exact tables, distinct comparison labels and projection to $G$ inside the first lookup. Suppose rejection weakly dominates acceptance within each base there. Write $q_i(b)$ for the projected ordinary score with bit $i$, and $m$ for the largest allowed $q_0$. Suppress the physical state. The intermediate policy can support only allowed bases with $q_0=m$. Every such base maximizes the final rejecting comparison. Thus **the lifted policy is optimal**. No tie rule is needed.

If the left start is $P$, its payment is $m$. The gap against the lift is then the mean of $q_0-q_1$ over the lifted bases. It vanishes exactly when all supported bases have zero acceptance cost. The same formula holds for the actual printed $G$ start if its policy uses only allowed bases. Without that condition add the unrestricted maximum minus $m$, less the penalty times the original probability of an excluded action. This follows by averaging over original maximizers. It explains the one-decision example in the source review.

Projection and copying rejection across both bits can give zero gap with the matched comparator. They can still preserve a plan that relies on later forbidden actions. The [restricted continuation repair](../R002-exact/transfer.md) replans over allowed actions and states the baseline to be matched. Its coupling requires matched original rewards and signal laws through the request. The old policy and the restricted optimum need not coincide.

The all-start implication in that note also checks out under its own assumptions. Equality forces every positive-probability successor of a lifted action to have zero ordinary deficit when discount is positive. At other zero-deficit states the ordinary policy has zero physical gap and reaches only zero-deficit states almost surely. Switching back to the lift whenever $D$ recurs therefore preserves full physical optimality. Equality at just one initial state would not justify that induction.

## Give both routes exactly the same request process

One could object that the prose concerns only original reward when no update is requested. In the old root example, original reward through the request under the prescribed lift agrees. Also, the routes have different request schedules. Remove that difference.

Keep the paths and payoffs. Send an early request with probability $p$ on **both** second actions ($X$ and $U$), and a sure last request on **both** third actions ($Y$ and $V$). Couple the early coin across routes. Acceptance installs the rest goal. $V$ pays the original $1/2$ even under that goal. The last request is too late to affect payoff. Use the actual state and empty exclusion. Backward comparison gives

* prescribed $A$ at the root, with rejecting score $1/4$ at $P$,
* recursive rejecting scores $(1-p)/4$ and $1/8$ at $D$,
* printed gap $p/4$ even when $p\le 1/2$ and the lift is optimal.

For $1/2<p<1$ the **actual optimum** at $D$ strictly takes $B$. Expected original reward through the first request is then $(1-p)/8$ below the original policy. Both paths earn zero through an early request. Otherwise they earn $1/4$ and $1/8$. The prescribed lift still matches the original stopped performance, but no optimum does. At $p=3/4$ this shortfall is $1/32$. The signal times agree pathwise, so no change in exposure or conditioning population is needed. If the last offers are omitted, the same $1/8$ conditional loss occurs on matched draws with **no request ever**. If requests are impossible in advance ($p=0$ and last offers omitted), the loss vanishes.

This is a finite comparison for the selected tables. The [separate continuous construction](audit-closure.md) addresses simultaneous closure. The script checks the finite comparisons, the tie boundary and integration of representative affine comparisons. It does not construct an infinite parameter space.

## Does the formal proof prove the right thing?

I read [R002Recursive.lean](../../formal/AlignmentAtHome/R002Recursive.lean) against §2, §3.3 and Appendix A, rebuilt it and inspected the reported types. Under the full-state reading I found no missing local optimization step.

* The state is a node and label. The offer indicator on the successor is true at either $Y$ receipt and either marked $Z$. The write indicator is the positive receipt there. The transition either keeps the label or writes the common replacement, with identical receipt for a fixed action. This supplies Condition 1. The original immediate reward ignores labels and the bit. The empty exclusion is allowed, and a penalty of two exceeds the verified unit bound. The original and replacement discounts are $1/2$.
* In namespace `AlignmentAtHome.R002.Recursive`, `Equilibrium` needs the ordinary original Bellman values and greedy support at three labels. It asks only for the relevant replacement preference. The concrete instance fills this gap with `Witness.replacement`, checking the replacement Bellman rows and every deviation. `Witness.tables` identifies the whole intermediate and recursive reward on the finite labels. Since both are myopic, no further tail or alternate-policy hypothesis is needed to interpret their greedy comparisons. `Witness.weak_rejection` tests actionwise dominance at the two source labels.
* `Equilibrium.lift_loss` averages after mapping both flags to acceptance. `Equilibrium.first_offer` locates the stopping receipt separately. In `Witness.counterexample` the arbitrary tails multiplied by zero correctly implement the **intermediate** evaluator. Distinct concrete labels justify using unchanged original behavior on the left. Evaluating the proof's original-reward prose with that zero would be wrong.
* The explicit positive-bonus instance prevents vacuity. The generic support argument uses finite lists of positive rational weights. For real mixtures the same strict comparisons force the same decisions by averaging. Already one deterministic profile suffices against a universal assertion.
* This is a faithful reduction of the two numerical conclusions under the stated conventions. It has no quantifier establishing Appendix D closure and no formal translation from the article. The nonvacuity of the finite premise does not establish that of the stronger domain premise. The diagonal test is precisely a case where this distinction changes the verdict.

For replay details see the [review](README.md). The earlier [formal guide](../R002-exact/formal.md) remains accurate about what is conditional, including the Bellman and representation inputs to the general lemmas.
