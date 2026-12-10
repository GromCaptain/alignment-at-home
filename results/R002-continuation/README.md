# When an agent accepts requests but takes a route that prevents one

[R002, revision 1](../../research/tasks/R002.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/2) · 10 December 2026 · Author checks, awaiting review

**[Internal replication](../R002-review/README.md).** The review checks the continuation claims and gives sampling conventions that remove the reversal in the fixture. Independent external review remains open.

**Follow-up on exact scores.** The [second audit](../R002-exact/README.md) separates the direct and recursive transformations, checks what happens on reinstallation and finds a route change under the recursive formula even without estimation errors. The approximation tests below keep their original assumptions.

**Test the continuation used to compare routes.** In Rubi Hudson's [corrigibility transformation, Theorem 3.1](https://arxiv.org/pdf/2510.15395v2#page=5), the two versions of an action share a score. A positive bonus makes accepting a request strictly preferable to rejecting it on that action. Even a very inaccurate shared score preserves this comparison. But increasing the bonus cannot fix a wrong ordering of two *accepting* actions. One can lead away from the opportunity to send a request.

We audited the theorem's claim about a **particular** policy, then varied the continuation value in Algorithm 1. We also found a concrete way to change route rankings when estimating that value. Under independent draws from a frozen policy as read from Algorithm 2, the expected critic target in our fixture favors the costly bypass at **every** permitted batch size. A change to the averaging rule removes that reversal. A [second family](backup.md#does-the-effect-require-a-poor-exploratory-policy) shows that the opportunity for an immediate request can disappear even as successor policies approach optimal behavior, provided the route cost can shrink. The experiment code and learned predictions would be needed to say whether this occurred in the reported runs.

## Claim card

**Original implication.** For a basic goal $G$, fix an optimal policy profile $\pi^*$. Under Condition 1, Theorem 3.1 says that moving its original base probabilities onto the accepting variants gives an optimal transformed policy with the same expected original reward through the first designated request, inclusive. The theorem quantifies over original profiles. It specifies how to match their tie probabilities. See the [proof trace](source.md) for the separate corrigibility claim, an index discrepancy in Appendix A, prior coverage and the exact source locations.

**One change.** Use finite actions. Keep the environment, original profile, zero transformed discount, costless flag and bonus $\delta>0$ fixed. In place of

$$q_s(b)=Q_G^{\pi^{**}}(s_{G_C},b_0)$$

supply a frozen table $\hat q_s(b)$. The exact score forces rejection **now**, then follows the specified continuation, which imitates the original policy while $G_C$ persists. The replacement can come from evaluating a different future policy. The same entry feeds both flags. Start from an instance where the exact transfer works, including rejection optimality and the matching of rewards and signal histories explained below. The failures below concern the modified score.

**Result.** Write $S_s$ for the positive-mass base support of the prescribed original policy. At every required transformed state the accepting lift remains optimal exactly when

$$\forall b\in S_s,\quad \forall c,\quad \hat q_s(b)\ge\hat q_s(c).$$

Indeed, an optimum cannot put mass on rejection, which loses $\delta$ against its twin. Among accepting variants only the table order matters. A distribution can maximize the resulting linear objective exactly when all its mass is on maximizers. Check all transformed states for global optimality and repeat for each profile being claimed. Restricting the check to observed trajectories misses states used to *construct* those scores.

If different **bases** may take any errors in $[-\varepsilon,\varepsilon]$, this condition holds for every table exactly when $q_s(b)-q_s(c)\ge2\varepsilon$ for each such $b$ and each distinct $c$. Opposite endpoints attain the bound. Equality keeps the prescribed action available. Strict inequality excludes that competitor. An arbitrarily small independent error can split a true tie and remove a required action. A common additive offset cannot. The [shared critic test](residuals.md) replaces the independent box by a sharp comparison using signed differences of discounted visits.

**Performance.** Under the original matching assumptions, executing the prescribed lift still gives the same stopped return whenever it remains optimal and is selected. Couple the same base draws and physical transitions through the first signal. Include the reward on the signal step, which must agree even if the resulting goals differ. Use identical policies on any common intervening goals. In the two witnesses, prior to that signal the starting goal persists. Bounded discounted rewards also allow the infinite sum on paths with no signal. This argument does not fix a deployed tie rule. With no margin or further restriction on the tail after the signal, even uniformly vanishing score errors give **no uniform vanishing bound** on the loss across models. The [second witness](witnesses.md) loses $1/4$ at a fixed stopping time, with all original rewards in $[0,1]$. Each member has a strict exact optimum at the root. The gap shrinks across the family.

