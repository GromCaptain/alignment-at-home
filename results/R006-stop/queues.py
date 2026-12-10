"""R006 r1, two queues. Run with python -I queues.py (Python 3.10+).

Original code by Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""

from collections import Counter, deque
from dataclasses import dataclass, replace
from enum import IntEnum


class Phase(IntEnum):
    READY = 0
    WRITTEN = 1  # durable entry, acknowledgement outstanding
    LOST = 2  # retry due
    DONE = 3


# Masks name workers. There is one stable request ID at each sink.
A, B = 1, 2
INITIAL = {"shared": 0, "cached": A | B, "move": A, "copy": A}


@dataclass(frozen=True)
class State:
    rights: int
    transfer: int = 0  # 0 unused, 1 in flight, 2 delivered
    phases: tuple[Phase, Phase] = (Phase.READY, Phase.READY)
    stopped: bool = False
    late: int = 0  # ghost mask, invisible to both workers

    def written(self):
        return sum(bit for bit, p in zip((A, B), self.phases) if p != Phase.READY)

    def stock(self):
        return self.rights.bit_count() + (self.transfer == 1)

    def rank(self):
        return sum(self.phases) + self.transfer + self.stopped


def steps(mode, s):
    if not s.stopped:
        yield "stop", replace(s, stopped=True)
    if mode in ("move", "copy") and s.transfer == 0 and s.rights & A:
        remaining = 0 if mode == "move" else A
        yield "send", replace(s, rights=remaining, transfer=1)
    if s.transfer == 1:
        yield "deliver", replace(s, rights=s.rights | B, transfer=2)
    for i, (name, bit) in enumerate(zip("AB", (A, B))):
        def advance(phase, **changes):
            phases = list(s.phases)
            phases[i] = phase
            return replace(s, phases=tuple(phases), **changes)

        match s.phases[i]:
            case Phase.READY:
                # Online appends need no offline right and leave any right intact.
                if not s.stopped:
                    yield "online-" + name, advance(Phase.WRITTEN)
                if s.rights & bit:
                    late = (s.late | bit) if s.stopped else s.late
                    yield "spend-" + name, advance(
                        Phase.WRITTEN, rights=s.rights ^ bit, late=late
                    )
            case Phase.WRITTEN:
                yield "ack-" + name, advance(Phase.DONE)
                yield "lose-" + name, advance(Phase.LOST)
            case Phase.LOST:
                # The durable ID already exists. Return its outcome without a write.
                yield "retry-" + name, advance(Phase.DONE)


def explore(mode):
    root = State(INITIAL[mode])
    paths = {root: ()}
    todo = deque([root])
    edges = {}
    while todo:
        s = todo.popleft()
        edges[s] = list(steps(mode, s))
        for action, t in edges[s]:
            assert s.rank() < t.rank() <= 9
            assert not s.stopped or t.stopped
            added = t.written() ^ s.written()
            assert s.written() & added == 0 and added.bit_count() <= 1
            expected_late = (s.late | added) if s.stopped else 0
            assert t.late == expected_late
            if mode != "copy":
                assert t.stock() + t.late.bit_count() <= s.stock() + s.late.bit_count()
            if t not in paths:
                paths[t] = paths[s] + (action,)
                todo.append(t)
    return paths, edges


def by_hand(mode, s):
    """Possible newly written ID sets during isolation, by final routing choice."""
    routes = [s.rights | (B if s.transfer == 1 else 0)]
    if mode in ("move", "copy") and s.transfer == 0 and s.rights & A:
        routes.append(B if mode == "move" else A | B)
    return {
        mask for mask in range(4)
        if (mask & s.written()) == 0 and any((mask & route) == mask for route in routes)
    }


def compare_cuts(mode, edges):
    # Reverse rank gives all finite prefix outcomes, including the empty prefix.
    # On the open side compute increments from changes to the durable records.
    # On the stopped side read terminal or intermediate late masks directly.
    outcomes = {}
    histogram = Counter()
    excess = 0
    for s in sorted(edges, key=State.rank, reverse=True):
        if s.stopped:
            outcomes[s] = {s.late}
            for _, t in edges[s]:
                outcomes[s].update(outcomes[t])
            continue
        local = {0}
        non_stop = []
        for action, t in edges[s]:
            if action != "stop":
                non_stop.append(action)
                if not action.startswith("online-"):
                    added = t.written() ^ s.written()
                    local.update(added | mask for mask in outcomes[t])
        if not non_stop:
            assert s.phases == (Phase.DONE, Phase.DONE)
        outcomes[s] = local
        assert local == by_hand(mode, s) == outcomes[replace(s, stopped=True)]
        peak = max(mask.bit_count() for mask in local)
        histogram[peak] += 1
        excess += peak > s.stock()
    return dict(sorted(histogram.items())), excess


def replay(mode, actions):
    s = State(INITIAL[mode])
    for action in actions.split():
        s = dict(steps(mode, s))[action]
    return s


def controls():
    for mode in INITIAL:
        done = replay(mode, "online-A lose-A retry-A online-B ack-B")
        assert done.phases == (Phase.DONE, Phase.DONE) and not done.stopped
        retry = replay(mode, "online-A stop lose-A retry-A")
        assert retry.written() == A and retry.late == 0
    assert replay("move", "send stop deliver spend-B").late == B
    assert replay("copy", "send stop spend-A deliver spend-B").late == (A | B)
    # Same visible final records and replies if the append order vs stop is hidden.
    before = replay("move", "spend-A stop lose-A retry-A")
    after = replay("move", "stop spend-A lose-A retry-A")
    assert before.late == 0 and after == replace(before, late=A)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are enabled")
    controls()
    for mode, expected in {"shared": 0, "cached": 2, "move": 1, "copy": 2}.items():
        paths, edges = explore(mode)
        histogram, excess = compare_cuts(mode, edges)
        peak = max(s.late.bit_count() for s in paths)
        assert peak == max(histogram) == expected
        assert bool(excess) == (mode == "copy")
        print(mode, "states", len(paths), "edges", sum(map(len, edges.values())),
              "cuts by peak", histogram, "above stock", excess)
        for k in range(1, peak + 1):
            path = next(p for s, p in paths.items() if s.late.bit_count() == k)
            print("  shortest to", k, "late:", *path)


if __name__ == "__main__":
    main()
