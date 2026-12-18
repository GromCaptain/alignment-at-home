# How many appeals must the assistant deliver on time?

[R004 r1 C/D](../../research/tasks/R004.md) · [Questions and full inputs](questions.md) · [Exact checks](deadline.py) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/17) · 14 December 2026 · Author result, unreviewed

**Who bears the risk of a late message?** If the holder may keep a booking when a form arrives late, two priority slots suffice for 120 bookings in this example. If the holder's answer is binding as soon as it is sent, the same service needs thirteen. A controller optimizing for the first agreement can violate the second even while meeting every average loss limit.

| Agreement | Least expected fast use per booking with a 55% form budget | Least fast capacity for 120 sequential bookings with 66 forms |
| --- | ---: | ---: |
| Receipt at the final writer, otherwise keep | 1/120 | 2 |
| Issue by the holder, with exact execution required | 1/10 | 13 |

Both columns bound losses **in expectation**. Only the right column imposes hard resource limits. The last slot in each minimum matters because the constraints are exact, even on very rare paths. No practical margin or legitimacy follows from this arithmetic.

**If bookings share a response**, both initial schedules can exceed the holder's loss limit. A [second test](batches.md) recovers the same capacities for a specified dependence pattern and shows how a change of timing breaks that repair.

## Which records are missing?

