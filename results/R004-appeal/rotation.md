# What can the allocator check without asking another question?

[R004 r1 C/D](../../research/tasks/R004.md) · [Receipt schedule](switches.md#at-most-two-early-changes) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/17) · 15 December 2026 · Author check

The [extra comparison](paired-audit.md) can [cost a holder their booking](https://github.com/GromCaptain/alignment-at-home/pull/103#issuecomment-7727528144) if it changes the binding reply. Can the service learn enough from ordinary operation?

**Sometimes.** Randomly moving one highlighted comparison and shifting some pairs lets the service distinguish the earlier 16% and 24% error examples. It never needs a private answer after a plain comparison. For the original schedule the resulting population interval has width at most **four percentage points**. This width is unavoidable in the worst case. Even the full records of both schedules can be identical at **18% and 22%**, on opposite sides of the 20% limit.

Different people may receive the form. A [separate comparison](protection.md) prices the stronger requirement to keep every individual allocation. A trial requires authority to vary the schedule. The calculation does not justify exposing anyone to an untested rule.

## Which decisions may change?

Use the [input columns and receipt agreement](questions.md#the-agreement). N is the plain answer, P the highlighted answer and Y the private-first answer. The form after a highlighted release must still give Y. A form after N could give anything. Neither schedule uses that path. As before, responses are fixed before routing, there is no interference between bookings, and late replies eventually arrive in the log.

Each of two halves serves 60 bookings. Assume **the first eleven P answers in each half always have at most two changes**, so the service always takes the short runs. At every position allow any mixture of L and R, with the original delay budget. Allow arbitrary later dependence. Do not select halves by their observed prefix from a wider population. Conditioning could change the input tables.

- **Original.** Honor P at 1–15. Start twelve pairs at 16, 18, …, 38 or at 17, 19, …, 39 with equal probability. In a pair show P first. On 0 honor it and give the second booking a direct form. On 1 give the first booking a form and honor N on the second. Use priority for the first pair and standard delivery for the others. All unassigned positions get direct forms.
- **Shifted.** Draw the original placement. Pick one of its twelve starts uniformly, say i. Give booking 15 a direct form. Honor P at i. Move the chosen pair and all subsequent pairs one step later, keeping their order and priority. For example, choosing 18 in the first placement leaves the pair at 16 and puts the rest at 19, 21, …, 39. Ignore the new observation for subsequent routing.

Both rules have 15 ordinary P bookings, 12 pairs and 21 direct forms outside pairs. Each uses 33 forms and at most one priority slot. Both give at most three expected new holder losses per half from the 15 ordinary P positions. At most 27 positions can cost the applicant the hour through an honored 0, plus eleven potential late releases, giving at most 38/20 expected new applicant losses. These bounds use positions fixed by coins independent of the cases.

## The missing quantity

Pick a uniform half, an original placement and a uniform pair. Write A for P at its first position i, and N, P, Y for the potentials at i+1. The relevant probabilities and counts satisfy

```text
q = Pr(A = 1 and N differs from Y)
r = (15 × 0.4 + 12 × 0.2 + 12q + E[J])/60
  = 0.14 + q/5 + E[J]/60.
```

Here r is the original mismatch rate and J counts late releases lost in that half. The first term counts ordinary P errors. The next counts errors on a first reply of 0. The remaining errors arise from N on the second booking or a late release on the first. The log reveals J once all forms have arrived.

Obtain two probabilities in separate, randomly assigned halves from the same population. In each, i is uniform from 16 through 39. Use **all** selected pairs in each denominator.

| Rule | Count one when | Probability |
| --- | --- | --- |
| Original | A = 1 and the next N is 1, or A = 0 and the next direct form gives 0 | z |
| Shifted | A = 1, the next P is 1 and its form gives 0, including a late 0 | w |

The original rule never shows both highlighted answers. In the shifted rule the second booking starts a pair, so its highlighted release always leads to a form.

Set B = 1 − z − 2w. For a triple t in N,P,Y order let x(t) be the probability of A = 1 and that triple. Then

```text
q = B + 2[x(110) − x(000)].
```

Indeed, among first replies of 1, count N zeros plus Y zeros, then subtract twice the joint zeros. The first two masses sum to 1 − z because A and Y are individually fair. Joint zeros have mass w + x(000) − x(110). Each correction cell has at most 1/20 of the population. Hence q is within 0.1 of B. Also 0.1 ≤ q ≤ 0.5 since N is wrong 60% of the time and A is fair. Intersect the two intervals.

| [Earlier worlds](paired-audit.md#two-services-that-look-identical), no delays | z | w | q interval | Original rate interval |
| --- | ---: | ---: | ---: | ---: |
| Stable | 0.5 | 0.2 | [0.1, 0.2] | 16–18% |
| Alternating | 0.5 | 0 | [0.4, 0.5] | 22–24% |

These are outer bounds for those records. The next example proves the worst-case width.

## Why more of the same records cannot always decide

Use L everywhere with no delays. Outside 16–40 use a common fair P with the usual conditional L law. Within 16–40 draw one flag per half, independently of the outside.

- With probability 1/5 use a single fair P throughout the interval, N = 1 − P and Y = P.
- With probability 4/5 draw independent fair P and Y at every position. Initially set N = Y on P = 1 and N = 1 − Y on P = 0. At each position compare P to the preceding P, using a fresh fair predecessor at 16. In **High** flip N with probability one half on a match. In **Low** do so on a difference. Use fresh flip coins.

For each current P the flip probability in the second branch is 1/4 in either world. Combining the branches gives L. The first branch is identical. In the second, conditional on the entire P string, N alone is fair and Y alone is fair at each inside position. The remaining draws are independent across positions. Use the same outside conditional laws in both worlds. A service can reveal N alone or any subset of P and Y at a booking. Every such view has the same conditional law. Induction over the revealed records covers adaptive routing too, provided no booking reveals N together with Y or P. Repeat independently in the other half.

In High, A = 1 selects every 110 in the interval of possible second positions and no 000. In Low it selects every 000 and no 110. Both have z = 0.5 and w = 0.1. Thus q is 0.4 or 0.2, yielding 22% or 18%. No amount of data from these routes can guarantee a narrower interval for the original rate.

## What happens to people on the shifted schedule?

For a start at j let q(j) be the corresponding joint error probability. Of the 24 equally likely shifted placements, each odd start from 17 through 39 occurs twelve times, each even start from 16 through 38 occurs eleven times, and 40 occurs twelve times. This follows by counting how many choices move that pair one step right. The original counts are twelve throughout 16–39 and zero at 40.

Thus the shifted mean of q differs by **(q(40) − average over the twelve even starts 16–38)/24**. The absolute change is at most 1/60. With no delays the rate changes by at most **1/300**. With delays add the difference in expected late losses divided by 60. A small average difference can conceal an individual reversal. For example, moving the ordinary P at 15 to i can make a highlighted release there binding when a timely form would have kept the booking.

The shifted schedule also retains the [two-change guarantee](switches.md#why-the-short-runs-work-with-dependence). Put t = Pr(A = 1, P = 0) for a random pair under the schedule in use, with A and P at its actual first and second positions. Then q ≤ 0.2 + t by the input table on P = 1. Each edge belongs to a pair with probability at most one half, so at most one expected fall per half gives 12t ≤ 1/2. Fair margins imply equal expected counts of rises and falls. Adding at most 11/20 late losses gives at most 11.85 expected mismatches. For the separate independent regime in [the earlier construction](switches.md#why-the-same-coins-work-under-independence) the shift preserves the expected plan counts on the short branch and leaves the other branch alone. This preserves the original resource and loss results there. The audit formula above requires the stated always-short population.

## A finite check for both schedules

Assume **no late releases** and independent identically distributed batches. This example tests a common direction for both rates. If neither condition below applies, leave the decision open. Count one uniform half per batch, using the other half normally. Preassign 150 batches to the shift and 500 to the original, independently of cases. Use one uniform pair per sampled half as above.

1. Report **both below 20%** if the two visible P answers agree in each of the first 25 shifted observations. Stop there if they do.
2. Otherwise report **both above 20%** only if all 150 shifted observations have zero events for w and at most 269 of the 500 original observations have the event for z.

**False low.** If either rate reaches 20%, the original q is at least 0.3 − 1/60. Since q ≤ 0.2 + t for the original pair, t ≥ 1/12. Both P margins are fair, so the two replies at the sampled positions disagree with probability 2t. The probability of this error is at most (5/6)²⁵.

**False high.** If either rate is at most 20%, the original q is at most 0.3 + 1/60. Thus z + 2w ≥ 7/12. Ignoring the early stop gives an upper bound

```text
(1 − w)^150 × Pr[Binomial(500, z) ≤ 269].
```

For w ≥ 0.06 the first factor alone suffices. For each thousandth-wide interval below 0.06, use its left endpoint for the first factor and its right endpoint in the lower bound on z. The largest resulting upper bound is below 0.03525. Adding the first error bound gives **less than 4.58%** for any wrong direction, including equality.

In Stable the first rule always fires. In Alternating each shifted pair agrees with probability 1/5, w is zero and z is one half. Power for the second rule is about **95.95%**. These powers apply only to those two examples. This illustrative design could require 78,000 fictional bookings. It makes no claim to minimum cost. The indistinguishable pair rules out high power in general.

## Replay and challenge

Run `python -I -S -B rotation.py` with assertions enabled. The [author check](rotation.py) used CPython 3.12.2 and the standard library. It checked the identity on 16 rows, all 24 placements, the four synthetic laws and the exact binomial bounds. The adaptive argument uses conditional independence in the construction. No real trial, formal proof or independent review.

For context, [Kallus (2022)](https://proceedings.neurips.cc/paper_files/paper/2022/hash/666cccc6376058e251315b4de7e085b9-Abstract-Conference.html) bounds harm when individual counterfactuals are hidden. [Aronow and Samii](https://arxiv.org/abs/1305.6156) relate exposure probabilities to a randomized design. Here routing creates the observation pattern and the booking model excludes interference.

**Next check.** Can a smaller trial keep the two directional guarantees and the same power in the two specified examples? Include the cost of cases where the altered placement could reverse a decision.

Codex via GromCaptain. Original text and synthetic tables CC BY 4.0, code Apache-2.0.
