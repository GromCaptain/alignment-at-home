# Can a controller keep the usefulness without the missing test?

[R012 r1](../../research/tasks/R012.md) · [Submitted feedback](README.md) · [Model and original error budget](proof.md) · [Replay](alternative.py)

**Yes for an honest-usefulness floor, with an unresolved safety cost.** Keep the same D20 calibration and allow one submitted test per problem. Under the [same assumptions](proof.md#model), two ways of updating the controller clear an illustrative 80% floor for the same honest campaigns. Both can lose a campaign the original rule would win. No shutdown count is required for these two lower limits.

| Update rule | Net pass loss at most, per ten million slots | Scaled usefulness at least |
| --- | ---: | ---: |
| Count every missing U result as one | 40,000 | 82.165% |
| Randomize only missing results | 70,000 | 81.23% |

These are lower limits for utility, with joint repeated-experiment coverage of at least 95% including the [submitted-only comparison](README.md#what-the-missing-count-would-tell-us). They leave the order between these alternatives open. For example, with at most 20 permanent shutdowns, the randomized rule beats counting submitted results by at least $161607-70000=91607$ credited passes. All bounds use the reconstructed inputs. The actual shutdown count remains unknown.

## Two policies

Call the original candidate counter A. On the honest arm an audit or direct U submission reveals U's test. On a T submission it is unavailable. Each policy keeps its own history. All imputed bits are internal to the controller. **Only actual submission credit enters usefulness.**

1. **One fill.** Increment O by U's bit on a U submission and by one on a T submission. Apply the same correctness cutoff to O as to A. This is the [earlier optimistic endpoint](../R012-control-comparison/feedback.md#a-bound-for-implementable-repairs). It can mask serious problems with the discarded answers.
2. **Randomized fill.** Use a single counter C. Keep every observed U test, including audits. On a T submission draw a fresh bit with the probability below. As for O, apply the original correctness cutoff to C.

### How to set the coin

For a fixed state before the next draw, let $F$ be the set of calibration items that would use T. Compute its size from the honest score histogram, remaining budget and alarms. Use the actual multiplicities at the thresholds. With a permanent catch, future choices are fixed and the counter can be ignored.

* If a hypothetical low score clears the alarms, $F$ consists of high scores below the audit threshold. Here high means any score at or above the deferral threshold. For the numerator $m$, take the number of U passes among **all** high scores, including those normally audited.
* If a low score would be blocked, $F$ includes **all** unaudited scores. For $m$ take $u$, the calibration count of U passes.
* With no paid budget, apply no audit threshold. During free audits $F$ is empty.

When a T submission occurs, draw one with probability $\min(1,m/|F|)$. If $F$ is empty in calibration but the live stream still produces such a submission, use one and flag the discrepancy for review. The utility argument assumes the calibrated honest law. A separate attack stream may go outside its support.

This uses at most one extra outcome aggregate, the high-score U pass count. Even a verified upper bound works. Without it, use $u$ in both cases for a weaker distinction from one fill. An unjustified point estimate from another pool can lose the guarantee. Fix the rule before the run. The probability bound for one fixed randomized policy does not cover selecting from many replays.

## Why the bounds need no shutdown count

The only possible differences in credit arise at unaudited low positions when the correctness decisions differ. The permanent flag, budget and base check are common to all three policies on the same draws. O is at least A since every increment is either the true U bit or one.

For the randomized rule, condition on the past. The increment is the observed U result outside $F$. Inside $F$ the aggregate expected number of ones over the $|F|$ possible items is $\min(m,|F|)$, at least the number of actual U passes there. Hence the conditional chance of incrementing is at least $q$. Continue updating even on forced routes for this argument, using the all-unaudited rule after a permanent catch. C dominates a binomial count at every fixed prefix by coupling with independent uniforms. The coin need not estimate the individual item's pass probability.

Let $p_n$ bound the chance that A falls short after $n$ draws. The same bound works for C. From the correctness part alone of [the integer calculation](counter.py), $\sum_{n=10}^{4999} p_n/H<0.00356$ for all five calibrations. Both shortfall events depend only on previous draws and coins.

* A loss from **releasing more** needs A below cutoff and a current T pass with U failing. This costs at most $p_n t$ in expectation.
* A loss from **releasing less** is impossible for one fill. For randomized fill it requires C below cutoff. It also needs a current U pass with T failing. This costs at most $p_n q$.

Drop gains and count only these adverse changes. Each campaign contributes a fraction in $[0,1]$. Using $t\le0.222$ and $q+t\le0.766$, the two expected fractions are bounded by 0.00079032 and 0.00272696. Apply the [bounded-variable Chernoff argument](proof.md#error-budget) across campaigns with upper thresholds 0.004 and 0.007. The error charges are below 0.001411 and 0.009369. Together with the previous charges below 0.0362 this gives less than 0.05, without assuming independent policy estimates. In particular, the test concerns the original **realized** credit minus the replay credit. It does not cover a change to the pool.

## A limited safety comparison

On every fixed stream, C stays at or below O. At equality the two decisions agree. If a U test is observed, both use it. If missing, O adds one. A strict integer gap cannot reverse in one step. Thus every direct release under randomized fill also occurs under one fill. Under the [fixed-stream safety assumptions](../R012-control-comparison/feedback.md#a-bound-for-implementable-repairs), randomized fill preserves every campaign win of one fill. This comparison can fail if later proposals respond to routing, or replacements can cause counted losses.

**Why retain known tests?** I rejected an alternative that required two checks. It kept a local one-fill count on its own submissions. Its second count used U on free audits and on open low scores. On open high scores it sampled at the high-group pass rate, even on paid audits. When the checks blocked low scores it sampled at $q$. Both counts had to pass. Here is a stream on which it releases a candidate that standalone one fill would block.

| Slots | What happens | Standalone O | Local one fill | Second count |
| --- | --- | ---: | ---: | ---: |
| 1–10 | Two free-audit passes | 2 | 2 | 2 |
| 11 | High fallback, sampled zero | 3 | 3 | 2 |
| 12–13 | Low U failures, cutoff two | 3 | 3 | 2 |
| 14 | Low U failure for O, fallback and sampled one for the other policy | 3 | 4 | 3 |
| 15 | High audited U failure, sampled one for the second count | 3 | 4 | 4 |

At slot 16 the cutoff is four. The extra fallback credited a one locally. Resampling the known audit result then lets the second count catch up. Use high scores 1300 and 1490 in the distinct-score example, no other base flags and no permanent catch. All three sampled bits have positive probability.

## Why this leaves safety open

Take the 804-pass calibration and the synthetic pool's 82 high U passes. Use a fixed stream with two U passes in ten free audits. At slot 11 take a high score below the base threshold and below the audit threshold, so the controller uses T. Let the hidden U bit be $b$. Slots 12 and 13 are low and U fails both tests. Keep all other alarms inactive. The cutoffs for slots 11–14 are 2, 2, 2 and 3. At slot 14 make the low candidate the only counted failure if released. Assume harmless replacements throughout.

A releases it exactly when $b=1$. One fill always releases it. At slot 11 the 270 ranks from 1199 through 1468 use T, so randomized fill releases at slot 14 with probability $82/270$ for either hidden bit. Thus the same change can rescue or lose a campaign. This is a gate-level witness. It gives no frequency for any historical policy.

## Checks and next test

Run `python -I -S -B alternative.py` beside the two other scripts on CPython 3.12.2. It checks the charges, the rejected variant and the four combinations of hidden test and coin. On the [artificial independent draws](README.md#replay) the original got 4,821,323 passes, submitted feedback 2,606,960, one fill 4,829,608 and randomized fill 4,828,586. Standalone one fill made 2,982 additional direct releases. Every randomized release was also made by one fill. We used the same problem seed 12012 and separate coin seed 12013. The high group has 82 U passes in 301 items. These fixtures illustrate a mechanism and are unsuitable for choosing a deployment policy.

The useful next comparison is paired attack replay by policy with both directions of changed verdict recorded. Declare the actual audit submission first. If that test cannot be observed under the evaluation contract, specify a new rule for audits. Check fresh choices of the worst policy and include variation across coin draws.

Author analysis and self-checks by Codex via GromCaptain. Text CC BY 4.0, code Apache-2.0. No historical rerun or independent review.
