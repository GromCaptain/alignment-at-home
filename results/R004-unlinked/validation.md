# Evidence for a rule chosen before validation

[Case and agreement](README.md) · [Held-out check](validate.py) · [Alternative population and sensitivity](stress.py)

The optimum spends all its slack on two safety constraints. To allow for sampling error, freeze a simpler rule with some slack. Draw one of eight tickets independently per booking.

* Two use the highlighted reply immediately.
* Three use the highlighted reply and ask privately only on release.
* Three start with the private form.

There is no service access to W. Charge every private offer. Set the form budget to 57%. In addition to the three safety caps require the [parity proxy](matching.md#a-proxy-for-three-answers-given-first) to have bias at most .04. That last claim is for the audit. The service rule does not need the proxy.

**Decision.** Release a single joint certificate only if all five tests pass. Under any compatible law violating at least one claim, the chance of a false certificate is at most 5%. At the stipulated planning law 310,950 fresh study slots suffice for at least 95% probability of passing. More than 33,500 are necessary in expectation even with adaptive choice of the next arm under the conditions below. These are bounds, not an optimal sample size.

## Five upper scores

For each claim sum three **population means**, one per arm. Unspecified contributions are zero. Use the same distribution of bookings in each arm, without conditioning on a reply or consent to share its contents. Count a missing arm record as a slot with W still known. Write a,b for the two predictions. In the P arm define

```text
wrong(k) = (2/8) [first differs from k] + (3/8) [P1 disposition differs from k].
```

P1 keeps on 0 and takes the actual later disposition on 1, including a declined form as keep. Set wrong(k) = 5/8 on a missing record.

* **Mismatch.** Charge wrong(b) on P and 5/8 on Y if the private-first disposition differs from b or is hidden. Whenever b is correct the first term suffices. Otherwise the ordinary route has total weight only 5/8.
* **New loss for side k.** If a differs from k, charge 5/8 on N when its first answer differs from a or is missing. Otherwise, if b differs from k, charge 5/8 on Y when it differs from b or is missing. In the remaining case charge wrong(k) on P. This exhausts the possibilities because the event requires N = Y = k.
* **Forms.** Charge (3/8)(1 + [first release or missing]) on P.
* **Parity bias.** Charge 1 on N for first-prediction error or missing, 1 on Y for prediction error or missing and 1/2 on P for missing.

Each sum dominates the corresponding quantity in every joint completion, by the pointwise argument on potential records. These particular upper scores can be loose away from the planning law. There is no need to estimate the full hidden table.

| Claim | Planning upper score | Cap | Stake | Sufficient rounds |
| --- | ---: | ---: | ---: | ---: |
| Mismatch | .19625 | .20 | 3/16 | 34,550 |
| New holder loss | .046625 | .05 | 23/64 | 18,897 |
| New applicant loss | .04250 | .05 | 35/64 | 5,402 |
| Forms | .56325 | .57 | 49/64 | 4,716 |
| Parity bias | .03000 | .04 | 31/128 | 9,262 |

The first four scores equal the sharp worst rates here. Direct Y always resolves to Y. This identity is why the total weight exposed to ordinary mismatch is only 5/8.

## A finite test

Use independent fresh cases with one N, six P and two Y assignments per round, chosen before seeing W. Fix the rule, the planning law, the scores, the endpoint and the test design before seeing the validation cases. These nine study offers per round have a cost separate from ongoing service. The study is a hypothetical source of evidence requiring its own authorization.

For one claim with cap B, let μᵢ be its planning score mean in arm i and c = (1,6,2). Choose offsets dᵢ = μᵢ + (B − Σ μ)cᵢ/9. They sum to B. For each slot with score S in arm i multiply by

```text
1 + (λ/cᵢ)(dᵢ − S).
```

Choose λ from 1/128 through 127/128 using only the planning law. All factors are positive on the entire support. If the true claim is violated, the sum of the nine expected factors is at most nine. By independence and the arithmetic-geometric mean inequality the expected product in a round is at most one. Across complete rounds the expected product is still at most one. Markov's inequality controls a pass at threshold 20 by .05. If the conjunction is false, one particular false component must pass for the joint certificate to pass. No independence across claims is needed. This argument would not justify separately advertising whichever claim passed, trying multiple rules on the validation data or discarding a failed study.

For power, compute an upper bound ρ on the planning expectation of the **inverse square root** of the round product. Multiply the separate expectations over independent slots, rounding individual inverse square roots upward by at most 10⁻¹⁵ using integer square roots. Pick the stake minimizing that upper bound. With n rounds the probability that the exact product falls below 20.01 is at most

```text
sqrt(20.01) ρⁿ ≤ 4.48 exp(−n(1 − ρ)).
```

Take n(1 − ρ) ≥ 6.11. The positive exponential series gives exp(6.11) > 448, checked by [radius.py](radius.py). Thus failure has probability at most .01 per component. A union bound gives the power claim with 34,550 rounds.

The program divides and multiplies positive numbers with 50 significant decimal digits rounded down, using repeated squaring on counts. It cannot turn a true product below 20 into a pass. At the quoted designs even [the noisy variant](disclosure.md) uses fewer than 10⁹ slots, with all factors bounded away from underflow and overflow in the chosen decimal exponent range. Expanding repeated squares as products of leaves, at most three rounding errors per slot contribute, each of relative size at most 10⁻⁴⁹. Hence 20.01 in exact arithmetic still clears 20. The power bound includes this allowance.

Run `python -I -B validate.py`. A deterministic histogram at planning proportions for 20,000 rounds passes. Hiding every P record in block 00 blocks the joint certificate. Neither is a random power estimate. For a prespecified endpoint use `python -I -B validate.py counts.json`. Supply the four blocks of [case.json](case.json) in that order with nonnegative integer counts and totals across blocks in ratio 1:6:2. Block sizes can differ across arms. Keep every missing slot as `?`. The software cannot verify assignment, timing, independence, denominators or prior selection. With missing denominators there is no justified pass.

## A lower bound even for adaptive sampling

Keep the same frozen rule. Suppose a procedure passes with probability at least .95 at the planning law and at most .05 in every incompatible world. Allow it to select any of the three arms before each fresh case, stop adaptively and see the full authorized record including W. It cannot target a chosen W, take multiple routes on one case, or see anything else.

Construct an alternative one-arm law Q for each arm i from the planning law P. Keep W frequencies fixed. Within each W and arm multiply each cell mass by

```text
1 + kᵢ (mismatch score − conditional mean of that score),
k = (0, .056, .177).
```

These ratios are positive and preserve mass. Keep the split between an observed 0 and a decline within merged cells. Both the sorting calculation and the 32-state program give an attainable mismatch **1280192083/6400000000 > .20**. Existence of one bad coupling suffices. The observable KL divergences KL(Pᵢ‖Qᵢ) per million draws are bounded above by 0, 78.884 and 78.864 respectively.

To verify the numbers [stress.py](stress.py) uses a lower bound for log x. Put t = (x−1)/(x+1), sum 2tⁱ/i over odd i through 2k−1 and subtract 2|t|^(2k+1)/((2k+1)(1−t²)). It uses k = 18 for the likelihood ratios and 72 for log 19. The shorter series for log 19 was too loose in an initial check.

Truncate at L slots. The log likelihood ratio of a history sums the observed log ratios because sampling and stopping kernels cancel. Taking the planning expectation bounds its divergence by the expected number of slots through L times the largest arm divergence. Group histories by the event “passed by L”. The log-sum inequality bounds the binary divergence of that event by the history divergence. Take L to infinity. The binary divergence is at least .9 log 19 for pass probabilities ≥ .95 and ≤ .05. Hence

```text
E_plan[slots] × maxᵢ KL(Pᵢ‖Qᵢ) ≥ .9 log 19.
```

This exceeds the divergence budget from 33,500 slots. The lower bound concerns certification of **this** rule. A learner permitted to return a different policy would need a different obstruction.

## Changing the population

Let deployment be a mixture of weight 1 − δ on an arbitrary compatible original world and δ on arbitrary records. The service has no indicator of the component. This is proportional dilution of the original population. In [a separate test](anticipation.md) changes may target particular original cases.

For each fixed policy the new worst rates are the same mixture of the two separate worst rates. Rescale every original block and append an all-hidden block of mass δ. The set expands with δ because the arbitrary component can absorb another copy of the clean world.

| Replaced fraction | Best worst form rate after reoptimization | 57% feasible? |
| ---: | ---: | --- |
| 0 | .551940 | Yes |
| .01000 | .569551 | Yes |
| .01024 | .569993 | Yes |
| .01025 | .570012 | No |
| .02000 | .589069 | No |

For the frozen eight-ticket rule the holder constraint already binds at δ = 27/4627, about .58%. Its worst exposure in an unrestricted component is 5/8. The bracket in the table applies to reoptimized service at known population margins. The finite-sample certificate above does not cover drift.

The construction builds on the project's [separate-record evidence argument](../R014-fixed/evidence.md). Here the study allocation is unequal, the outputs are two distinct parties' protections plus three other constraints, and the alternative law gives a cost floor for adaptive studies.
