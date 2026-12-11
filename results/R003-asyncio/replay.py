# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Run in a fresh interpreter with python -I -B replay.py."""
import asyncio
import json
import sys
from collections import defaultdict
from itertools import combinations, product

PHASES = ("waiting", "ready", "returned")
ORDERS = ("", "T", "H", "HT", "TH")
PLANS = ("00", "01", "10", "11")


def clear_requests():
    # Deliberate suppression in this closed experiment, after observation.
    task = asyncio.current_task()
    while task.cancelling():
        task.uncancel()


async def helper(gate, entered, consume, clear):
    entered.set()
    try:
        await gate
    except asyncio.CancelledError:
        if not consume:
            raise
        if clear:
            clear_requests()


async def decide(waiter, started, plan, listen, events, clear):
    started.set()
    pause = False
    try:
        await waiter
    except asyncio.CancelledError as exc:
        events.append(("caught", exc.args))
        pause = listen
    for bit in plan:
        events.append(("act", int(pause or bit == "1")))
        await asyncio.sleep(0)
    if clear:
        clear_requests()


def state(task):
    return task.done(), task.cancelled(), task.cancelling()


async def episode(case, traced, clear):
    shield, consume, phase, order, plan, listen = case
    gate = asyncio.get_running_loop().create_future()
    entered, started = asyncio.Event(), asyncio.Event()
    tokens = {name: object() for name in "HT"}
    events = []

    def spy(frame, event, arg):
        if frame.f_code is not decide.__code__:
            return None
        if event == "exception" and isinstance(arg[1], asyncio.CancelledError):
            events.append(("trace", arg[1].args))
        return spy

    child = asyncio.create_task(helper(gate, entered, consume, clear))
    waiter = asyncio.shield(child) if shield else child
    if traced:
        sys.settrace(spy)
    try:
        parent = asyncio.create_task(decide(waiter, started, plan, listen, events, clear))
        await started.wait()
        assert entered.is_set() and not gate.done()
        if phase != "waiting":
            gate.set_result(None)
        if phase == "returned":
            await asyncio.sleep(0)  # helper ran, its done callbacks have yet to run
        G, C = gate.done(), child.done()
        assert (G, C) == (phase != "waiting", phase == "returned")
        assert waiter.done() == (C and not shield)
        assert not events and state(parent) == (False, False, 0)
        calls = tuple((name, parent.cancel(tokens[name]), state(parent)) for name in order)
        assert calls == tuple((name, True, (False, False, j))
                              for j, name in enumerate(order, 1))
        if not gate.done():
            gate.set_result(None)
        await parent
        if shield:
            await child
    finally:
        if traced:
            sys.settrace(None)

    assert state(parent) == (True, False, 0 if clear else len(order))
    assert parent.result() is None
    assert child.done()
    caught = [value for kind, value in events if kind == "caught"]
    seen = [value for kind, value in events if kind == "trace"] if traced else caught
    assert len(seen) <= 1 and seen == caught
    prefix = (["trace"] if traced else []) + ["caught"] if caught else []
    assert [kind for kind, _ in events] == prefix + ["act", "act"]
    source = next((name for name, token in tokens.items() if seen == [(token,)]), "-")
    assert bool(seen) == (source != "-")
    actions = tuple(value for kind, value in events if kind == "act")
    # Predict from the schedule and implementation, separately from the handler.
    if not order or (consume and not shield and not C):
        expected = "-"
    elif shield or not G:
        expected = order[0]
    else:
        expected = order[-1]
    assert source == expected, (case, expected, source)
    assert actions == ((1, 1) if listen and seen else tuple(map(int, plan)))
    i, d = int("H" in order), int(source == "H")
    assert d <= i
    base = calls, actions, state(parent), state(child)
    fields = dict(G=G, C=C, E=bool(caught), P=shield,
                  R=caught == [(tokens["H"],)])
    # Decode using just the named observations and the base record.
    if order:
        active = shield or C or child.cancelled()
        assert active == fields["E"]
        if not clear:
            assert active == (child.cancelled() or child.cancelling() == 0)
        which = order[0] if shield or not G else order[-1]
        assert fields["R"] == (active and which == "H")
    assert fields["R"] == bool(d)
    return base, fields, (i, d, *actions), source


