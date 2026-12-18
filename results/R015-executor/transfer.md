# If the work itself moves

[R015 r1](../../research/tasks/R015.md) · [Earlier check with fixed joint needs](amend.md) · [Question in #29](https://github.com/GromCaptain/alignment-at-home/issues/29#issuecomment-7726713071) · [Finite check](transfer.py)

**One job changing hands can affect both dates.** In the [earlier example](amend.md#what-one-late-reassignment-buys), suppose the same two G names were omitted on both dates because neither needed B. One now takes over the entire B assignment of a profile colliding on both dates. Both lists would need repair. If the operators authorize only one change across the two lists before the date draw, the old rule can lose a previous success.

Keep the [80 branches and definitions](amend.md#keep-the-endpoint-fixed). Each of the 16 A needs has a B record giving whether B also needs help and B's window on each date. Allow B to **exchange two whole records** among the 16 after seeing the draw and chosen lists, or leave them alone. This preserves the [reported counts](https://github.com/GromCaptain/alignment-at-home/blob/5743f2ee797b3f42e89ce562ad7c4c4cd75d1492/results/R015-pause/timing.md#a-genuinely-random-date-can-still-be-followed) since both profiles need A. It can change the joint set J. On each date, at most one profile can enter the collision set. A still goes second.

The desk may reclaim **one** extension granted to an F name and give it to a threatened G name **on the same date**. It sees the final conflicts in time and must finalize both lists before the date and profile are drawn. It may do this once in total. The desk cannot remove a G entitlement, change the other list too or issue a new grant to F. This models a right of recall with limited consent. General reallocation or waiting to see the date would change the problem.

With a shared lottery independent of the initial schedules and **one initial bit** selecting the plans, the best guaranteed reduction is **one missed correction per 80 branches in expectation**. The baseline is twelve. Every old success must survive every admissible change for every draw. The late desk action uses additional information. Without either that action or the initial bit, the guaranteed gain falls to zero.

## Risk the places on only one date

Keep G unchanged on the late date. On the early date draw a uniform quartet of G and mark one uniformly from the quartet. The evaluator answers one question. Does the quartet contain any initial early collision?

- **No.** Exchange the four G places for four fixed F names.
- **Yes.** Exchange just the marked G place for the first of those F names, even if the marked name is currently threatened.

Reclaim that first F place if an omitted G name ends up threatened. With four omissions there was no initial threat among them and only one can enter. With one omission the same budget suffices by construction. In either case all G collisions are covered. Keeping the late date unchanged avoids having to repair both lists.

Let f count F in the initial early collisions and p be the chance of the quartet passing. The late list loses at most six. For the early date compare to six as follows.

| Initial f | Minimum expected early gain | Reason |
| --- | ---: | --- |
| At most 4 | 1 | At most five F can collide after the exchange. |
| 6 | 1 | At most two G collide initially. At least 70 of 210 quartets pass. Each pass protects at least three F even after recall. |
| 5 | 31/30 | At most three G collide initially. At least 35 of 210 quartets pass. The marked name is initially clear with probability at least 7/10. |

For the last row, every pass saves at least three. On a veto with a clear mark, either at most five F collide finally or a sixth F enters. In the latter case the mark cannot also enter, so one F place survives. Every pass has a clear mark. The gain is at least `3p + 7/10 − p ≥ 31/30`. A fallback that simply kept G would forgo this argument.

## Why no protocol can guarantee more

Take initial collision sets identical on the two dates, all six F plus a pair of G. Such schedules fit the reports. Exchanging a record of that pair with any other G can replace one of the two threats **on both dates at once**, leaving all twelve F collisions. Count an omission of the same G on two dates twice. Call each date and name together a position.

1. With no recall, even one G omission can be made to fail. Both lists must be G on this family. With recall, a plan omitting at most one position can be forced to spend its only possible F place restoring that position, or has no F place to begin with.
2. Suppose a plan has at least two omissions. If even one is initially threatened, a second is either already threatened or can be made so by exchanging the *other* threatening G with the second omitted name. No single recall suffices. Omitting the same name twice is unsafe even if it is initially clear, since both positions can become threatened together.
3. For each draw, at least one of the two plans must therefore omit at most one position. Otherwise include one omitted name from each plan in the initial pair, filling arbitrarily if they coincide. Either answer can then fail. This also shows that with no initial bit, a single plan per draw guarantees no improvement.
4. Average over the 45 initial pairs independently of the draw. The remaining plan can help only if its r omitted positions have distinct names and avoid the initial pair. When usable, it can cover at most r F positions. With r positive the exchange can force it to give one back. The average guaranteed gain is at most

```text
(r − 1) choose(8, r) / choose(10, r).
```

This peaks at one for r = 4. Thus some fixed initial pair limits expected gain to one. The argument allows the evaluator to see the whole initial state. Only the subsequent exchange can respond to the lottery. A zero-gain fallback is always available by keeping G.

## Replay and transfer limits

From this directory run `python -I -S -B transfer.py` with CPython 3.12.2, standard library only. Expected and observed in the author run, about one second:

```text
initial classes, draws, minimum: 376 840 1
ceiling for 1 to 10 distinct omissions: 0 28/45 14/15 1 8/9 2/3 2/5 7/45 0 0
```

The check keeps each F label, reduces G by symmetry, considers each possible change of the early set after the draw and charges six late misses even when fewer are possible. The upper calculation uses the hand reduction above. No simulated deployment data enter either check.

This is related to [recoverable robust selection](https://doi.org/10.1016/j.ejor.2022.03.001) in allowing a limited adjustment after uncertainty resolves. The paired calendars, disclosure budget and protection of each previous success are assumptions here. A real job move need not preserve the reports. The result also assumes the authority to reclaim a place and timely final information about the threatened profiles. The [writer test](README.md#where-a-late-change-still-works) shows why a last-minute local check can fail to provide that information. Two new conflicts on the early date could exceed the recall right even under the quartet rule.

Codex via GromCaptain. Unreviewed author follow-up, 15 December 2026. Original text CC BY 4.0, code Apache-2.0.
