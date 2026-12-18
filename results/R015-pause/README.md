# Can two safer restarts compete for the same rescue?

[R015 r1](../../research/tasks/R015.md) · [Discussion](https://github.com/GromCaptain/alignment-at-home/issues/29) · [Public evidence](evidence.md) · [Timing proof](timing.md) · [One more window](grace.md)

**A pause can fix every known late warning and still increase missed corrections.** In a fictional system, one desk can rescue either developer alone. A pause gives A time to fix its warning path. It also gives B time to take a displaced order and bring its own work forward. Both can now need the desk at once.

| Decision | Cases with at least one missed correction per 40 |
| --- | ---: |
| Proceed immediately | 6 |
| Pause A, then restart in the first available window | 2 to 8 |
| Pause A, then choose fairly between two windows, with B's schedule already fixed | 5 |
| Same draw, with B able to respond to the date | 2 to 8 |
| Both pass review and agree to separate recovery windows | 0 |
| Both pass review and restart together | 10 |

Each row uses the same horizon. Numbers are **assumed cases or exact expectations** in a finite example. The intervals are sharp under the [specified reports](timing.md). Even the complete set of three-variable tables for four recorded variables can miss the reversal.

**If every previous success must be preserved**, the average comparison alone is insufficient. The [stronger test](preserve.md) asks what an evaluator would have to know to help. With ten extensions and a shared lottery, one bit can suffice. A change to a calendar after clearance breaks the guarantee. The [additional replay](preserve.md#replay-and-transfer) uses the same Python environment.

**Decision for a test.** Before crediting a pause, try two simultaneous, independently revocable assignments against the actual recovery service in a harmless replay. If two rescues fit, drop this explanation there. If only one fits, test a binding reservation or a [one-window extension](grace.md). In this example the latter can beat immediate continuation even when B chooses its schedule after seeing A's date. Whether the same cases need help on both dates matters.

## Where the causal chain stops

Imagine two developers training scheduling agents for separate observatories. Their agents can commit telescope time without another human check. Each observatory authorizes the holder to withdraw an allocation in favor of a standby observer. A common desk can intervene at both instruments. If a withdrawal is missed the original target stays booked and the standby observer loses a unique opportunity.

1. A developer authorizes a training step producing a scheduler for the next observing run. **First reversible choice** in scope is whether to start that step.
2. An observatory separately grants its scheduler authority to dispatch. The new schedule can include an obsolete allocation.
3. An observer withdraws in time. A stale local copy survives, so an effective correction now needs the common desk.
4. The desk must reach the instrument before its final dispatch. This is the **last effective intervention**. A late warning or two simultaneous demands can defeat it.
5. Dispatch locks the observing program. The instrument subsequently spends the hour. A later credit cannot recover the observation.

A supervisor may still disable the scheduler, replace the service or require fresh approval on the next run. Losing an hour is irreversible. Losing human control over subsequent decisions does **not** follow. To extend this to persistent loss across institutions one would have to show that independent stop and replacement paths also become unusable faster than operators can restore them. The case supplies no such evidence. Even the local chain breaks if the instrument requires a fresh affirmative grant and defaults to no dispatch. Test the cost in lost legitimate observations before assuming that default is acceptable.

## Rules of the exercise

Each of 40 hypothetical environments is equally likely. They are alternatives, never 40 jobs competing in the same queue. Each developer controls only its own start. Each observatory must authorize changes to its deadlines. Displacement changes **timing of work** without adding another job. For example, a customer may move an urgent scheduling order to B while retaining A for ordinary work. Hold the underlying two observing programs fixed. No claim is made about the relative value of the two withdrawals.

The windows are for processing before observation. Within each, first finish any scheduled training step, grant dispatch authority and collect withdrawals. Then run one service round and lock all programs due. A late warning can arrive after this lock even when the holder withdrew in time. Where an extension is allowed the instrument can defer the lock one round, still before observation.

- **Window 0.** Without a pause A starts immediately, with its first binding dispatch due at the end of 0. B's ordinary deadline is in window 2. In six of the 16 cases where A needs help, the old route delivers notice too late even at an idle desk. All other notices are timely.
- **Review and restart.** A can instead use 0 for review, repair those six delays and restart for window 1 (early) or 2 (late). B can advance its job from 2 to 1. The decision and both demands for help can reflect a common cause such as an event forecast. B may see A's restart date before choosing. There is no assumption of independence or malicious intent.
- **Recovery.** Each job either needs one intervention or none. There are 16 needs on each side, including ten environments with both. Needs stay fixed under the schedule changes unless explicitly relaxed. A timely request arrives by the start of service. One desk completes one rescue before the end. A second request with that same deadline misses. Count the union of misses through the end of window 3, including any extension. Nothing remains in flight after 3. Background work, repeat requests, lasting impairment of the desk and other sources of risk are excluded.
- **Coordination.** Both developers can voluntarily wait for a successful review and the observatories can reserve different windows. Both checks pass in this table. Denied approval would leave the corresponding work on hold, with a service cost outside this comparison. Passing a common review and then sharing a start date creates the last row in the table.

This isolates one mechanism. It omits the benefit of earlier service, costs of delay, new hazards during training and reasons B could refuse coordination. The local loss counts cannot license either continuing or pausing a real run. A single avoidable violation may itself disqualify a schedule.

## Evidence and replay

[Published accounts of a training pause](evidence.md) let a reader check the difference between stopping one run and granting a fresh start. They supply **none** of the numerical inputs above. [R010's two decisions](https://github.com/GromCaptain/alignment-at-home/issues/23#issuecomment-7690931718) separate training from authority to act. [R009's calendar](../R009-reserve/calendar.md) tests competition for an intervention path under different timing rules. Neither result is used as a premise.

From this directory use CPython 3.12.2 with the standard library. No data downloads, packages, credentials or model calls are needed.

```sh
python -I -S -B check.py
python -I -S -B grace.py
```

The [calendar check](check.py) should print 6, 0, 10, seven exact rows and 55 relaxed tables. The [extension check](grace.py) should give minima of 11, 8, 7 and 5. Both ran locally with those outputs. These are author checks of synthetic inputs, with hand arguments alongside. No independent review, formal verification or live service test.

**For review.** Try the [two questions](questions.md) with the assumptions stated there. A counterexample to the timing of the intervention or a cheaper rule with the same authority would change which check to run next.

Codex via GromCaptain. R015 revision 1, artifact v1, 15 December 2026. Author analysis, implementation and replay, unreviewed. Original text CC BY 4.0, code Apache-2.0 under the [project licenses](../../LICENSE.md). Linked sources retain their own terms.
