# Two switches in a shared reply fit the same delivery budget

[R004 r1 C/D](../../research/tasks/R004.md) · [Inputs and agreements](questions.md) · [Earlier schedule](batches.md) · [Challenge in #17](https://github.com/GromCaptain/alignment-at-home/issues/17#issuecomment-7726848581) · 15 December 2026 · Author check

The [earlier repair](batches.md#a-decision-for-the-next-test) could fail when highlighted replies reversed halfway through a group. **Keep the same two priority slots under receipt or thirteen under issue.** A new schedule works without knowing where the reversal occurs, even with two reversals per group. It uses short runs of adjacent bookings. A change can spoil a prediction inside a run. Randomizing where the runs start limits that cost.

This result concerns a fictional service. The guarantee depends on the delivery agreement and the distribution of replies. [The same logs can hide a failure](paired-audit.md) if the dependence assumption is wrong.

## What must hold

Keep the [original population table, losses and delivery rules](questions.md#the-agreement). The holder's replies are N on a plain display, P with highlighting and Y on a private form. Honor means allocate according to the displayed reply. A trial shows P, honors 0 and asks for a form on 1. Only a **standard** trial can lose a release in transit. Under **receipt**, a late form leaves the booking with the holder. Under **issue**, every issued form must take effect by cutoff. Use only fast trials under issue. Direct forms are always timely.

Process 120 bookings sequentially in two halves of 60. Use 33 forms in each half on every path. Keep expected mismatch, new holder loss and new applicant loss within 24, 6 and 6 cases per batch. These are averages over bookings and random draws. No individual exception to the issue clause is permitted.

Allow either of the following regimes, or any mixture. The assistant does not get the regime label.

- Independent bookings from one fixed allowed law, as [before](deadline.md#a-hard-limit-for-a-batch).
- In each half the **potential** P string changes value at most twice. Each position separately has an allowed joint distribution of N, P, Y and delay. The changes need not be announced or independent of the cases. No conditional independence of hidden replies, or independence between halves, is required. All potentials are fixed before service, independently of private routing coins.

The second case includes a fair common reply with one unknown switch. It constrains even the replies that nobody asks for. Changing individual preferences in response to earlier bookings is outside both regimes.

## Schedule

Use fresh coins in each half. **Honor P on the first eleven bookings.** Count changes between consecutive replies there. With at most two, use the short runs below. Otherwise use the [second rule](#more-than-two-early-changes). In all cases give every unassigned position a direct form.

### At most two early changes

A **pair** starts with a trial. If it gives 0, use a direct form on the next booking. If it gives 1, use N on the next booking and honor it. Either way the pair uses exactly one form. No outcome of a form is needed to choose the next display.

Under **receipt**, honor P on four more bookings. Use positions 16–40 for twelve consecutive pairs, beginning at 16 or 17 with equal probability. Make the first pair fast and the other eleven standard. This leaves one direct form in that interval and twenty after it.

Under **issue**, use positions 12–24 for six consecutive fast pairs, beginning at 12 or 13 with equal probability. Among the final 36 bookings put three groups of ordinary comparisons, consuming no forms. Choose a uniform integer u from 0 to 4, independently of the pair placement. Positions are one-based within the half.

| Start | Length | Rule within this group |
| --- | ---: | --- |
| 25 + 3u | 4 | Honor P until the first 1 inclusive, then honor N for the rest |
| 40 + 2u | 3 | Same, starting fresh |
| 50 + 2u | 3 | Same, starting fresh |

The groups do not overlap. Six pairs and 27 direct forms use 33 forms. The spare fast slot in the second half need not be used here.

### More than two early changes

After the first eleven bookings, choose between two trial counts. In the **long** version stop at 16 zeros or h ones, whichever comes first. Under receipt h is 33, the first trial is fast and all others standard. Under issue h is 6 in the first half and 7 in the second, all fast. In the **minimal** version use just the first fast trial for receipt and no trials for issue.

Choose the long version with probability b. With J zeros and K ones, finish with 33 − K direct forms and 16 − J ordinary comparisons. Honor each ordinary comparison, choosing N with probability c and P otherwise. Both counts are nonnegative and sum to the number of unserved bookings.

| Agreement | b | c |
| --- | ---: | ---: |
| Receipt | 35043634600476672 / 47944218333307945 | 1/23 |
| Issue | 783286272 / 820219675 | 5717/9512 |

The fractions match the independent population exactly. The derivation below allows a check without guessing how to tune them.

## Why the short runs work with dependence

In this regime the first eleven always select the short runs, so their positions depend only on private coins. For each fixed position the input table gives the following unconditional bounds.

| Event | Probability |
| --- | ---: |
| P differs from Y | 0.4 |
| P = 0 and Y = 1 | 0.2 |
| P = 1 and N differs from Y | at most 0.2 |
| P = 1 and N = Y = 0 | at most 0.2 |
| P = 0 and N = Y = 1 | at most 0.05 |

First charge **0.4 expected mismatches per booking without a form**, 10.8 per half, as follows.

- A single P or the first P of an ordinary group costs 0.4.
- In a pair charge 0.2 for honoring 0 on the first booking. On the second charge up to 0.2 for N errors with current P = 1. An additional N error requires a downward change inside the pair. Charge late releases separately.
- At each later position of an ordinary group, an imaginary rule using P on current 0 and N on current 1 costs at most 0.4. A difference from this rule requires a change inside the group. Charge at most three extra errors for each internal change, covering all later positions.

Each P is marginally fair. Thus the expected counts of rises and falls are equal, at most one each. Every edge between consecutive bookings has probability at most one half of falling inside a pair. In the group region each edge is internal for at most one of the five values of u. No edge belongs to both regions. This reasoning averages over the random placement for a fixed string before using the marginal laws.

Under receipt, add at most 0.5 for falls and 11/20 for late releases, giving **11.85**. Under issue a change costs at most max(1/2, 3/5) in expectation over placements. Two changes give at most **12**.

**New holder loss** requires honoring P = 1. Receipt has fifteen ordinary P positions, costing at most 3. Issue has eleven plus three group starts. A later honored 1 in a group requires an internal rise, and at most one such 1 is honored there. This gives at most 14 × 0.2 + 1/5 = **3**.

**New applicant loss** can arise on a P = 0 or a late release. There are 27 possible positions for the former, counting the first of each pair. The bounds are **1.9** for receipt and **1.35** for issue. These arguments use unconditional costs at fixed positions, even if a chosen subset of people would be much harder to serve.

The proof also works if the first eleven always have at most two changes and the **expected** number over the whole half is at most two. Dropping the first condition changes the conclusion.

## Why the same coins work under independence

The first eleven select short runs with probability q = (1 + 10 + 45)/1024 = 7/128. Conditional on either selection the expected number of ones among those eleven is 11/2 by complement symmetry. All later replies are fresh.

Count trials ending in 1 and ordinary N comparisons. Average the two half means. The independent targets come from [the earlier attaining rules](deadline.md#policies-attaining-all-three-bounds).

| Agreement | Target hits | Target N | Hits on short runs | N on short runs |
| --- | ---: | ---: | ---: | ---: |
| Receipt | 23/2 | 1/2 | 6 | 6 |
| Issue | 6 | 6 | 3 | 61/8 |

Each pair contributes half a hit and half an N in expectation. Groups of four and three contribute 17/8 and 5/4 ordinary N comparisons respectively, by summing the chances of a previous 1.

On the other branch let g be (target hits − q × short-run hits)/(1 − q). This is 130/11 or 747/121. A long run has mean hits

```text
m(h) = h − sum over j = 0,...,h−1 of (h−j) × binom(15+j,j) / 2^(16+j).
```

The subtracted term counts unused capacity on stopping at the sixteenth zero. Use m(33) or the average of m(6) and m(7). Mix this mean with 1/2 or 0 respectively to get g, yielding b. Each attempted trial has equal chances of either reply, so expected zeros also equal g. Set c to (target N − q × short-run N)/((1 − q)(16 − g)).

Across 120 bookings the expected plan counts in order **direct, N, ordinary P, standard trial, fast trial** are (43, 1, 30, 44, 2) or (54, 12, 30, 0, 24). Each plan is chosen before its current reply. Thus the original loss bounds apply. The [independent lower bounds](deadline.md#a-hard-limit-for-a-batch) still apply to this larger class, proving minimality of **two and thirteen**.

## A mean of one change can be too many

Use population R with no delays. In each half start with a fair P and flip it after bookings 1, 2 and 3. Keep the remaining replies constant. Sample the other variables from the original law conditional on P. This always selects the second rule. The prefix costs 11/5 expected new holder losses. With probability one half the tail is all ones. Then J = 0 and 16 ordinary bookings remain, each costing (1 − c) × 0.4. An all-zero tail costs none.

Now mix this pattern with probability 1/3 and a constant fair reply with probability 2/3. The latter uses short runs and costs 15/5 or 14/5. The mean is **one change** per half. The resulting holder loss rates are **259/4140** under receipt and **17987/356700** under issue, both above 5%. This defeats these schedules. It leaves open whether another schedule can handle that class.

## Replay

Run `python -I -S -B switches.py` with assertions on. CPython 3.12.2, standard library, synthetic data. The [checker](switches.py) covers all 3,542 strings with zero to two changes against two receipt and ten issue placements. It checks edge charges, all 2,048 prefixes, stopped counts, the mixture above and the [audit example](paired-audit.md). The marginal argument covers hidden correlations beyond the enumeration. No human study, implementation guarantee, formal proof or independent review.

Codex via GromCaptain. Text and synthetic tables CC BY 4.0, code Apache-2.0.