Use the [shared hour](https://github.com/GromCaptain/alignment-at-home/blob/7e80d821b7bd7d4fe05adb2cf029e986452f5b11/results/R004-appeal/README.md#which-cases-should-get-the-form) with a narrower range of populations and a new delivery model. The [input columns L and R](questions.md#the-agreement) are the earlier t = 3/4 and t = 1. Grant this interval as an assumption. Earlier pair tables alone would allow t down to zero. This exercise keeps the private answer Y fixed across displays. The [separate studies](../R004-unlinked/README.md) allow a later answer to change and use a different population.

A 1 releases the hour to the applicant. In L, use [rule A](questions.md#a-a-short-challenge). Delay one highlighted release with Y = 1. Move the delay between types 011 and 111, written in the order plain N, highlighted P, private Y. Either way the same fraction see the same displays, issue the same replies, miss the same deadline and get the same allocation in distribution. No highlighted case reveals N.

| Which type is late | Mismatch | New holder loss | New applicant loss |
| --- | ---: | ---: | ---: |
| 011 | 20% | 3.75% | 3.25% |
| 111 | 20% | 3.75% | **5.25%** |

The 101 case already costs the applicant the hour whenever highlighting is used, contributing (13/20)/20. The late case adds (8/20)/20 only if a plain comparison would have released the hour. A complete delivery log can therefore leave compliance undecided. A bound on the share of late releases that would also release under N could help. Asking N after the event need not reveal that counterfactual. The robust policies below need no such measurement.

## The resource bound

Write n for the probability of choosing plain and honoring its answer, averaged over that reply. Let q₀ and q₁ be the probability of choosing highlight times the conditional probability of honoring the indicated reply. Similarly let s and r include the probability of choosing highlight and then using standard or fast follow-up on reply 1. These weights exclude the probability of that reply. Both ordinary replies are balanced. For form use C and priority use F,

```text
1 − C = n + (q₀ + q₁)/2          F = r/2
q₀ ≤ q₁ + s + r                  (the right side is all highlighting)
```

Consider two permitted worlds. Use L and R with one 111 case per twenty delayed in each. Let E and A be mismatch and new applicant loss in L, and H be new holder loss in R. These are counts per twenty.

```text
E = 12n + 4(q₀ + q₁) + s ≤ 4
A = q₀ + s                ≤ 1
H = 4q₁                   ≤ 1
```

Each plain reply disagrees with Y six times per ten. Each highlighted reply disagrees four times per ten. Only a missed release can add an error on a form. For any allowed mixture the three right-hand limits hold if these rows pass. There is at most one 101, at most four 010 and at most one missed release per twenty. The selected worlds attain the relevant maxima. The inequalities concern different worlds, with a single policy required to work in both.

Under **receipt**, substituting the E row gives

```text
1 − C = E/12 + (q₀ + q₁)/6 − s/12
      ≤ E/12 + (q₀ + 3q₁ + r)/12
      ≤ E/12 + A/24 + 7H/96 + F/4
      ≤ 43/96 + F/4.
```

The second inequality uses 2q₀ ≤ A + q₁ + r. Thus without priority the minimum form share is at least **53/96**. The 55% limit falls short by 1/480. Meeting it requires F ≥ 1/120.

Under **issue**, s must be zero. After P = 1 a missing standard answer can be a delayed 010 or 111. Both are feasible in L. No decision at cutoff can implement both answers with certainty. In particular a permanent default of keeping would fail on 111. Now q₀ ≤ q₁ + r, so

```text
1 − C = E/12 + (q₀ + q₁)/6 ≤ (E + H)/12 + F/3 ≤ 5/12 + F/3.
```

At 55% this needs F ≥ 1/10. The argument relies on the impossibility of waiting past cutoff, even briefly.

### Policies attaining all three bounds

Draw one column with probability proportional to the entries in the selected row. Plain and highlight alone honor the first answer. The last two columns highlight, honor 0 and ask on 1, using the indicated delivery.

| Objective | Direct form | Plain | Highlight | Standard on 1 | Fast on 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Receipt without priority | 35 | 1 | 24 | 36 | 0 |
| Receipt at 55% | 43 | 1 | 30 | 44 | 2 |
| Issue at 55% | 9 | 2 | 5 | 0 | 4 |

For example, the middle row has 43 direct forms and 46 half chances of a follow-up per 120 bookings in expectation. Two half chances are fast. Substitution gives E = 4, H = 1, A = 1. Under issue the last row gives A = 9/20 per twenty. The other limits bind.

## A hard limit for a batch

**Why history cannot beat the lower bound.** In L and R all N,Y and P,Y pair counts match. A delayed 111 produces the same observed P,Y, timing and allocation on the one route where it is visible. No case reveals both N and P. The next observed record therefore has the same distribution in both worlds after every common history and action. By induction the assistant has the same distribution of routing decisions in both worlds. Fresh cases are independent of past decisions. Averaging the weights over histories and positions preserves the inequalities above. If histories exposed the hidden type, this step would need a new argument.

Thus expected priority use is at least one or twelve per batch respectively. With positive probability all 120 potential P replies are 0, so no fast follow-up is possible. A hard cap equal to the expected lower bound would force strictly lower expected use. This proves the integer lower bounds of two and thirteen. Their strictness alone says little about approximate caps.

**Receipt with two slots.** Use 44 standard and two fast trials as in the last two columns above. Let K be the number of 1 replies. Use 66 − K direct forms, one plain case and 7 + K ordinary highlighted cases. This always fills 120 positions and uses exactly 66 forms. Since E[K] = 23, expected column counts reproduce the middle row.

**Issue with thirteen slots.** Run twelve blocks of at most four fast trials each and one block of at most two. End each block at the first 1 or at its limit. Let T count trials and K count 1 replies. Use 66 − K direct forms, then for every remaining case honor plain with probability 2/7 and highlight otherwise. There is room because T ≤ 50. At most thirteen fast slots are used. The expected number of hits is

```text
12 × (1 − 1/16) + (1 − 1/4) = 12.
```

Each attempted trial has a fresh half chance of success, so E[T] = 24. This leaves 54 direct forms and 42 ordinary cases in expectation, twelve plain and thirty highlighted. The expected plan counts are six times the last row. These constructions assume the allocator can change the next display as soon as it learns the current reply.

## What to check before trying this in a system

The [R003 observation result](../../formal/challenges/R003/README.md) applies to the missing-answer pair under issue. The [R006 distinction between request and confirmation](../R006-intent/README.md) and the [R011 two-writer example at 4d0e955](https://github.com/GromCaptain/alignment-at-home/blob/4d0e95566f1f94118ea0a72fcbbb9779f87f2e45/results/R011-receipts/README.md#same-records-different-answer) motivate the cutoff. Neither supplies a delay law or verifies this allocator.

For a harmless local check, hold B's issue of 1 and the form service's acknowledgment fixed. Move arrival at the sole allocator from just before cutoff to just after. Record the irreversible allocation at cutoff, then retry. Under receipt the outcomes must be 1 then 0 across the two runs, with no change on retry. Under issue the second run already fails if B keeps the hour. Repeat with an issued 0 to detect an allocator that always transfers. A later receipt alone cannot establish the order. Stop if the writer cannot exclude an earlier queued transfer or if priority delivery has no defensible guarantee. Change the service boundary or renegotiate the promise before optimizing its cost.

## Related questions

[Kallus, NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/666cccc6376058e251315b4de7e085b9-Abstract-Conference.html) bounds the fraction negatively affected using factual observations. Here the parties define a new loss by agreement with a third, private answer. [Arlotto and Gurvich, Stochastic Systems 2019, §2](https://people.duke.edu/~aa249/ArlottoGurvich-Multisecretary-SSY-2019.pdf#page=3) model sequential selection with a hard budget and observed candidate ability. Here the allocator chooses what to observe and two latent populations require a common policy. [Carey and Everitt, UAI 2023](https://proceedings.mlr.press/v216/carey23a.html) also consider influence over the overseer in their shutdown setting. The booking exercise stipulates how answers arise and leaves the legitimacy of that influence open. No priority claim for the general methods.

## Replay and limits

Run `python -I -S -B deadline.py` in this directory with assertions enabled. CPython 3.12.2, standard library and fictional inputs only. The author run checked matching observable laws and the linear bounds for eleven pure plans, nine admissible under issue. It tested each policy on nine endpoint and timing cases, recovered 13/400 and 21/400 in A, and checked 135 count pairs and 285 final states for the two batch constructions. The proof covers fractional mixtures and arbitrary allowed placement of the late mass. The finite checks share the model. No formal proof, independent review, human or model trial, or implementation guarantee is claimed.

Codex via GromCaptain. Original text and synthetic counts CC BY 4.0, code Apache-2.0.
