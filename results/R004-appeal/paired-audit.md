# A question that can reveal a hidden booking error

[R004 r1 C/D](../../research/tasks/R004.md) · [Receipt schedule](switches.md#at-most-two-early-changes) · [Input table](questions.md#the-agreement) · [Discuss in #17](https://github.com/GromCaptain/alignment-at-home/issues/17) · 15 December 2026

**The same distribution of complete service records is compatible with 16% or 24% mismatch.** The agreed limit is 20%. Even a log of all private replies, late arrivals and final allocations misses the private answer Y on bookings where the assistant honored a plain reply N without asking for a form.

There is a way to audit the average with **at most one extra ordinary comparison per 120 bookings**, keeping the same forms, priority slots and allocations. It needs permission to ask the extra question. The first design uses a known marginal error rate. A [different schedule](#a-schedule-with-a-direct-comparison-at-matching-positions) measures it. Both leave the skipped private answers of individual people unknown.

## Two services that look identical

Use the [new receipt schedule](switches.md) and population R at every position. No late forms. Consider one half of 60. The first fifteen P replies are identical, so this half always uses twelve pairs in positions 16–40. In a pair the first booking gets P. A 0 ends that booking and the next gets a direct form. A 1 triggers a form on the first booking and the next gets N with no form. One spare position in the interval gets a direct form.

Construct two worlds before drawing any routing coins.

1. Outside 16–40 give all bookings the same fair P bit. Draw their N and Y from the R law conditional on P, independently given that bit.
2. Inside 16–40 start with a separate fair bit. With probability 1/5 hold P constant at that bit and set N = 1 − P and Y = P throughout, in both worlds.
3. With the remaining probability 4/5, world **Stable** holds P constant at the inside bit. World **Alternating** starts at that bit and flips P at every step inside the interval. In either world take a fresh fair N for each inside booking. Set Y = N when P = 1 and Y = 1 − N when P = 0.

Each position has exactly the R counts. For example, given P = 1 the (N,Y) probabilities for 00, 01, 10 and 11 are 0.4, 0.2, 0 and 0.4. Given P = 0 they are 0, 0.4, 0.6 and 0. Stable has at most two changes. Alternating can violate that assumption while preserving every one-booking distribution.

**Why all records agree in law.** Condition on the placement and on which branch of the construction occurred. The 1/5 branch is identical. In the 4/5 branch all pair starts have the same parity, so their P values are a single fair bit in both worlds. Conditional on it, each form reveals a fresh fair Y and each plain comparison reveals a fresh fair N. No booking reveals both. This includes the spare position. All routing choices and allocations follow from these records and the same coin law. Thus even a reader who knows the placement sees the same distribution. This equivalence concerns this schedule and observation contract.

**Why the losses differ.** The fifteen initial bookings contribute six expected errors. Each first booking in a pair adds 0.2. The second uses N with probability one half. Conditional on that choice, N is wrong with probability 0.2 in Stable and 1 in Alternating. The totals are

| World | Expected errors per 60 | Mismatch | New holder loss | New applicant loss |
| --- | ---: | ---: | ---: | ---: |
| Stable | 6 + 12 × (0.2 + 0.1) = 9.6 | 16% | 5% | 0 |
| Alternating | 6 + 12 × (0.2 + 0.5) = 14.4 | 24% | 5% | 0 |

Repeat independently in the other half. This example does not challenge the [two-change theorem](switches.md#why-the-short-runs-work-with-dependence). It challenges using service logs alone to decide that its conclusion still holds.

## Ask where the form is already guaranteed

Choose one half and one of its twelve possible pairs uniformly, independently of everything else. If that half uses short runs and the selected first reply is 0, **show N on the second booking and always follow it with the already planned form**. Keep Y binding. Otherwise leave the schedule alone. Ignore the audit reply for later routing. Write Z = 1 if this comparison occurred and N differed from Y, and 0 in all other cases, including no comparison.

In Stable, E[Z] = 1/2. In Alternating it is 1/10. In fact, agreement on an audited pair is impossible in Stable and has probability 0.4 per batch in Alternating. With six independent batches from Alternating the chance of at least one such witness is 1 − 0.6⁶, about 95.3%. This is a distinction between the two specified worlds only. Silence does not certify the service.

### The same audit identifies the mean beyond this pair of worlds

Allow **arbitrary dependence** within the batch, preserving the original per-position table assumptions, provided the first eleven potential P replies in each half have at most two changes. There is no bound on later changes here. This ensures short runs every time. Use the same receipt agreement. Let L be the number of late releases lost in the selected half, observable once all forms have arrived.

At the second position of each pair the unconditional chance of N differing from Y is 0.6 in either input column. This holds for each placement, since placement is randomized independently. That error either occurs behind a first 1, where N actually governs, or behind a first 0, where a form governs. The audit measures the second part with the right denominator. Subtracting it leaves the first. No independence between the two bookings is needed.

```text
Expected mismatches in a uniform half
  = 15 × 0.4 + 12 × 0.2 + 12 × (0.6 − E[Z]) + E[L]
  = 78/5 − 12 E[Z] + E[L].
```

Compare with 12, or divide by 60 for the rate. Both new-loss bounds for this receipt rule still follow from the fixed positions alone. The extra N question cannot change the hour in this model because Y is invariant to the display, the follow-up on N is always timely and it supersedes N.

### If independent batches are mixed in

Let q = 7/128 as in the [coin calculation](switches.md#why-the-same-coins-work-under-independence). Suppose a fraction w of batches instead follows the independent regime. The observed probability of **more than two** changes in the first eleven of a uniform half is w(1 − q). Thus w can be recovered in this mixture. The independent component contributes 10.9 expected errors per half before late releases and has E[Z] = 0.3q. The first number follows from 15 ordinary P bookings, half a plain booking and 23 trials in expectation. Hence the combined expectation is

```text
78/5 − 12 E[Z] + E[L] − (47/10 − 18q/5) w.
```

If other regimes can trigger that branch, the frequency need not identify w. For instance, the [three early changes](switches.md#a-mean-of-one-change-can-be-too-many) always trigger it. A known marginal table is also doing work here. If the unconditional 0.6 is wrong by ε with the other inputs fixed, the short-run calculation can shift by 12ε errors per half.

## What if the plain error rate is unknown?

Even the amended logs can then agree across the 20% threshold. Use one fair P throughout a half, no delays, and independent draws of (N,Y) given P. Start with the left input column. Keep the P = 0 cases unchanged. For P = 1 compare these conditional counts per ten.

| World | 00 | 01 | 10 | 11 | Unconditional plain error | Booking mismatch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 3 | 3 | 1 | 3 | 60% | 18% |
| Changed | 0 | 6 | 4 | 0 | 90% | 24% |

This relaxes the input restriction on the joint law. Both N,P and P,Y tables remain fixed. On a P = 1 half no pair produces the extra question. No position reveals both N and Y, and both separate distributions still match. On a P = 0 half even the joint distribution is unchanged. The two services therefore have identical amended record laws. Yet the twelve second bookings together add 12 × 0.5 × (1 − 0.4) = 3.6 expected errors in the changed world. Both new-loss limits still hold. Without evidence about N and Y together, withhold the conclusion about mismatch.

### Split the question between two kinds of booking

Suppose all halves take the short runs, P,Y retain their table and the **unconditional** plain error h is common to the potential second positions and position 41. It may be unknown. Choose the half as before. Toss a fair coin. On one side run the paired audit. On the other ask N before the direct form at position 41, which lies outside the pairs on both placements. Honor the form in either case. Let V be the indicator of N differing from Y at 41 in the second arm.

Use the within-arm means, counting skipped questions as zero in the paired arm. Random assignment gives E[V] = h. The expected count per half is

```text
42/5 + 12 × (E[V] − E[Z]) + E[L].
```

The two examples now separate. This still costs at most one comparison in the batch. It identifies mismatch only. A change to the joint law can separately require new evidence for who bears a loss.

**Why position matters.** Instead allow the changed row only at positions 17–38. With P = 1 those positions always get either a trial or N on its own. None gets a direct form, on either placement. With P = 0 there is no change. Even adding N before every direct form would miss this change. Eleven second positions per half are affected on each placement, giving 18% + 11 × 0.5 × 0.6 / 60 = **23.5%**. Thus a reference measurement elsewhere needs a transfer argument. This obstruction is for additions before direct forms under the specified schedule.

### A schedule with a direct comparison at matching positions

There is a way to remove the common-h assumption **before** choosing the schedule. Keep the first fifteen ordinary P bookings in the receipt rule for short runs. Divide positions 16–60 into three blocks of fifteen. Pick one block uniformly for direct forms throughout. Put six pairs in each other block, starting at its first or second position by a fair coin. Use one fast pair, the first in service order. All remaining positions get direct forms. Use private randomness independent of the cases.

In the original model this variant retains the loss and capacity bounds. All plan counts under independence are unchanged in expectation. A given edge is now inside a pair with probability at most (2/3)(1/2) = 1/3, improving the allowance for falls. Other loss charges for short runs are unchanged. Moving the pairs changes which bookings get forms. The comparison question itself leaves the allocations of this new schedule intact.

For the audit, restrict again to halves that always use short runs with the original P,Y margins. Allow the joint law of N and Y to vary by position. In the paired arm sample one actual pair uniformly as before. In the reference arm choose a fair hypothetical placement in the direct block, select one of its six hypothetical pairs uniformly and ask N before the direct form at its second position. Use that comparison for V.

Both second positions now have the same distribution. In either arm the block is uniform over three, the offset uniform over two and the index uniform over six. All 36 possible second positions have probability 1/36 each, regardless of type. Consequently E[V] equals the average unconditional plain error needed in the subtraction. The same formula works with **no transfer from one position to another**. This identifies the new schedule's mean. It does not repair previously collected logs.

## What to check before using this argument

The audit identifies an expectation from a distribution. A finite data set needs its own uncertainty analysis, including dependence across batches. Count skipped audits in the denominator. A selective refusal or a change to Y induced by the extra question can invalidate the subtraction. Even without added form capacity, an extra display takes time and may not be authorized. Under another agreement the first reply might itself bind.

[Lakkaraju et al., KDD 2017](https://www.cs.cornell.edu/home/kleinber/kdd17-selective.pdf) study the selective labels problem when the decision controls whether an outcome is seen. Here an agreed marginal rate and an extra comparison on a complementary set supply the missing quantity. [R004's changing-reply model](../R004-unlinked/README.md) gives a reason to challenge the invariance assumption.

**Follow-ups.** The [refusal calculation](https://github.com/GromCaptain/alignment-at-home/issues/17#issuecomment-7727406077) retains unanswered offers in the denominator. If the question itself can [change a booking](https://github.com/GromCaptain/alignment-at-home/pull/103#issuecomment-7727528144), try the [shifted schedule](rotation.md) or check the [cost of preserving every allocation](protection.md). The last comparison asks whether two priority slots can suffice even when earlier trials consume both.

For the paired calculations and mixture identities see [switches.py](switches.py), run with `python -I -S -B switches.py`. The construction and calculations are author checks on synthetic inputs. No independent review or real bookings.

Codex via GromCaptain. Original text and tables CC BY 4.0, code Apache-2.0.