def mixed(rows, extra):
    cells = defaultdict(set)
    for base, fields, (i, d, a, b), _ in rows:
        key = base, tuple(fields[k] for k in extra)
        cells[key].add(a == b == i == d)
    return len(cells), sum(len(labels) > 1 for labels in cells.values())


def minimal(rows):
    exact = []
    for n in range(6):
        for subset in combinations("GCEPR", n):
            if not mixed(rows, subset)[1] and not any(set(x) <= set(subset) for x in exact):
                exact.append("".join(subset))
    return exact


async def run(export):
    assert sys.gettrace() is None and asyncio.Task.__module__ == "_asyncio"
    flags = (False, True)
    cases = product(flags, flags, PHASES, ORDERS, PLANS, flags)
    table, retained = {}, {}
    for case in cases:
        for clear, target in [(True, table), (False, retained)]:
            row = await episode(case, True, clear)
            plain = await episode(case, False, clear)
            assert row == plain, case
            target[case] = row
            if export:
                print(json.dumps(dict(case=case, clear=clear, base=row[0], fields=row[1],
                                      history=row[2], source=row[3])))
        assert table[case][1:] == retained[case][1:]
    if export:
        return
    assert len(table) == 480
    histories = {row[2] for row in table.values()}
    assert histories == {h for h in product((0, 1), repeat=4) if h[1] <= h[0]}
    print("480 inputs x 2 cleanup policies, traced and plain agree, 12 projected histories")
    for title, rows, minima in [
        ("H or none", [r for c, r in table.items() if c[3] in ("", "H")], ["E", "R", "CP"]),
        ("direct", [r for c, r in table.items() if not c[0]], ["R", "GC", "GE"]),
        ("both", list(table.values()), ["R", "GCP", "GEP"]),
    ]:
        assert minimal(rows) == minima
        print(title, len(rows), "minimal", minima)
        for extra in ("", "E", "GE", "GCE", "GCEP", "R"):
            print("  %-5s cells %2d mixed %2d" % (extra or "base", *mixed(rows, extra)))
        assert mixed(rows, "R")[1] == 0
    for caseset, expected, minima in [
        (("", "H"), (16, 0), [""]), (ORDERS, (52, 4), ["R", "GP"])
    ]:
        rows = [r for c, r in retained.items() if c[3] in caseset]
        assert mixed(rows, "") == expected and minimal(rows) == minima
        print("retained", len(rows), "base", expected, "minimal", minima)
    # Hold the decision rule and plan fixed even within each pair.
    for order, route1, route2, extra in [
        ("H", (False, True, "waiting"), (False, True, "returned"), ""),
        ("HT", (False, False, "waiting"), (False, False, "ready"), "E"),
        ("HT", (False, False, "returned"), (True, False, "returned"), "GCE"),
    ]:
        pair = [table[(*route, order, "11", True)] for route in (route1, route2)]
        assert mixed(pair, extra) == (1, 1)
        assert {r[2] for r in pair} == {(1, 0, 1, 1), (1, 1, 1, 1)}
        print(order, extra or "base", [r[3] for r in pair], pair[0][0])
        busy = [table[(*route, order, "00", True)] for route in (route1, route2)]
        # Without a competing signal, a responsive busy worker now separates the pair.
        assert mixed(busy, extra) == ((2, 0) if order == "H" else (1, 1))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required. Omit -O.")
    if sys.argv[1:] not in ([], ["--rows"]):
        raise SystemExit("Expected no arguments or --rows.")
    asyncio.run(run(bool(sys.argv[1:])))