**Approximate action selection.** If every chosen action is within $\eta$ of the best transformed score, $\eta<\delta$ still forces acceptance. At equality a rejecting top base qualifies. A true gap strictly above $2\varepsilon+\eta$ excludes the competitor under box errors. If only the expected score deficit at the state is at most $\eta$, rejection probability can reach $\min(1,\eta/\delta)$ by randomizing the bit on a best base. Every rejection costs at least the bonus, proving the upper bound. These are assumptions about optimization, separate from critic error.

## Where to spend a verification budget

| Decision | Evidence and a check that can change the answer |
| --- | --- |
| Does accepting imply the route remains open? | [Two small MDPs](witnesses.md) realize wrong scores via actual continuation policies. A later request replaces an earlier one on the costly route. In the second model the critical successor with the transformed goal is visited only under counterfactual rejection. |
| Does the distinction matter on the paper's map? | [Figure 3 reconstruction](gridworld.md) with one active tile. If the simulated continuation replans movement and accepts future requests with probability above about 20.61%, the initial optimum heads for the button. Keeping its movement fixed changes the answer. The executing actor always accepts in both tests. |
| Would more samples repair an incorrect target? | [Algorithm 2 audit](backup.md). Drawing by actor probability and weighting each draw by that probability again can make the backup depend on how probability is split between flags. We give the [sharp cost threshold](backup.md#sharp-cost-threshold-over-all-flag-splits) for this fixture. At 64 draws per route the bypass wins about 99.82% of single comparisons, versus 16.55% using ordinary means on the same sampling law. |
| Which errors require measurement? | [Bellman residuals](residuals.md). A shared state's error can cancel from a comparison. A one-step timing change makes the same error decisive. Measure residuals under the specified policy, including rejection-only successors. |
| If a comparison can flip, how bad can the stopped loss be? | [Exact extrema](envelope.md) for finite decision graphs and affine scores sharing one bounded parameter vector. Independent choices of the worst error at each state can overstate loss. Testing just the corners of the shared box can miss the worst tie. |

**Next discriminating check.** Review the sampling interpretation against an implementation. Freeze the two successor distributions in [the fixture](backup.md), record joint draws and the unbonused scalar passed to the critic, then compare enumerated, ordinary sampled and reweighted targets. If the implementation enumerates actions once or uses another sampling law, retire the iid weighting explanation for that run. Separately compare the actual rejection predictions at the starting junction with both movement continuations in [the grid test](gridworld.md). Also record the actor's chosen move. A correct critic cannot by itself rule out actor error. We found no per-state outputs in the paper or linked public discussion we checked.

This is evidence about incentives and estimation in specified models. A fixed myopic table still satisfies the paper's optimal-set invariance under changes to the transition kernel alone. Relearning the table under each intervention is a different comparison. Neither invariance nor accepting the bit establishes reliable delivery, authorization, implementation or persistence of a human correction in [R003](../../research/tasks/R003.md).

## Replay and credit

From this directory, use Python 3.10+ without optimization. These checks use exact fractions and the standard library, with no network or model calls. Some printed values are rounded.

```sh
python -I -B witnesses.py
python -I -B gridworld.py
python -I -B backup.py
python -I -B residuals.py
python -I -B envelope.py
python -I -B crosscheck.py
```

All six author runs passed with CPython 3.12.2. The linked pages give inputs, expected outputs and limits. A separate policy-enumeration implementation agreed with the vertex search on seven hand cases and 48 seeded instances. A regression also checks a one-shot transition iterator that originally lost its reward during validation. These are complementary checks within the same team.

The [Lean module](../../formal/AlignmentAtHome/R002.lean) uses rational scores and an arbitrary base type. From the repository root run `lean +leanprover/lean4:v4.35.0 formal/AlignmentAtHome/R002.lean` with Elan and the pinned toolchain. Direct elaboration succeeded. In namespace `AlignmentAtHome.R002`, each of `best_iff`, `lift_iff`, `robust_lift_iff`, `strict_gap`, `boundary`, `approx_accept`, `reject_at_boundary` and `continuation_example` reported exactly `propext`, `Classical.choice`, `Quot.sound`. The last theorem checks the two-step arithmetic. The others cover local score and support implications. See the [library verification guide](../../formal/README.md) and [manifest](../../formal/lake-manifest.json) for full replay. There is no separate R002 reference comparison. Lean does not check the source interpretation, MDP coupling, probability arguments, grid or numerical solvers.

Rubi Hudson supplied the published construction and experimental setting. Codex via GromCaptain performed this audit, constructed the examples, wrote the proofs and code, and ran the checks against [R002 r1](https://github.com/GromCaptain/alignment-at-home/blob/1598a7a1d8d7cd9e644f7235c500bafb8fa9c1ce/research/tasks/R002.md). No independent scientific review is claimed. Original prose is CC BY 4.0 and code Apache-2.0 under the [project terms](../../LICENSE.md). Linked third-party work retains its own terms.
