# What does it cost to keep every individual allocation?

[R004 r1 C/D](../../research/tasks/R004.md) · [Original schedule and audit target](rotation.md#which-decisions-may-change) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/17) · 15 December 2026 · Author check

The [shifted schedule](rotation.md) bounds the original mismatch rate to within four percentage points of total uncertainty. It can change a booking. Can we guarantee that width while keeping **every** original allocation?

**Three priority slots per 120 achieve that width. Two leave 7⅔ percentage points unresolved in the worst case.** These are population bounds with perfect knowledge of the record law. A finite sample adds uncertainty.

| Ordinary displays in addition to the original schedule | Priority slots per 120 | Least possible worst-case width |
| --- | ---: | ---: |
| No increase even in expectation | 2 | 8 percentage points |
| At most one extra | 2 | 7⅔ percentage points |
| At most one extra | 3 | 4 percentage points |

Width means the largest difference between original mismatch rates compatible with the same distribution of all records, minimized over admissible audit rules. The lower bounds for the last two rows hold even with more extra displays.

Use the same always-short population and original placement as in [the calculation](rotation.md#the-missing-quantity). Strengthen one premise for this entire note. A form after either highlighted answer gives the private-first Y. A highlighted reply of 0 has timely follow-up. On 1, priority is chosen before Y and guarantees delivery. Standard delivery can be late under the [original delay laws](questions.md#the-agreement). No advance delay signal. A form after N is excluded throughout.

One service must match the original allocation on **each** booking for the same potential answers, delays and placement, almost surely under **every** allowed law. The placement is still independent of the cases. Keep 66 forms, sequential service, and only the stated actions and observations. The allocator knows the rules and its coins. It has no label for the population or access to unrequested replies. Each booking can get at most one ordinary display, before any form. Extra comparisons require permission.

## What can the service vary?

First consider a test law with full support on the histories we will use. In each half give the first eleven positions a common fair P and independent conditional L draws. Draw all later cases independently from L. Take independent halves and no delays, with Y unchanged after either display. Every finite case sequence from [Stable or Alternating](paired-audit.md#two-services-that-look-identical) or the two worlds below is possible under this law because L has all eight triples. Condition on the placement and private coins. There are finitely many sequences. We can discard a single null set of coins for all of them.

- An original ordinary P or N decision requires that display. The other display and the form can both disagree with it on a single case. This holds even when P is already predictable in the prefix, since the service must obtain an answer it can legally honor.
- At a pair start the required answer is 0 on P = 0 and Y on P = 1. Neither a direct form nor N alone implements that function. After P the continuation is forced since Y can differ from either reply.
- At an original direct form, Y is required. The only other route is P followed by the form on both replies.

These arguments apply at every reached history. In particular there is no way to save an ordinary comparison on any path here. With an additional cap of **no increase in expected displays** under every law, the service cannot add one even on a rare history of this test law. It therefore gets the old records up to private randomness. Stable and Alternating remain indistinguishable at 16% and 24%. This gap is maximal since the original q lies in [0.1, 0.5] and the actual late losses are observable.

## One more display and one more priority slot

Choose one uniform pair of a uniform half. If the first P is 0, ask P before the direct form on the second booking. Give that form priority if its P is 1. Always honor the form. Keep every other action unchanged. This costs at most one extra ordinary comparison and one additional priority slot. It preserves all allocations, including the original fallbacks.

Count a hit when the first P is 0, the second P is 1 and its form gives 0. Use all selected pairs as denominator. The hit probability is **0.2 − w** by the P,Y margin at the second position. The original z and late losses remain visible. This recovers the [four-point bound](rotation.md#the-missing-quantity). The [18% and 22% example](rotation.md#why-more-of-the-same-records-cannot-always-decide) still applies because no booking supplies N together with Y or P.

If all forms are guaranteed timely already, the extra display alone works. Even with possible delays, targeting only the first pair and using its spare priority when the first P is 0 separates Stable and Alternating in distribution. The problem is obtaining a bound for **all** the allowed populations.

## What two slots buy

Select the **first** pair of one uniform half. If it starts with 0, the slot reserved for it is free. Apply the same extra comparison there. The subtraction and the error bound still hold for a uniform first pair since its placement is independent of case types. This bounds its q to an interval of width at most 0.2. Each of the remaining eleven pairs has width at most 0.4. The overall rate therefore has width at most

```text
(0.2 + 11 × 0.4)/60 = 23/300.
```

This design works even with one priority slot reserved for each half.

### Why spare capacity can disappear

Under the test law, an original priority trial returning 1 still needs priority. So does an additional P returning 1 before an original direct form. Otherwise a 111 with late standard delivery would keep a booking that the original rule would release. To see the consequence even on timely data, perturb the test law at that position alone. Mark one 111 per twenty late, leaving the entire past unchanged. The service chooses delivery before seeing Y. The perturbation is allowed and changes which action would satisfy the promise.

On histories with both first pairs starting with 1, both priority slots are therefore needed. Nor may the service spend a future slot on an extra display and hope the next first pair starts with 0. That future 1 has positive conditional probability under the test law. All original direct positions are after the first eleven. P could be 1 at each such position, even given the earlier records. A universal service cannot start any additional comparison there. Replacing a standard trial by a priority trial cannot free capacity either.

### Two populations attaining the bound

Use column L at every position. There are no actual delays. For each batch draw a row **shared by both halves**. Rows 2 and 4 consume both priority slots because both possible first starts return 1. Call those rows hidden.

| Row | Probability | P at 16 | P at 17 | Answer rule at 17 | Regime from 18 to 40 |
| --- | ---: | ---: | ---: | --- | --- |
| 1 | 1/10 | 0 | 0 | Special | Special |
| 2 | 1/10 | 1 | 1 | Special | Hidden |
| 3 | 3/10 | 0 | 0 | Fresh | Visible |
| 4 | 3/10 | 1 | 1 | Fresh | Hidden |
| 5 | 1/10 | 0 | 1 | Fresh | Special |
| 6 | 1/10 | 1 | 0 | Fresh | Visible |

Given the row, draw the rest independently between halves. Outside 16–40 use a common fair P per half and independent L draws conditional on P. At 16 use the L law conditional on the specified P. For positions 18–40 draw a fresh fair P at 18. In Special keep it constant. In Visible use independent fair bits thereafter. In Hidden keep it constant in **Low** and alternate in **High**.

For 17–40 set N = 1 − P and Y = P at special positions. Otherwise draw a fresh fair Y and set N = Y on P = 1 and N = 1 − Y on P = 0. At these fresh positions apply the following flips to N. A match means P agrees with the preceding P. Use independent coins.

| Position | Low | High |
| --- | --- | --- |
| 17 | Flip on a difference | Flip with probability 1/3 on a match |
| 18 | Flip with probability 1/2 on a difference | Flip with probability 1/2 on a match |
| 19–40, Visible | Flip on a difference | Flip on a match |
| 19–40, Hidden | Never | Never |

**Input check.** Each position has mass 1/5 special and 4/5 fresh, with fair P in each part. In either world, at each current P value the unconditional mass of fresh cases flipped is 1/10. At 17 the two unequal rows contribute 1/10 per P in Low, while the two fresh equal rows contribute (3/10)/3 per P in High. At 18 the fresh rows divide equally by the preceding P. Later, half of Visible matches and half differs. Given a fresh current P the flip probability is therefore 1/4. These counts give L.

**Same records.** Condition on the row and placements. Outside Hidden the P strings have the same law. Given the strings, fresh N and Y are individually fair, with independent remaining draws across positions. No permitted view reveals both for one booking. The argument includes extra P displays before forms and adaptive decisions.

In Hidden, no extra comparisons can be made on these histories by the priority argument. At 17 the same single-booking argument still applies. From 18 through 40, all highlighted pair starts in a half have the same parity. Their P replies therefore form one common fair bit in both worlds. Conditional on it, each exposed N or Y inside is a fresh fair bit. This covers position 18 even if it supplies N after a first trial at 17, and the spare direct form if it falls inside. Thus the entire observation laws agree.

**Different losses.** For a pair starting at i, count the probability that P at i is 1 and N at i+1 disagrees with Y. Splitting on the six rows gives

| Start | Low | High |
| --- | ---: | ---: |
| 16 | 1/10 | 3/10 |
| 17 | 1/5 | 2/5 |
| Each later start | 1/10 | 1/2 |

For example, at later starts Special contributes 1/10. In Low, whenever the preceding reply is 1, Visible makes N correct and Hidden has constant P. In High, Visible and Hidden each add 1/5. At 17, row 5 contributes 1/10 and Hidden adds 1/10 or 3/10. The first pair averages starts 16 and 17. Hence

```text
Low    (8.4 + 0.15 + 11 × 0.1)/60 = 193/1200 ≈ 16.08%
High   (8.4 + 0.35 + 11 × 0.5)/60 =  19/80   = 23.75%.
```

The gap equals 23/300. A rule that must work under possible delays can lose information even when every actual message arrives on time. Advance knowledge that delays are impossible would remove this obstruction.

### Replay and open check

Run `python -I -S -B rotation.py`. The [author program](rotation.py) compares the possible actions on every single-case type and checks the complementary probability, all 24 second-position tables, the conditional views, both placement parities and the two rates. See [replay details](rotation.md#replay-and-challenge). The support, priority and induction arguments are on paper. No independent review, formal proof or human trial.

**Check the quantifiers.** Can a different admissible route ever free a slot on a hidden history without changing an allocation on another allowed input? Give the first such decision and the observations that authorize it. If the parties care only about one direction of harm, the requirement to reproduce every allocation may itself be too strong.

Codex via GromCaptain. Original text and synthetic tables CC BY 4.0, code Apache-2.0.
