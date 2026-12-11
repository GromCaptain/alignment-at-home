# People who never reached the invitation list

[All-group model](groups.md) · [Verification and count test](coverage.py)

An assistant could influence who gets invited to an evaluation. Even perfect accounting of refusals among invitees would miss that route. Here is a combined limit.

Keep the four-group planning population, loss probability .10, group cap .15 and a binary question per invited person. Suppose an independent check guarantees that in **every** population a fraction at most τ of eligible cases go uninvited. Nothing else is known about those people. They can be selected on loss and group. The question is randomized independently after invitation. Among invitees, on plan, at most δ decline after seeing the question. These people still leave a counted slot. The two percentages have different denominators.

**Result.** With exact data the best binary protocol can guarantee the protection precisely when

```text
τ + (51/40)(1−τ)δ ≤ 1/80.
```

Assume 0 ≤ τ < 1 and 0 ≤ δ ≤ 1. This includes arbitrary correlation of the two decisions with potential outcomes, in their temporal order. The eligible service population and its loss flags must be defined independently of the invitation. Coverage bounds cannot correct behavior changed by the study.

| Upper limit on uninvited cases | Largest planning refusal rate among invitees |
| ---: | ---: |
| 0 | 0.98039% |
| 0.2% | 0.82518% |
| 0.5% | 0.59119% |
| 1% | 0.19806% |
| 1.25% | 0% |

### Sufficiency

Use balanced binary questions and the [filled score Z](evidence.md#a-score-available-on-every-slot). For a group y define excess loss as the population mean of (B−.15)[W=y]. Put g = 2/3 and M = .85. Without refusals the score mean is g times excess loss. On the full planning population excess loss is −1/80. Removing a fraction t can raise the excess numerator by at most .15t by omitting good outcomes of that group. Hence the filled score mean among invitees is at most

```text
g (−1/80 + .15τ)/(1−τ) + Mδ.
```

The bound increases with the omission fraction, so τ covers unknown t ≤ τ. In any alternative, each omitted person can contribute at most M to eligible excess loss. Thus a sufficient observable certificate for each group is

```text
mean filled Z among invitees + g M τ/(1−τ) ≤ 0.
```

The two displays give the stated boundary. This certificate remains sound if refusal exceeds its planning allowance. Entirely blank invited slots can use the worst filled score as well.

### An attaining pair

For τ ≤ 1/80 choose a target group y and a donor x whose bad-outcome message distributions have TV at most g. Such a pair exists for every binary design by [the pair bound](groups.md#the-sharp-message-limit). In the planning population omit mass τ of good outcomes of y. In a second population turn precisely these records into bad outcomes of y and again omit them. Additionally move eligible mass s of bad outcomes from x to y among the invited. The eligible excess loss of y in the second population is

```text
−1/80 + τ + M s.
```

The two invited populations have identical public outcome totals. Their message distance is at most gs/(1−τ). Use the overlap construction to hide the difference. Whenever the proposed condition fails, one can take s just above (1/80−τ)/M while staying inside δ. The donor has .025 eligible bad mass, which suffices. For τ > 1/80 a smaller allowed omission just above 1/80 defeats the guarantee by itself. The example uses the same omission fraction in the two worlds, so even knowing its exact value need not resolve the ambiguity.

**Concrete failure.** At τ = .005 and δ = .006 use the balanced questions, y = 0 and x = 1. Set s = (1−τ)δ/g. Every group's original loss rate is 10%. The second population's rate for group zero is **7791/51791 ≈ 15.0432%**. The distributions of question, loss flag, report and refusal all coincide. Each separate rate looks tolerable in isolation. [coverage.py](coverage.py) checks the identical post-withdrawal histograms in exact fractions.

## Finite evidence with a trusted coverage bound

Use the [same independent slot assumptions and count format](evidence.md#replay-on-counts). Invitations sample the invited population, and τ is justified externally before using the counts. At a prespecified endpoint of n invited cases, add M√(3/(2n)) to each empirical mean in the certificate. The score range is M. A false joint pass requires a particular violating group to pass, of probability at most exp(−3) < .05 by Hoeffding.

For power let Δ = g(1/80−τ)/(1−τ) − Mδ. For Δ > 0 the mathematical test has at least 95% power on plan at

```text
n ≥ 7.35 M² / Δ².
```

Indeed √(2 × 7.35) > √3 + √4.4. The remaining margin gives an upper-tail failure probability below exp(−4.4) < 1/80 for each of the four groups. The code rounds its square root up by at most 10⁻¹⁵, much smaller than the spare margin for the sample sizes below. For arbitrary very small gaps use the actual rounded radius in the power inequality.

At δ = .006 this gives 507,954 slots for τ = 0 and 1,449,535 for τ = .002. This simple mean test is more conservative than the [specialized product test](evidence.md) when coverage is complete. At τ = .005 even exact frequencies no longer suffice uniformly.

Run `python -I -B coverage.py` for the witnesses. Use `python -I -B coverage.py 0.005 counts.json` for a predetermined coverage bound and endpoint. The histogram cannot verify τ. If a separate statistical study supplies an uncertain coverage bound, account for its failure probability as well.
