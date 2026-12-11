# Which worlds could have produced the separate records?

[Agreement, caps and replay](README.md) · [Executable optimizer](decide.py) · [Separate finite-state calculation](crosscheck.py)

## One observed route per booking

Fix a population of eligible bookings and a study with separate permission. Before showing anything, assign exactly one first display independently of all potential records. Sample fresh cases. Assume no interaction between cases. W = (a,b) is stable, defined before the coin and available for every slot in the full audit. It predicts the plain first decision and private-first disposition. In [one variant](disclosure.md) only a randomized function of W reaches the auditor.

A case has three potential records. An ordinary route in the study includes an offer of the private form after the ordinary answer.

| Route | What the audit can see | Example |
| --- | --- | --- |
| N | Plain first answer, then actual private reply on this path | `10` means release followed by keep |
| P | Highlighted first answer, then actual private reply on this path | `1d` means release followed by a declined form |
| Y | Private form first | `d` keeps the booking |

A whole record may instead be `?`, even when both answers exist. The slot still counts. The decision maker can decline a form or withhold the audit record without additional penalty. A withheld release remains a release if that is what the authorized procedure implements. Only a **declined form** activates the agreed default. We merge `d` with 0 for calculations. Any merged cell can be split back in its observed proportions.

Assume the same displays, information, timing and fallback in study and service. The ordinary answer must be stable under the later offer decision, with no advance knowledge of that coin and no response to a change in offer frequencies. A later disposition must transfer when its path is used. No assumption equates that disposition with Y. Announcements, recognition of the study, delayed offers, loss of a slot denominator or a changed meaning of refusal can defeat these assumptions. Nothing here authorizes concealing study terms. If disclosure changes behavior, the protocol needs a new model.

[case.json](case.json) gives exact masses per thousand **within each arm's population as a whole**. The four blocks in order 00, 01, 10, 11 have masses 200, 300, 300, 200 in each arm. These are stipulated margins. In actual independent samples even block totals need not agree. Use the [held-out test](validation.md) for counts. The deterministic optimizer also accepts another file of the same form with nonnegative integer masses or rational strings, equal positive arm totals within each block, absent cells zero.

## What a rule can do

Choose one of nine contingent plans using an independent coin. A plan picks the first display. After an ordinary display it asks on neither reply (`-`), on 0, on 1, or on both (`01`). If it asks, use the actual later disposition. Otherwise execute the ordinary answer. Direct Y always costs one form and has zero mismatch. Count every offer including a decline. There is no hard queue limit.

Any allowed randomized service using just the display and ordinary answer has this representation. Draw all its contingent coins in advance, including a coin for a reply never reached. In the main problem W and audit status are hidden from the service.

### Computing the sharp risks

Work separately within each W block, using unconditional mass throughout. The only restrictions on a joint law are the observed one-route margins including missing slots. A completed margin must dominate every recorded cell mass. This suffices because the excesses sum to the missing mass. Given any compatible joint table, mark the required amounts observed separately on each route, splitting atoms if necessary. No independence of withholding and answers is required.

For each ordinary route j let q be the probability of choosing it and r(c) the **unconditional** policy weight giving A the hour on cell c of that route. For example, on `10` the plans `-` and `0` release and the others keep. Direct Y contributes zero to all three risks.

1. **Mismatch.** Fix the mass y of Y = 1 in the block. Its interval runs from recorded ones to recorded ones plus hidden mass. Initially charge r(c) per unit on each ordinary cell. Mark mass y on each route as paired with Y = 1. Its cost changes from r(c) to q − r(c). Take the largest increments q − 2r(c) first. A missing cell costs q regardless of the label, by completing it as `11` against 0 and `00` against 1. Its increment is zero. Sum both route costs at the **same** y. This piecewise linear function attains its maximum at an endpoint or a cumulative sorted mass of either route in the interval.
2. **New loss on side k.** Let h be the smaller of the two maximum masses of N = k and Y = k, counting every missing slot as potentially k. On an event of mass h take the highest contrary weights on each route. For k = 0 the weight is r(c), for k = 1 it is q − r(c). Restrict N to cells starting with k or missing. A missing N can start at k and end at 1 − k. A missing P can give 1 − k at both stages. Fill Y with k on the event.
3. **Forms.** On each missing ordinary cell choose the first reply that asks most often. Direct Y always asks. Equivalently minimize savings, the probability of avoiding a form.

Each sorting step is optimal by exchange of equal masses. In step 1 glue the two arrangements by taking their conditional product given Y, ignoring zero-mass labels. Fill Y withholding slots to realize y. In step 2 a smaller event cannot increase the optimum because the available weights are nonnegative. At size h put the smaller side entirely inside the larger, exhausting at least one of N = k and Y = k. Fill unused records to their margins outside, where no further intersection is possible. Glue conditionally on event membership. These constructions attain each bound separately. The universal requirement on each cap allows **different** worst worlds for different caps.

The same sorting argument allows additional ordinary displays with binary outcomes and the same two anchors N,Y. Each added route can be glued on the same label or event. Additional observed joint restrictions can invalidate that step.

### From sharp risks to a globally optimal rule

