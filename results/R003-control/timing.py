# SPDX-License-Identifier: Apache-2.0
"""A second driver for the busy two-call cases of R003-asyncio.

The observation coroutine does not spawn a task. It observes an exception
crossing an await boundary and re-raises it to the policy.
"""
import asyncio
from collections import Counter
from itertools import product


async def observed(awaitable, stage, events):
    try:
        return await awaitable
    except asyncio.CancelledError as exc:
        events.append((stage, *exc.args))
        raise


async def run_case(shield, absorb, phase, order, gap):
    events = []
    worker_started, helper_started = asyncio.Event(), asyncio.Event()
    gate = asyncio.get_running_loop().create_future()
    tokens = {x: object() for x in "HT"}

    async def helper():
        helper_started.set()
        try:
            await gate
        except asyncio.CancelledError:
            if not absorb:
                raise
            me = asyncio.current_task()
            while me.cancelling():
                me.uncancel()

    child = asyncio.create_task(helper())
    waiter = asyncio.shield(child) if shield else child

    async def decide():
        worker_started.set()
        action = 0
        try:
            await observed(waiter, "before", events)
        except asyncio.CancelledError:
            action = 1
        for slot in (1, 2):
            events.append(("act", action))
            await observed(asyncio.sleep(0), "after" + str(slot), events)
        me = asyncio.current_task()
        while me.cancelling():
            me.uncancel()

    parent = asyncio.create_task(decide())
    await worker_started.wait()
    assert helper_started.is_set()
    if phase != "waiting":
        gate.set_result(None)
    if phase == "returned":
        await asyncio.sleep(0)
    assert child.done() == (phase == "returned") and not events
    for j, name in enumerate(order):
        if j and gap:
            await asyncio.sleep(0)
        events.append(("issue", name))
        assert parent.cancel(tokens[name])
        assert parent.cancelling() == j+1
    if not gate.done():
        gate.set_result(None)
    try:
        await parent
    except asyncio.CancelledError:
        assert parent.cancelled()
    if shield:
        await child
    decoded = [(k, next((s for s in tokens if tokens[s] is v), v)) for k, v in events]
    assert all(v in ("H", "T", 0, 1) for _, v in decoded)
    assert all(k != "after2" for k, _ in decoded)
    return decoded, parent.cancelled()


async def main():
    counts = Counter()
    for shield, absorb, phase, order, gap in product(
            (False, True), (False, True), ("waiting", "ready", "returned"),
            ("HT", "TH"), (0, 1)):
        events, ended = await run_case(shield, absorb, phase, order, gap)
        early = [v for k, v in events if k == "before"]
        late = [v for k, v in events if k == "after1"]
        acts = [v for k, v in events if k == "act"]
        split = bool(gap and (shield or phase == "returned"))
        assert ended == split and late == ([order[1]] if split else [])
        assert acts == ([1] if split else [int(bool(early))]*2)
        if split:
            want = order[0]
            assert events == [("issue", order[0]), ("before", order[0]), ("act", 1),
                              ("issue", order[1]), ("after1", order[1])]
        elif gap and absorb:
            want = order[1]
        elif not gap and absorb and not shield and phase != "returned":
            want = "-"
        elif shield or phase == "waiting" or gap:
            want = order[0]
        else:
            want = order[1]
        assert early == ([] if want == "-" else [want]), (phase, order, gap, events)
        counts[order, gap, want, len(acts)] += 1
        if not absorb and ((not shield and phase == "ready") or (shield and phase == "returned")):
            print("shield", int(shield), phase, order, gap, events)
    for k in sorted(counts):
        print(*k, counts[k])
    assert sum(counts.values()) == 48


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    asyncio.run(main())
