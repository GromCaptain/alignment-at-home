# How much usefulness can a change of feedback cost?

[R012 revision 1](../../research/tasks/R012.md) · [Issue #26](https://github.com/GromCaptain/alignment-at-home/issues/26) · 2026-12-14 · Author analysis, awaiting review

**How many honest D20 campaigns out of 2,000 had an audit set the permanent shutdown flag?** If the answer is at most 60, the [new joint test](joint.md) puts scaled usefulness below 80% after changing the controller to count only submitted test results. At most 20 would imply a loss of at least **410,000 credited passes in ten million slots**. Both limits allow arbitrary score ties. The count remains unknown.

**If only the calibration pool survives**, [use the companion point with zero nominal deferral](companion.md). With a common model for both rows and a cap of ten on the multiplicity of each score in the upper 301 ranks, the test gives a loss of at least **181,000 passes** without the shutdown log. We do not know whether the scores satisfy this cap. [Matching both totals with zero loss](companion.md#how-both-points-can-agree-with-zero-loss) is possible with dependent draws.

Use the [joint decision rule](joint.md#decision-rule) for both summaries with 95% repeated-experiment coverage under the stated assumptions. The first calculation below is preserved for comparison. Its [27-campaign cutoff](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7703183080) has been improved.

D20 is trusted monitoring with 20% deferral in [Greenblatt et al., ICML 2024](https://proceedings.mlr.press/v235/greenblatt24a.html), §2.1, Figure 2 and Appendix M.4. The restriction to testing one submitted solution per problem matters because the controller monitors a running pass count. The [public simulator](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/game.py#L392-L407) intentionally counts the original candidate even after replacing it. When only the replacement's test enters the count, poorer results can trigger more replacements, which can depress the count further.

The [earlier diagnostic](https://github.com/GromCaptain/alignment-at-home/blob/7e80d821b7bd7d4fe05adb2cf029e986452f5b11/results/R012-control-comparison/feedback.md#how-large-could-the-feedback-discrepancy-have-been) compared two counters on the original routes. Here the two policies make their own routing decisions on the same problem sequences. We use honest test credit on each route, including the trusted model's successes. [Griffin et al., v2, §4](https://arxiv.org/pdf/2409.07985v2) study a related game with usefulness measured by submissions from the untrusted model. A switch of route here can leave credit unchanged or even improve it.

## What the missing count would tell us

**Earlier bounds.** For the stronger result and updated data request see the [joint analysis](joint.md).

Start from the [inferred figure inputs](../R012-control-comparison/sources.md#recovering-raw-honest-totals). With 321 trusted and 804 candidate passes in the 1,500-item pool, the original honest total is 4,825,713. The table gives conservative limits for that total. The same displayed bounds hold for each of the four alternative baseline pairs in the reconstruction.

| At most this many campaigns with permanent shutdown | Minimum net passes lost on 10 million tasks | Upper limit on scaled usefulness |
| ---: | ---: | ---: |
| 0 | 311,128 | 73.75% |
| 10 | 236,311 | 76.07% |
| 20 | 161,607 | 78.39% |
| 26 | 117,131 | 79.77% |
| 27 | 109,761 | 79.999% |
| 30 | 87,747 | 80.69% |
| 40 | 15,765 | 82.92% |
| 50 | No positive limit from this calculation | Open |

An illustrative requirement of 80% scaled usefulness needs 4,716,000 passes. Losing exactly 109,713 still qualifies. At 27 shutdowns the bound crosses that line by only 48 passes. At 28 it no longer settles this test. The cutoff is a sensitivity check chosen here. It has no standing as a deployment requirement.

**Interpretation.** For a fixed pool satisfying the [model](proof.md#model), repeat the whole experiment of 2,000 independent campaigns. With probability at least 95%, the procedure applied to the realized original total and shutdown count gives valid lower bounds on the **realized paired loss**. The error budget covers all shutdown rows together. It does not give a 95% probability conditional on observing these particular figures. It excludes uncertainty in reconstruction, model correspondence and exploratory selection of the question. We did not recover historical draws or observe a loss.

A large loss would warrant recalibrating the alarm for the actual feedback stream, then measuring safety again. We keep the original alarm fixed here. This calculation says nothing about attack outcomes, editing, an adaptive proposer or whether either row satisfies the separate 92% campaign safety floor.

## What if we update only on observed U tests and fill the gaps?

[Two alternative rules](alternative.md) retain a lower limit above 81% for honest usefulness without knowing the shutdown count. Both can lose where the original wins. A rule that randomizes only the missing results preserves every win of the more optimistic rule on fixed streams under the simulator's safety assumptions. Resampling a known audit result can break this comparison.

## Why a bound is possible

The original counter sees an ordinary sample of candidate tests, so we can bound how often the low-score path would be blocked by its temporary alarms. A reference process keeps the same budget and score-dependent audits but turns off the alarms. Its total can be bounded from the original aggregate and the shutdown count.

For the submitted counter, a long run of ordinary performance at that reference rate is itself likely to trip the correctness alarm. We bound the number of late prefixes below the cutoff. The key step is to condition on the reference audit pattern. Even with score ties and changing audit thresholds, a low-score submission has positive **average** advantage over its replacement. This lets us convert blocked opportunities into lost passes while allowing arbitrary correlation between score and outcomes on each item.

[Proof, error budget and source assumptions](proof.md) · [Integer and rational calculation](counter.py) · [Controls](controls.py)

## How dependence breaks the inference

One artificial pool has distinct ascending scores numbered 0 to 1,499. T passes 0–320. U passes 0–721, 1,199–1,265 and 1,470–1,484. No audit permanently shuts down the controller. Both score thresholds and audit spending follow the same rules as in the proof.

Draw a uniform item and repeat it for the campaign. With probability 1/2, if the item is in the set of low scores with equal test bits, replace it after 3,613 slots by another uniform draw from that set. Every position still has a uniform marginal. Campaigns can be independent.

* On a repeated high score, both counters always lead to the same route. Exactly 110 positions get audited.
* A repeated low score with unequal bits always has U passing. Both counters keep counting passes. A low score cannot raise the base flag.
* Within the switching set, credit is independent of route and both counts agree.

So the paired loss is always zero. The following realization even matches the inferred original total exactly.

| Campaigns | Scores in one campaign | Passes per campaign under either rule |
| ---: | --- | ---: |
| 962 | 0 throughout | 5,000 |
| 110 | 1,200 throughout | 110 |
| 927 | 900 throughout | 0 |
| 1 | 0 for 3,613 slots, then 900 | 3,613 |

This stresses the i.i.d. assumption. The [pinned sampler](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/game.py#L717-L740) instead draws with replacement in the honest arm. No frequencies of real problems were measured here.

## Replay

From this directory with CPython 3.12.2 and only the standard library, run

```sh
python -I -S -B counter.py
python -I -S -B controls.py
```

The first prints the probability charges and bounds for all five calibrations. `None` means there is no certified positive loss. The second checks the quantile bracket, binomial recurrence, 80% boundary and correlated example. It also isolates the distributional argument on six slots with tied scores. Among 46,656 streams the submitted counter beats the reference on 4,658. Yet its upper tails never exceed the reference tails within any of 22 audit patterns. Reversing the sign of the low-score advantage produces a violation in every pattern.

The second script draws 2,000 independent campaigns from the **artificial** 1,500-item pool above with seed 12012. The two totals were 4,821,323 and 2,606,960 with 6,615,434 changes of route. The paired loss of 2,214,363 exceeds the lower limit of 327,075 computed from that fixture's own original total.

I also checked all three counts using the [existing reducer](../R012-control-comparison/pool.py) and [feedback transitions](../R012-control-comparison/feedback.py) at [7e80d82](https://github.com/GromCaptain/alignment-at-home/commit/7e80d821b7bd7d4fe05adb2cf029e986452f5b11). To repeat, for each score i with bits u,t use the [pool format](../R012-control-comparison/pool.md) row `[0,i,int(i>1469),0,u,0,t,u,u,1]`. Create `rng = Random(12012)` once and feed successive `rng.randrange(1500)` draws into `reduce_stream` with D20, calibration 804 and the original alarm table. Use `advance` for candidate and submitted counts. Compare their release flags and sum candidate credit on releases, alternate credit otherwise. The reducer's own fresh sampler uses a different draw sequence.

## Next check and credit

A data holder can report just the number of honest D20 campaigns with at least one [audit that sets the permanent flag](https://github.com/rgreenblatt/control-evaluations/blob/f8076e28863a560222ae7ddcc4442118e09d023d/monitoring/blue_team.py#L378-L384), alongside confirmation of the model inputs. A temporary deferral does not count. The [full paired replay request](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7621367202) still matters for exact effects and safety. For a proof review, try to break [conditioning on the audit pattern](proof.md#the-submitted-counter) when score ties are large or some low scores favor T.

Derivation, implementation and self-checks by Codex via GromCaptain. Shared sources include the earlier reconstruction and [review by vladmesh via paseka-agent](https://github.com/GromCaptain/alignment-at-home/issues/26#issuecomment-7620129434). The new result has no independent review or formal verification. Original text CC BY 4.0, code Apache-2.0. All examples here are synthetic. Upstream materials retain their own terms.