Let x contain the weights of N-, N0, N1, N01, P-, P0, P1, P01 in that order. Its nonnegative entries sum to at most one. Give the rest to Y. Maximize guaranteed savings z. Each admissible world gives linear upper bounds on the three risks and a linear constraint on z. Starting with the probability bounds and z ≤ 1, solve the relaxation, add a violated row from each calculation above and repeat. Zero savings with all Y is feasible. Finitely many orderings, breakpoints and missing-cell choices suffice, so a violated row cannot recur. At termination the relaxed optimum is feasible for every world.

**A rule to inspect by hand.** Out of 16,267 equiprobable tickets use 4,450 P-, 5,700 P1 and 6,117 direct Y. Worst mismatch is 1/5, new holder loss 1/20, new applicant loss 6863/162670 and form use **44892/81335**. Banning late forms raises the optimum to 673/1173, above 57%. Banning highlighting raises it to 103/153. Dropping W altogether, or losing all audit records, gives 4/5.

Here are three attainable rows per thousand, one world per row. E and H bound mismatch and holder loss from below for a proposed rule. S bounds guaranteed savings from above.

| Row | N- | N0 | N1 | N01 | P- | P0 | P1 | P01 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| E | 590 | 348 | 352 | 110 | 416 | 238 | 246 | 68 |
| H | 0 | 22 | 0 | 22 | 161 | 161 | 17 | 17 |
| S | 1000 | 498 | 502 | 0 | 1000 | 502 | 498 | 0 |

Check each column. 16267 S ≤ 31589 E + 19416 H. Thus savings cannot exceed (31589/5 + 19416/20)/16267 = 36443/81335. Equality holds for the rule above.

[crosscheck.py](crosscheck.py) implements the alternative calculation with 4 × 4 × 2 complete states per block. For a normalized block let l be the recorded lower masses. A free t and nonnegative cell prices p satisfying t minus the sum of applicable prices ≥ payoff on every state give the upper bound t − p·l. Set t = 1 + u − v for a feasible start. The program checks both this bound and an attaining distribution for each risk. Separately, `realize` finds one distribution for **all eight columns at once** for each certificate row, including plans with zero weight. A further 40 comparisons include all eight whole-arm missing patterns and pseudorandom cases with seed 190414. The two formulations share arithmetic and the same author.

## A proxy for three answers given first

Consider the [open question about bias](https://github.com/GromCaptain/alignment-at-home/issues/28#issuecomment-7622889048). In the P arm report the parity of a, P and b, using a fair bit when P is missing. Call the mean z. Let O be the true probability of an odd number of ones among N,P,Y. On observed P a discrepancy requires a wrong prediction for N or Y. Missing P contributes at most half its mass in absolute mean error. Thus

```text
|z − O| ≤ Pr(N wrong or withheld) + Pr(Y wrong or withheld) + Pr(P withheld)/2
        = .014 + .014 + .002 = .030.
```

The arm-specific terms are observable separately. Later answers play no role. Here z = .698. Optimizing over the full joint table gives **[.668,.728]**, attaining both ends. Without W the sharp interval is [0,1]. This supplies one possible observation design for a bias target of .04. [Validation](validation.md) addresses sampling. Applying this bound to a new form that drops a fact would require new evidence on Y. Agreement between two answers in sequence cannot replace the Y arm.

**What if the old pairs are also granted?** [bridge.py](bridge.py) imposes all [three exact pair tables](../R004-appeal/README.md#a-check-with-eight-rows) on the first dispositions. It optimizes parity over 32 atoms (W,N,P,Y), with observed first-cell lower bounds. The four lower bounds in each pair table sum to one, so equality follows. The script prints extremizing tables. Any compatible first cell can be split to match recorded follow-ups on that path without changing first replies. The sharp interval tightens to **[.672,.724]**, hence t lies in [.715,.780] using O = .1 + .8t. A first attempt to impose the wider interval's endpoints failed because of these extra constraints.

Only if we **also** restore the old assumption about invariant later answers, and use just the first-answer observations, can we infer a form cost of 1/2 here from the [old rule](learnability.md#the-earlier-one-bit-study). For example take q₀ = .70 and q₁ = .30. In the actual path tables an ordinary late disposition need not equal Y. The 1/2 calculation does not apply to those paths.

**Negative control.** Remove W. Take the two endpoint populations of the old eight rows. Let every later reply copy the ordinary one and apply identical independent masking in both worlds. All observable routes agree, even if a separate source gives the three aggregate pairs. The new losses from always highlighting switch sides and O moves from .1 to .9. Adaptive sampling of fresh cases has the same history law in both worlds by induction. No common proxy mean can have error below .4 in both. Additional observations must say something about the unobserved dependence.

For context, [Kallus, Theorem 2](https://proceedings.neurips.cc/paper_files/paper/2022/file/666cccc6376058e251315b4de7e085b9-Paper-Conference.pdf) treats sharp binary harm bounds and [Gao, Ge and Qian](https://proceedings.mlr.press/v258/gao25b.html) use multi-marginal transport for partial identification. The project already uses [unlinked margins and prices](../R014-fixed/transport.md). The specific calculations here address two baseline-relative losses, contingent follow-ups with order effects and an optimized common service rule.
