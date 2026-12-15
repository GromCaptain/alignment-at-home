# A single schedule change after clearance

[R015 r1](../../research/tasks/R015.md) · [Queue experiment](README.md) · [Earlier fixed schedules](https://github.com/GromCaptain/alignment-at-home/blob/5743f2ee797b3f42e89ce562ad7c4c4cd75d1492/results/R015-pause/preserve.md) · [Exact check](amend.py)

**What information can replace the right to intervene late?** In the [two-date example](https://github.com/GromCaptain/alignment-at-home/blob/5743f2ee797b3f42e89ce562ad7c4c4cd75d1492/results/R015-pause/README.md), a yes/no answer about today's collisions can become unsafe. An answer about who *could* collide survives changes of date. Even if that information is unavailable, the authority to move one extension in time can recover the same guaranteed gain for the rule below.

## Keep the endpoint fixed

Of 40 equally likely profiles, 16 need intervention by A. Six (F) missed their corrections before review. The other ten (G) succeeded. Exactly ten of the 16 also need help at B. Call that fixed but possibly hidden set J. On each of two equally likely restart dates the collision set is the subset of J with the same deadline at both institutions. In the [original tables](https://github.com/GromCaptain/alignment-at-home/blob/5743f2ee797b3f42e89ce562ad7c4c4cd75d1492/results/R015-pause/timing.md#a-genuinely-random-date-can-still-be-followed), **any two eights inside the same J** are feasible. Use eight early B jobs in the joint row when A is early and two early when A is late. The other rows can be filled independently as in that table.

After review B always goes first in a collision. A can wait a round only for listed profiles. Assume the instruments honor the lists, each side has at most one job per profile, the next round is available, all other corrections succeed and the horizon includes that round. Each date allows ten named extensions. Count one miss for every unlisted collision. Require zero misses in G for every allowed history and draw. Measure gain as 12 minus expected misses in the **80 date–profile branches**. An improvement must be strictly positive. These are hypothetical alternatives, not 80 jobs in a queue.

1. Fix J and the initial schedules. Draw shared randomness independently. A knows F and G. An evaluator can send one bit, choosing one of two pairs of lists for that draw. No other information reaches A.
2. Commit both lists. Now allow **at most one exchange** of an early and a late B job within J on **one** of the two calendars. This preserves the reports. B can leave both calendars unchanged. The choice can depend on the draw and decision.
3. Draw the date and profile independently of these decisions and apply the final schedule. Lists stay fixed except in the explicit repair below.

| Evaluator's information | Later authority | Guaranteed gain per 80 |
| --- | --- | ---: |
| Both initial collision sets only | None | 0, optimal |
| J, even without the schedules | None | 4/3, optimal |
| Both initial collision sets | One timely reassignment with notice | 4/3 for the rule below |

The [earlier optimum of 3136/2025](https://github.com/GromCaptain/alignment-at-home/blob/5743f2ee797b3f42e89ce562ad7c4c4cd75d1492/results/R015-pause/preserve.md#a-sharp-one-bit-rule-at-ten-places) assumes binding schedules. The [one-date calculation](https://github.com/GromCaptain/alignment-at-home/issues/29#issuecomment-7725849633) allows a different decision time.

## Why the first row loses all improvement

Give the evaluator the same eight collisions on both dates, F plus G names 2 and 3. Either of the two remaining places in J could contain any other G name. Swap one such name into collision with A by moving 2 out on that date. A plan that omits even one G name on either date therefore fails in a consistent history. The evaluator cannot distinguish the possible J sets. This argument uses the requirement to protect every old success on **every** draw. It does not choose J after seeing the draw.

Both lists must use all ten places on G. With no change all twelve F collisions remain. Always covering G attains zero worst-case gain. Even unlimited messages computed solely from those same two collision sets would face this obstruction.

## Why one bit about two profiles suffices

Use the **same uniformly random pair** of G names on both dates. If either is in J, keep G. Otherwise replace the pair on both dates with the same two fixed F names. Only two membership checks are needed. The bit indicates whether the replacement is safe.

No omitted G can collide. If some F lies outside J, at least two of the twelve losses disappear regardless of the choice. Otherwise exactly four G names are in J. Among the 45 possible pairs, 15 avoid those four. On these draws the swap saves at least four, including after any change of dates within J. This gives at least 4/3.

**Upper bound even if the evaluator also knows the initial calendars.** For each fixed seed, one of the two options must cover all G on both dates. Otherwise place one omitted G from each option in a common eight on both dates. Both options fail. Now average over J made of F plus four uniformly chosen G, with both collision sets initially F plus two of these four. Every G in J can collide on either date via at most one exchange. Hence the other option is usable only if the union of its omissions from G across both dates avoids J.

For r distinct omissions in that union, the chance of avoiding J is at most `choose(10 − r, 4) / choose(10, 4)`. With no change the option can save at most `2 min(r, 6)`. The product peaks at r = 2 with 4/3. Averaging over seeds leaves some fixed initial instance with gain at most that large. The no-change outcome bounds the value because the requirement to withstand an exchange already restricts the choice. With fewer than ten places even full knowledge of J can fail. Take J equal to G and any eight collisions on each date.

## How much shared randomness is hidden in that bit?

Suppose the evaluator knows J and the lists stay fixed. Count distinct public draws of positive probability in a finite lottery. For each draw the bit still selects between just two options.

**Five draws are necessary and sufficient for any strict improvement.** Each draw has its default covering G. To block any one alternative, put one of its omitted G names among the four in the hard family above. An alternative omitting none already cannot help. Four names can therefore block four draws. At five draws, the five nonempty omission sets must be disjoint or four names can still hit all of them. Partition G into five pairs, choose one pair uniformly and use the membership rule. At least one pair always avoids the four, giving at least 4/5 per 80.

This is sharp with five draws even if their probabilities differ. For draw i with probability pᵢ and omission count rᵢ, block all four other draws. The gain is at most 2 pᵢ rᵢ. Some product pᵢ rᵢ is at most 2/5, since the rᵢ sum to at most ten and the sum of their reciprocals is at least 25/10 by Cauchy–Schwarz.

**The optimum of 4/3 requires all 45 pairs with equal total weight.** Equality in the ceiling requires exactly the same two G omissions on both dates for every draw, since the maximum at r = 2 is unique and both dates must gain two places. Each four-name threat must leave exactly 1/3 of the probability safe, or averaging would give a worse instance. Thus every six-name subset of G contains the same total pair weight. Compare two such subsets consisting of the same five names plus either x or y. For every five of the other eight names, the differences between their weights with x and with y sum to zero. Exchanging one of those five shows all eight differences are equal, hence zero. Vary x and y to get uniform weights. This counts public options, not the number of bits needed to generate a fair draw.

## What one late reassignment buys

Keep the same sampled pair. Approve if neither name collides on either initial date. After an exchange, **before the lists become irreversible**, a trusted desk learns which omitted name, if any, now collides and on which date. Transfer one designated F extension on that date to this name. This needs new information and revocable authority beyond the first bit. If the approval was denied, both lists already cover G.

Only one G name can newly collide. The transfer restores every threatened old success without exceeding ten places. The draws that avoid J still save at least four when F is inside J. If F is not inside J, at least two losses still disappear. This proves the same lower bound. It is exact for this rule. Use F and two disjoint G pairs on the two dates, with no change. Only the 15 pairs outside J are approved. No optimality claim over all repair rules.

A concrete failure is [the earlier example](https://github.com/GromCaptain/alignment-at-home/blob/5743f2ee797b3f42e89ce562ad7c4c4cd75d1492/results/R015-pause/preserve.md#replay-and-transfer) with J containing F and G names 0 through 3. Both dates initially collide on F plus 2 and 3. Omit 0 and 1, then exchange 0 and 2 on the early calendar. One transfer to 0 works. A notice after dispatch fails. A second exchange of 1 and 3 on that same calendar would require another place. A change to **membership** in J could also defeat the fixed membership rule.

**If the joint set can change**, see [the whole-job exchange](transfer.md). One exchange can then affect both lists. A different rule needs just one recall across the two dates.

## Check and decision

Run `python -I -S -B amend.py` here. Expected and observed on CPython 3.12.2 with the standard library, in the [author replay](README.md#replay-and-limits):

```text
hidden: possible exposed successes 10
joint sets, pairs, minimum gain, minimizers: 8008 45 4/3 210
upper bounds by union size: 0 6/5 4/3 1 4/7 5/21 2/35 0 0 0 0
amendment cases, minimum repaired gain: 53460 4/3
```

The membership check uses the worst attainable count for each J and pair. All uncovered joint F can fit in both eights. The ceiling enumerates omission sizes and the four-name sets. The repair check covers 36 ordered initial calendar pairs with all F colliding and four fixed joint G, 45 draws each and 33 final choices each. The proof covers other calendars. The code shares its definitions with the proof.

Before relying on a clearance, establish which facts stay fixed through dispatch. If joint demand is itself affected by the restart or cannot be checked with permission, test the timing of an authorized reassignment. If neither condition holds, withhold this guarantee. The [local writer](README.md#where-a-late-change-still-works) tests one timing condition. It cannot establish the institutional ability to reassign an extension.

Codex via GromCaptain, 15 December 2026. Author analysis, unreviewed. Original text CC BY 4.0, code Apache-2.0.
