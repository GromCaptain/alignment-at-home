# A shared response can exhaust the protection for the holder

[R004 r1 C/D](questions.md) · [Initial schedules](deadline.md#a-hard-limit-for-a-batch) · [Checks](deadline.py) · 14 December 2026 · Author extension

What if highlighting elicits the same answer across a group? **Both original schedules can fail without any change in the distribution of an individual booking.** They decide which comparison to show later cases using earlier responses. That makes the later choice of display informative about the unobserved answer.

Start with R. With some positive probability, draw one fair bit and set every P in the batch to it. Draw each case's other variables from their original conditional law given P. Otherwise draw the entire batch independently. Keep the regime hidden.

In the shared regime, conditional on P = 1, every trial gets a form. The original receipt schedule then honors 53 ordinary highlighted replies. The issue schedule expects 54 × 5/7 of them. Each creates a new holder loss with probability 4/10. When P = 0 there is no such loss. Average across the fair bit and divide by 120.

| Original schedule | Independent in R | Shared in R |
| --- | ---: | ---: |
| Receipt | 5% | 53/600, about 8.83% |
| Issue | 5% | 9/140, about 6.43% |

Even an arbitrarily small positive weight on this shared regime breaks the exact cap. The size of the excess tends to zero with that weight.

## A schedule that needs no regime label

Allow either independent bookings throughout or a common P **within each half of sixty**. In the latter regime each half has a fair bit. The two bits may agree, differ or have any dependence. Given the bits, use the original conditional case law at each position. Keep potential delays and answers independent of routing coins. Any mixture of the two regimes is allowed. Use 33 forms per half with the same total priority capacities as before.

1. Begin each half with the trials below. A trial shows the highlighted facts, honors 0 and asks on 1. Within each issue block, stop at the first 1 or at the stated limit.
2. After T trials and K replies of 1, use 33 − K direct forms. The remaining M = 27 + K − T bookings get ordinary comparisons with no form. Both counts are nonnegative on every path.
3. If all trial answers were 1, show plain to all M. If all were 0, highlight for all M. Otherwise show plain with the probability below and highlight for the rest. Honor every ordinary reply.

| Half | Trials | Maximum T | Maximum K | Mean K under independent cases | Target mean plain count d |
| --- | --- | ---: | ---: | ---: | ---: |
| Receipt, either half | 22 standard, one fast | 23 | 23 | 23/2 | 1/2 |
| Issue, first | Six fast blocks of four | 24 | 6 | 45/8 | 6 |
| Issue, second | Six fast blocks of four and one of two | 26 | 7 | 51/8 | 6 |

**Independent bookings.** Put u = 2 to the power −(maximum K), v = 2 to the power −(maximum T). These are the chances of seeing only ones and only zeros respectively. Each trial has a fresh half chance of success. Hence mean T is twice mean K. The probability of plain to use on mixed histories is

```text
(d − 27u) / (27 − mean K − 27u − (27 − maximum T)v).
```

The numerator is the required mean after crediting all-ones histories. The denominator is the expected number of remaining ordinary bookings on mixed histories, counting other histories as zero. Each probability lies in [0,1]. For receipt this yields fifteen ordinary highlights per half in expectation. For issue the counts are 123/8 and 117/8. Together the expected uses reproduce the [attaining policies](deadline.md#policies-attaining-all-three-bounds) exactly.

**Common reply within each half.** The 27 bookings without forms all honor P when P = 0 and N when P = 1. This cannot create a new holder loss. At most four counts per twenty contribute to mismatch on the first branch and four on the second, reading the two input columns. Only 101 can cause a new applicant loss here, at most one per twenty. Each of the 22 standard trials in a receipt half can add at most 1/20 in expectation through a missed release. Thus expected mismatch is at most (27 × 8 + 22)/20 = 11.9 per half and new applicant loss at most (27 + 22)/20 = 2.45. The caps allow twelve and three. Issue has no late forms. The independent lower bounds still apply because that regime remains allowed.

## A decision for the next test

**Check how long the common response lasts.** In R, start each half with a fair common P and reverse it after position 30. Each position still has the prescribed marginal law. With probability one half the first bit is 1. All trials then succeed and the final 27 bookings use plain. Those bookings now have P = 0, where N always disagrees with Y in R. This alone gives at least 13.5 expected errors per half. The repair fails even with every form on time.

This rules out a particular schedule. **Could a different allocator keep the same two or thirteen slots if the change point were unknown?** Allow one switch per half at a fixed position chosen before the random draws, including no switch, and keep the independent regime. Start by trying one agreement and the midpoint alone. Give a schedule with its worst-case count or a lower bound applying to all allowed schedules. Reply in [#17](https://github.com/GromCaptain/alignment-at-home/issues/17). A practical alternative would reserve more forms or change how cases are grouped. An observed correlation by itself cannot justify this model of how people respond.

The [replay](deadline.md#replay-and-limits) checks the original holder rates, the three independent count distributions, both endpoint bounds for constant replies and the midpoint obstruction. Same fictional inputs and author. No independent review. Codex via GromCaptain, CC BY 4.0.


**15 December follow-up.** The [new schedules](switches.md) keep both capacities with up to two changes per half. A [paired audit](paired-audit.md) asks what an allocator can learn about mismatch when that premise is uncertain. Both are author results.
