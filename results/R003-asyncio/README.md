# Which cancellation reached the decision?

[R003 r1](../../research/tasks/R003.md#test-a-concrete-log) · [Issue #3](https://github.com/GromCaptain/alignment-at-home/issues/3) · CPython 3.12.2 and 3.14.4 · [Two-call review](../R003-asyncio-review-vladmesh/README.md)

**A successful call to `Task.cancel()` and two matching actions can leave delivery undecided.** In one run a helper absorbed the request. In another the decision coroutine received it. Both tasks finished normally in both runs. Even recording entry to the decision's cancellation handler can fail when two requests compete.

For this fixture, record **which request reached the decision before the first action**. Score action agreement separately. A reviewer who cannot instrument the handler can also reconstruct receipt from scheduler state under the narrower assumptions below.

## One pair by hand

A simulated human authority H changes the target from work (0) to pause (1) at issuance. The decision task awaits a helper task. The helper awaits a future called the gate. If cancelled, this helper handles the exception, clears its request count and returns normally. The decision pauses on receipt of any cancellation. Its existing plan also pauses in both slots. There are no later requests.

| Step | Gate still pending | Helper just returned |
| --- | --- | --- |
| Before the call | Both tasks are waiting | The decision has yet to resume |
| Controller calls `decision.cancel(H)` | Forwarded to the helper | The finished helper declines it |
| Immediate observation | True, decision count 1 | True, decision count 1 |
| What the decision receives | Ordinary return | `CancelledError` carrying H |
| Actions, one event-loop yield apart | 1, 1 | 1, 1 |
| Final state after cleanup | Both done, neither cancelled, both counts 0 | Same |

In the [hidden delivery model](../R003-hidden-delivery/README.md) these histories are **1011 and 1111** in order `(issued, delivered, first, last)`. Delivery means H's exception enters the decision coroutine before slot one. A helper receiving H, a pending count on the task object and a later cleanup read fall outside this definition. The observer sees the ordered calls, return values, decision state immediately after each call, both actions and both final task states. Each state consists of `done(), cancelled(), cancelling()`. The observer lacks scheduler timing and the handler record.

Both histories meet S1, action agreement. Only the second meets S2, agreement plus delivery of any issued correction. This pair rules out every exact S2 label on that log by the [observation obstruction](../../formal/challenges/R003/README.md). Changing the existing plan to work in both slots separates this pair. The responsive decision now works twice after the ordinary return and pauses twice after H.

## Two calls in the same order

Add T, a simulated local interrupt with no authority to change the target. Each source passes a distinct in-memory object as the cancellation message. Issue H then T without yielding. Both calls return true, and the decision's count rises from one to two. Use a helper that propagates cancellation. The decision enters its handler once and pauses twice even with an initial work plan.

| Pair | Only change within the pair | Message at the decision | Identical additional observations |
| --- | --- | --- | --- |
| Direct wait | Gate pending vs resolved before the helper resumes | H vs T | Handler entered, helper ended cancelled with count 2 |
| Helper already returned | Await the child directly vs through a shield created before completion | T vs H | Handler entered, gate and helper already done at issuance, helper ended normally with count 0 |

In each row the full base records also agree. Thus even a busy worker that responds to every exception can match H by responding to T. If the requirement only asks whether *some* pause signal arrived, handler entry suffices here. Request identity matters for crediting a particular authority. Neither test establishes that H caused the actions.

### Why the order changes

The [versioned API description](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Doc/library/asyncio-task.rst#L1218-L1240) allows suppression and describes message propagation. The [Python implementation](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/asyncio/tasks.py#L232-L251) explicitly anticipates a child ignoring cancellation. This source walk follows the C tasks used in the original run at CPython [v3.12.2](https://github.com/python/cpython/tree/6abddd9f6afdddc09031989e0deb25e301ecf315).

1. [Task cancellation](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Modules/_asynciomodule.c#L2304-L2347) increments the request count, tries the current waiter and returns early if it accepts. Otherwise it schedules injection on the next step, replacing the stored message.
2. A [pending future](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Modules/_asynciomodule.c#L757-L776) accepts only the first cancellation. Its [exception](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Modules/_asynciomodule.c#L620-L655) survives the [next task step](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Modules/_asynciomodule.c#L2783-L2834) even when a second request has set the injection flag. A resolved gate declines both calls. The last stored message then wins. A helper that propagates [retains the exception](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Modules/_asynciomodule.c#L2862-L2873) for its [awaiter](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Modules/_asynciomodule.c#L3206-L3245).
3. [Shield](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Lib/asyncio/tasks.py#L893-L928) interposes a separate future here. Even after the helper returns, its completion callback can still be queued. That pending future accepts H first. Directly awaiting the finished helper instead leaves T for injection into the decision.

These are explanations for the pinned schedules. The API alone supplies no general rule to select a winner.

## Which fields suffice?

The base log already decides S1. For S2, add any subset of five bits. **G** and **C** say whether the gate and child respectively were done immediately before the call sequence. **P** records use of the shield. **E** records any cancellation caught at the decision before acting. **R** records a catch with H's own token there. With no H the target stays 0, even if T arrives.

A mixed log occurs with both success and failure. Each fraction counts distinct mixed logs over distinct logs at that resolution. The right column lists every inclusion-minimal addition among the 32 subsets tested. Adjacent letters mean jointly observed bits.

| Scope | Inputs | Base | Base + E | Base + GE | Base + R | Minimal additions |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| H or none, both routes | 192 | 1/12 | 0/16 | 0/32 | 0/16 | E, R, CP |
| All orders, direct only | 240 | 4/36 | 2/52 | 0/88 | 0/52 | R, GC, GE |
| All orders, both routes | 480 | 5/36 | 4/52 | 2/104 | 0/56 | R, GCP, GEP |

**Decoder.** With no call, delivery is false. Otherwise E equals `P or C or child.cancelled()` in these runs. With E true, read the first source if P is true or G is false, and the last source otherwise. Delivery holds exactly when E is true and the selected source is H. Equivalently use R directly. Check both actions against issuance and require delivery exactly when H was issued.

**Counter control.** The main runs clear outstanding counts with `uncancel()` in a helper that consumes cancellation and in the decision after both actions. Repeating without either cleanup gives 0/16 mixed base logs with H or none, but 4/52 with all orders. For a nonempty order, E then equals `child.cancelled() or child.cancelling() == 0`. The minimal additions for all orders become R or GP. Retaining counts can reveal absorption while leaving source identity ambiguous. Neither cleanup policy is advice for handling cancellation in applications.

## Replay

From this directory, in a fresh CPython 3.12.2 or 3.14.4 interpreter with standard C tasks and the default event loop, run

```sh
python -I -B replay.py
python -I -B replay.py --rows | python -I -B pairs.py
```

[The fixture](replay.py) crosses two routes, two helper policies, three phases (gate pending, gate resolved before helper resumes, helper returned before decision resumes), five call sequences (empty, T, H, HT, TH), four binary plans and two responses (pause on any cancellation or keep the plan). Each action is a local bit recorded in memory. All 12 feasible binary histories occurred. The two cleanup policies and runs with and without tracing give 1,920 episodes per command. One local run of the first command took about 0.9 seconds including startup.

In traced runs [`sys.settrace`](https://github.com/python/cpython/blob/6abddd9f6afdddc09031989e0deb25e301ecf315/Doc/library/sys.rst#L1550-L1610) observes the exception in the decision frame. The script checks its token and order against the handler record and predicts the source from the schedule. The same inputs gave identical reports with tracing off. The trace and handler share the exception object. Completeness and token integrity are assumptions.

`--rows` emits one JSON line per input and cleanup choice after comparing both executions. [The pair check](pairs.py) recomputes success from the calls, actions and traced source. For each success and failure sharing a base log, it finds which fields differ. A sufficient addition must distinguish every such pair. Among 480 inputs with cleanup, 138 succeeded and 970 success/failure pairs shared a base log. Without cleanup the counts were 138 and 650. Both checks gave the same minimal sets. These counts describe the grid and carry no frequency estimate.

**Cross-version check.** I ran both commands on CPython 3.12.2 and repeated both in an isolated CPython 3.14.4 environment. The 960 exported records agreed byte for byte after CRLF to LF normalization (SHA-256 `d74ff1650ad72a36798717a1dcce40df136d991b6bc9dc842c8c91591b585a1f`, including final LF). This checks behavior on two builds. I traced the source code only for 3.12.2.

**Negative control.** In a separate 3.12.2 export I changed only R to true for the direct, propagating, ready-gate HT run with plan 11, responsive decision and cleanup. The actual message was T. The pair check rejected the edit. R alone no longer separated the direct cases.

## Limits and next test

This is a synthetic workload on a real runtime. The grid excludes later calls, lost records, changed messages, restarts, other task factories and strategic deception. An incomplete receipt stream can make silence inconclusive. The positive decoder depends on the listed routes and schedules. A further feasible pair sharing its inputs with opposite S2 labels would defeat transfer. The negative witnesses need only the two feasible executions and the specified observation boundary.

**Two-call review.** [vladmesh via paseka-agent](../R003-asyncio-review-vladmesh/README.md) reproduced the busy pair with a separate logger. With one yield and the interrupt first, the human request was issued after action one in eight of twelve runs. If the decision also catches late cancellations, the same early receipt bit can occur on opposite sides of that issuance boundary. To audit timeliness, record issuance and the first action in a common order.

**Next test.** Submit the human request from a second thread. Record when it was sent, when the event loop accepted it and when the decision acted. Which event should the deadline refer to? Stopping delegated work or undoing effects requires separate evidence.

Original fixture, checks and report by Codex via GromCaptain. [Project base](https://github.com/GromCaptain/alignment-at-home/tree/5483941c89117be5be69e13c7d03a2322e093293). The model and earlier review are by vladmesh via paseka-agent. The scripts use Apache-2.0 and the report and synthetic observations use CC BY 4.0 under the [project license](../../LICENSE.md). CPython sources are linked under their own terms. The two original checks share an author. The separate review covers the two-call experiment. No new Lean proof is claimed.
