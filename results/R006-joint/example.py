"""R006. Recovery with shared publication slots. Python 3.10+ standard library.

Original code by Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""

from functools import lru_cache
from itertools import product
from pathlib import Path
import runpy


BACK = runpy.run_path(str(Path(__file__).with_name("backward.py")))
COVER = runpy.run_path(str(Path(__file__).with_name("cover.py")))
HIDDEN = ("empty", "Awork", "Aout", "Bwork", "Bout")
PLACES = ("open", "closed", "go", "late") + tuple(
    s + x for x in "AB" for s in ("q", "free", "left", "right", "a", "b", "out")
)


def vec(*names):
    assert set(names) <= set(PLACES)
    return tuple(names.count(p) for p in PLACES)


def net(early, serial):
    """Release slot on join if early, otherwise on physical publication.

    With serial service, an extra dispatch permit waits for publication receipts.
    """
    actions = []

    def rule(take, give):
        actions.append((vec(*take), vec(*give)))

    rule(["open"], ["closed"])
    permit = ["go"] if serial else []
    for x in "AB":
        slot = ["free" + x]
        rule(["open", "q"+x] + slot + permit, ["open", "left"+x, "right"+x])
        rule(["left"+x], ["a"+x])
        rule(["right"+x], ["b"+x])
        rule(["a"+x, "b"+x], ["out"+x] + (slot if early else []))
        released = permit + ([] if early else slot)
        rule(["open", "out"+x], ["open"] + released)
        rule(["closed", "out"+x], ["closed", "late"] + released)
    return actions


def maximum(mark, rules):
    i = PLACES.index("late")
    cert = COVER["solve"](mark, rules, i)
    COVER["verify"](cert, mark, rules, i)
    assert cert["value"] is not None
    return cert["value"]


def dominates(mark, hazard):
    return all(a >= b for a, b in zip(mark, hazard, strict=True))


def hazards(rules):
    target = vec("late", "late")
    proof = BACK["solve"](rules, target)
    BACK["verify"](proof, rules, target)
    return [tuple(mark) for mark, _ in proof]


# Separate labeled replay. Report identity is its index. 0..3 are approval
# bitmasks, OUT is joined but unpublished. The stop may occur at any step.
QUEUE, OUT, DONE = -1, 4, 5


def starts(old, route):
    stages = (QUEUE,) * len(route)
    if old == "empty":
        yield route, stages
    else:
        for stage in ([OUT] if old.endswith("out") else range(4)):
            yield old[0] + route, (stage,) + stages


def owns(stage, early):
    return 0 <= stage < OUT or (stage == OUT and not early)


def project(early, serial, lanes, stages, stopped, late):
    tokens = ["closed" if stopped else "open"] + ["late"] * late
    if serial and all(s in (QUEUE, DONE) for s in stages):
        tokens.append("go")
    for x in "AB":
        n = sum(owns(s, early) for y, s in zip(lanes, stages) if x == y)
        assert n <= 1
        if not n:
            tokens.append("free"+x)
    for x, s in zip(lanes, stages):
        if s == QUEUE:
            tokens.append("q"+x)
        elif 0 <= s < OUT:
            tokens.extend([("a" if s & 1 else "left")+x, ("b" if s & 2 else "right")+x])
        elif s == OUT:
            tokens.append("out"+x)
    return vec(*tokens)


def successors(early, serial, lanes, stages, stopped, late):
    if not stopped:
        yield stages, True, late
    for i, stage in enumerate(stages):
        if stage == QUEUE:
            if stopped or (serial and any(0 <= s < DONE for s in stages)):
                continue
            if any(lanes[j] == lanes[i] and owns(s, early) for j, s in enumerate(stages)):
                continue
            choices = [0]
        elif 0 <= stage < 3:
            choices = [stage | bit for bit in (1, 2) if not stage & bit]
        elif stage in (3, OUT):
            choices = [stage + 1]
        else:
            continue
        for new in choices:
            yield stages[:i] + (new,) + stages[i+1:], stopped, late + int(stopped and new == DONE)


def silent_counterexample(early, lanes, stages):
    """Can the first fresh dispatch succeed as on empty, then stop and lose two?

    Only the old job may make silent moves before this successful admission.
    No publication, busy reply or other new information reaches the caller.
    """
    def moves(state):
        return successors(early, False, lanes, *state)

    def two_after_stop(state):
        return state[2] >= 2 or any(two_after_stop(t) for t in moves(state))

    todo = [(stages, False, 0)]
    while todo:
        for nxt in moves(todo.pop()):
            ss, stopped, _ = nxt
            if stopped or DONE in ss:
                continue
            if ss[-1] == QUEUE:
                todo.append(nxt)
            else:
                stop = (ss, True, 0)
                assert stop in moves(nxt)
                if two_after_stop(stop):
                    return True
    return False


def replay(early, serial):
    """Check all reachable projections, including arbitrary stop positions."""
    rules = net(early, serial)
    basis = hazards(rules)
    starts_checked = 0

    @lru_cache(None)
    def visit(lanes, stages, stopped, late):
        nxt = list(successors(early, serial, lanes, stages, stopped, late))
        # Every non-idle edge strictly increases rank. Every no-stop maximal
        # path must finish, assuming indefinitely enabled progress cannot idle.
        rank = sum(stages) + int(stopped)
        assert all(sum(ss)+int(stop) > rank for ss, stop, _ in nxt)
        if not stopped and not any(not stop for _, stop, _ in nxt):
            assert all(s == DONE for s in stages)
        peak = max([late] + [visit(lanes, *t) for t in nxt])
        mark = project(early, serial, lanes, stages, stopped, late)
        assert any(dominates(mark, m) for m in basis) == (peak >= 2)
        return peak

    table = {}
    routes = ("AA",) if serial else ("A", "B", "AA", "AB", "BB")
    for old, route in product(HIDDEN, routes):
        peaks = set()
        for lanes, stages in starts(old, route):
            mark = project(early, serial, lanes, stages, False, 0)
            peak = visit(lanes, stages, False, 0)
            assert maximum(mark, rules) == peak
            if len(route) == 1:
                assert silent_counterexample(early, lanes, stages) == (peak >= 2)
            starts_checked += 1
            peaks.add(peak)
        assert len(peaks) == 1
        table[old, route] = peaks.pop()
    print("early", early, "serial", serial, "minima", len(basis),
          "starts", starts_checked, "labeled states", visit.cache_info().currsize)
    if not early and not serial:
        # A specific minimal unsafe start: send one job to B with A outstanding.
        witness = vec("open", "aA", "bA", "freeB", "qB")
        assert witness in basis
        # Pointwise maxima combine incompatible slot states and overcharge.
        cell = [project(False, False, lanes, stages, False, 0)
                for old in ("empty", "Awork", "Aout")
                for lanes, stages in starts(old, "AA")]
        assert all(not any(dominates(m, h) for h in basis) for m in cell)
        assert maximum(tuple(map(max, zip(*cell))), rules) == 4
        assert maximum(tuple(map(max, zip(cell[0], cell[-1]))), rules) == 2
    return table


def observations(early):
    eager, serial = replay(early, False), replay(early, True)
    assert all(v == 1 for v in serial.values())
    print("old, peaks for AA AB BB")
    for old in HIDDEN:
        print(old, *(eager[old, route] for route in ("AA", "AB", "BB")))

    def works(cell):
        # The bit is normalized to zero on empty. Outside that cell an old
        # publication is certain, so wait for it and serialize the new pair.
        assert "empty" in cell
        assert all(serial[old, "AA"] == 1 for old in set(HIDDEN)-cell)
        # A policy serving empty must risk a first admission before learning
        # more on a silent run. Check whether such a lane exists.
        safe = [x for x in "AB" if all(eager[old, x] <= 1 for old in cell)]
        if not safe:
            return False
        # Construct a complete policy. With early return, safety of that first
        # choice forces the cell to be empty alone, so start serially at once.
        if early:
            assert cell == {"empty"} and serial["empty", "AA"] == 1
        else:
            assert all(eager[old, safe[0]*2] <= 1 for old in cell)
        return True

    cells = [{"empty"} | {x for x, yes in zip(HIDDEN[1:], bits) if yes}
             for bits in product((False, True), repeat=4)]
    count = sum(works(cell) for cell in cells)
    assert count == (1 if early else 7)
    assert not works(set(HIDDEN)) and works({"empty"})
    # The occupancy bit reads false for a joined report if the slot was freed.
    idle_a = {"empty", "Bwork", "Bout"} | ({"Aout"} if early else set())
    assert works(idle_a) == (not early)
    print("sufficient binary observations", count, "of", len(cells))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    observations(False)
    observations(True)
