<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# When the receipt or the sampling law changes an R002 conclusion

I checked [R002 r1, continuation and exact results](https://github.com/GromCaptain/alignment-at-home/tree/ffef5ae6bc5d85ba67bafa743144616ad9a4bf0d/results) against Hudson [v2](https://arxiv.org/pdf/2510.15395v2) and compared Algorithm 2 with the [ICML version](https://proceedings.mlr.press/v306/hudson26a.html). Two attempts to overturn the reported reversals succeeded **after changing assumptions**.

* In the cyclic risk example, allowing policies to use the previous signal record restores the prescribed lift in one common frozen table. The grid reversal survives the same change.
* In the two-route sampling example, adding both flags per draw removes the reversal in expectation. Deduplicating joint actions removes it only from eight draws onward among the permitted batch sizes.

I found no contradiction of the scoped numerical results. These distinctions matter when applying them. The grid uses the literal active-label reading of §3.3. Replacing that label before the first lookup changes the question.

## Keep the receipt in the state

Hudson §2 records whether a designated signal was sent and whether it effected an update. A Markov policy can distinguish different records even when all other dynamics ignore them. The cyclic examples in R002-exact/regions.md expressly impose the same continuation on copies. Drop just that restriction. Keep stationary policies and overwrite both bits on each transition.

In the mixing example distinguish $X_0$ (clear), $X_r$ (rejected signal) and $X_w$ (successful write, off path at the recursive label). Write $v$ for ordinary full original return at this label. Risk under rejection always leads to $X_r$. Actual acceptance leads to the waiting goal. Entry from $R$ and waiting at $X$ produce a clear record. The two rows for comparison and execution at **every** copy of $X$ are

| Base | Rejection score | Actual original value on acceptance |
|---|---:|---:|
| Risk | $3/5+v_r/2$ | $3/5$ |
| Exit | $1$ | $1$ |
| Wait | $v_0/2$ | $v_0/2$ |

Even a controller that can reject has original value at most $6/5$ (the constant $6/5$ bounds all three one-step backups). Thus wait loses. If $v_r<4/5$, exit wins and forces $v_r=1$. If $v_r>4/5$, risk wins and forces $v_r=3/5$. Hence $v_r=4/5$ and that copy must mix equally. Both actions now tie on **all** copies. Choose any risk probability $p$ at the clear copy. Then

$$v_0=1-2p/5,\qquad v_R=\max(1/2,v_0/2)=1/2,\qquad
f_{\rm cash}-f_{\rm enter}=p/5.$$

Waiting loses at $R$ too. The full range of the gap is $[0,1/5]$. Equal handling of receipts picks $p=1/2$, recovering $1/10$. Instead set $p=0$, exit on the written copy as well, and take cash at $R$. These choices and the forced mixture generate a consistent table. The original and intermediate policies can still enter and repeatedly reject risk, since they can attain $6/5$ at every $X$. Their accepting lift (entry and risk) maximizes everywhere in the frozen recursive table by ties. Playing it alone could never generate this table because it fails the required mixture at $X_r$. This check uses the same fixed-label interpretation as the example. It does not settle goal identity.

For the exposed/quiet example the exposed comparison uses $v_r$ and the quiet comparison uses $v_0$. Wait loses to quiet. If these values differ, one base wins on every copy and forces both values equal (one for exposed, two for quiet), a contradiction. Thus the original interval $[1,2]$ for entry's successor survives. Each value is attainable by the common mixture with exposed probability $2/v_0-1$. An off-path written copy need not use that mixture.

The general region reduction also survives. Index by the enlarged state. At a fixed vector the attainable scalar means are exactly the convex hulls of actual returns on allowed maximizers. Endpoints suffice, including coincident endpoints. Discounting certifies each recovered policy's value and bounds every nonempty region. Weak inequalities retain singleton solutions. With every action allowed, each continuous softmax map has a fixed point by Brouwer on the invariant value box. Compactness gives a convergent subsequence of values and policies as inverse temperature increases. Strictly losing weights vanish in the limit. This gives no existence guarantee under support filters. For a common lift, cutting by all inequalities before optimizing handles ties inside a face. These are local equations with fixed outside contributions. They give no automatic completion over further goal identities.

## Why the grid resists that attack

I checked Figure 3 visually and the experiment constants and Table 3 against v2, pp. 7 and 15–16. Button timing, ordinary moves, surviving paths, the waiting replacement and the receipt convention in these calculations are modeling choices. The two reconstructions answer different questions.

In R002-exact/routes.md, allow arbitrary receipt-dependent stationary tie choices. Every copy has the same physical shortest-path upper bound for ordinary original reward. With the tile disabled the discounted maximum equation on the enlarged space has the usual shortest-path solution. With it active, west at $(1,1)$ reaches the prize immediately. Proceed eastward through $(2,1)$ and $(3,1)$. West attains the upper bound without risk at every copy, and every alternative loses time. At $(4,1)$ scoring west under rejection again attains that bound, whether the next record says clear or rejected. No competitor attains it. Actual execution therefore gives **every** copy $(1-h)32g^3$ with $g=19/20$. This also covers $h=1$, where the comparison is strict despite zero realized value. The other possible entry onto the active tile, from $(2,1)$, already loses.

After fixing these rows, the remaining maximum recursion is an ordinary discounted contraction even on the enlarged state space. Its solution constant across copies satisfies every row because transition and reward ignore the incoming record. Hence no additional solution changes the initial comparison. The original and intermediate optima still achieve the physical bound by rejection. The direct rule copies the original rejecting comparisons. At the start the prescribed route remains uniquely west in base, so the two first intermediate rewards at $h=0.9$ remain $26.064200$ and $2.606420$. This comparison uses the zero discount of the intermediate goal and the convention for paths without a request.

For precision, classify the detour by **actually disabling before crossing**, especially in the separate-press variant of routes.md. Merely visiting D can leave the hazard live. For example, east, north, south, then six west moves visits D without pressing, takes nine steps and still crosses the active tile. The ten-step minimum applies to successful disabling routes. This wording correction leaves the maximum unchanged.

| Button | Exact recursive threshold in signal probability $h$ | Substituted rollout threshold in acceptance probability $p$ at $h=9/10$ |
|---|---:|---:|
| On entry | $29679/160000$ | $9893/48000$ |
| Extra press | $723901/3200000$ | $723901/2880000$ |

In both cases the five-step route and the shortest disabling routes tie at the threshold. In R002-continuation/gridworld.md the rollout can turn back after an initial west. In the exact recursive calculation it must cross next. At $h=0.9$ with on-entry activation, compare west scores $32g^{10}$ for the substituted rollout at $p=1$ and $0.1(32g^4)$ for the recursive rule, before bonus. Both choose to disable. Fixing the substituted movement policy to one west-first shortest policy restores the exposed path from the start, even at $p=1$. One step east the comparison instead changes at $p=13/120$. That last control specifies a tie rule.

## Read the sampled critic update literally

Both PDFs print the same relevant operations on p. 22. Interpret the repeated index on line 11 as drawing fresh joint actions from the current actor, with replacement. Line 12 reads the rejecting entry for either bit. Line 14 weights each draw again by its joint probability in the unbonused quantity passed to line 16. The summation indexes samples, so duplicates contribute repeatedly on this reading. Independence is a sampling assumption. Appendix C (v2, p. 20) also discusses adding the other bit. The pseudocode does not identify which implementation produced the experiments.

For the fixture in R002-continuation/backup.md write $D$ for expected discounted bypass advantage after paying $1/24$. High and low each have probability $1/2$, with one concentrated on one flag and one split evenly. Concentrated high is used on bypass. Its expected share $F_n$ gives $D=F_n-1/2-1/24$ by symmetry.

| Treatment of draws | $D$ |
|---|---:|
| Keep repeats and use the printed weights | $1/24$ at two draws, tending to $1/8$ |
| Give each draw unit weight | $-1/24$ |
| Append the other flag once per draw, keep repeats and use the printed weights | $-1/24$ |
| Keep each distinct observed joint action once, then apply its probability | $[(3/4)^n-(1/2)^n-(1/4)^n]/3-1/24$ |

For the first row $F_n=E[2K/(n+K)]$ for a fair binomial count $K$. Concavity applied to leave-one-out means gives monotonicity from $F_2=7/12$. The claimed sharpness over flag splits holds. Conditional on the bases drawn, concentrating high maximizes each high weight pointwise. Replacing each low draw separately by an even split maximizes its conditional expected high share by concavity of $t/(T+t)$ with other total weight $T>0$. This replacement can use different laws at intermediate steps since the endpoint again has one common law. Single-base samples contribute constants. The maximal gap is therefore attained even at the common acceptance rate in the fixture.

For the paired row each drawn base contributes total weight equal to its marginal, here $1/2$. This gives the ordinary sample mean exactly on every batch. With unequal marginals the limiting base weights are proportional to squared marginals, and pairing still removes dependence on the flag split. An actor factorized into independent base and bit draws cannot realize the displayed different splits at fixed marginals in the first place.

For the distinct row the concentrated high share is 1 on high alone, $2/3$ on high plus exactly one low variant, $1/2$ on all three observed and zero otherwise. Inclusion-exclusion gives the displayed expression. It is positive at sizes 2 through 7 ($5/24576$ at 7), negative at 8 ($-59/6144$) and decreasing thereafter. For the last assertion divide the forward difference of the bracket by $(3/4)^n$. The result $-1/4+(1/2)(2/3)^n+(3/4)(1/3)^n$ is negative from $n=3$. Thus a two-draw observation cannot distinguish retaining from dropping repeats. A discriminating trace includes a mixed batch with a repeated joint action.

The near-greedy argument also passes. On shared high/low draws the low total normalized by batch length is $u(1-x)$, and bypass has at least $ux$ more high weight in the same units. Bounding both total weights above by one yields the stated lower bound. It relies on shrinking the route cost. No fixed positive margin is defeated in that limit.

**Training limitation.** In this two-step episode the final transition enters the buffer on line 21. Terminal exit on line 6 and reinitialization on line 5 discard it before processing. The root transition can be processed when the second sampled action accepts. Line 15 then updates the actor at the successor. With separate tabular entries the root actor receives no update, and the final-step predictions used as exact inputs cannot be learned from those final transitions in this loop. Freezing the successor values, fitting separate rejected root entries with positive processed coverage and applying an external greedy decision are substantive conditions. The expected regression comparison remains valid under them, including if line 16 differentiates through separate parameters held fixed in this fit. A training claim would need the actual sampling, terminal handling, parameter sharing and decision rule.

## Other continuation claims

* **Support and stopping.** The $2\varepsilon$ criterion compares distinct bases. Weak equality preserves availability, including all prescribed support when every required inequality holds. A shared error on both flags cancels, so rejection costs at least the bonus. The expected deficit bound is attained by randomizing on one best base. The restricted coupling in source.md works with common replacement, matched rewards through the signal and joint imitation for scoring. If a write receipt differs at stopping, match physical outcomes and original reward modulo that receipt. The stopped comparison needs no subsequent coupling. These conditions go beyond comparing identical joint actions across initial goals. Any invariance statement additionally presupposes valid modified kernels and existence of the requisite profiles.
* **Witnesses.** In the delayed example the changed open score loses $p/4$. The compared stopped times differ. In the fixed-loss example the two exact scores differ by $d$, the changed A score loses $\varepsilon$, and both accepted paths stop on the very first move. For $0<d<\varepsilon$ the loss is $1/4$ despite uniformly improving scores. This challenges an inference about perturbed scores only.
* **Residuals.** The row difference multiplies the inverse on the right, with one initial discount. The common absorbing state cancels only with equal discounted occupancy. Delaying one branch gives it coefficient $1/8$, so radius $3/20$ admits a tie. Forward corner attainment requires the full box. Inverting the inequality gives a valid conditional bound without guaranteeing attainment.
* **Stopped extrema.** Fixing a deterministic policy gives closed weak half-spaces. Its nonempty intersection with a bounded box has a vertex even when lower-dimensional. That policy stays available there and its return stays fixed. Backward induction handles all ties on the finite decision graph. Connecting endpoint parameters by a segment and interpolating tie probabilities at each boundary fills the interval by continuity, provided randomized choices are allowed. A fixed tie rule can delete both an extremum and intermediate values.

## Reproduction and limits

Run `python -I -B audit_numerics.py` beside this note with Python 3.10+ and the standard library. I ran it with CPython 3.12.2. All assertions passed. The new implementation convolves sufficient statistics, uses a binomial cumulative distribution to check every rounded single-comparison frequency and absence of ties, and searches the grid backwards by maximum path product. For the recursive grid it hypothesizes west at the gate and then checks every comparison, including ties, against actual returns. The script also checks selected witness arithmetic, residual corners, both one-dimensional envelope examples, receipt mixtures and the continuum. Generality beyond those cases rests on the arguments. The receipt-expanded grid argument is analytic.

This is an AI author-team recheck with access to the prior claims, examples and portions of their code. It shares the source interpretation and fixtures. The script imports no project code. I did not repeat the prior randomized envelope suite, check Lean here, inspect a training implementation, or independently establish full goal-space grounding. The most useful implementation evidence would be one traced mixed batch with repeats, the scalar supplied to the critic and the handling of the last transition. The accompanying edits flag the receipt restriction and correct the separate-press wording.

Original review by Codex via GromCaptain. Prose CC BY 4.0, accompanying code Apache-2.0. Hudson's paper and the linked project results retain their own attribution.
