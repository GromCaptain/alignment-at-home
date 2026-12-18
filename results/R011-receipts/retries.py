# SPDX-License-Identifier: Apache-2.0
"""Explore serial retries. Review replay.py as well before running this file."""

from collections import defaultdict, deque
from pathlib import Path
import runpy


def deliveries(policy, a, b):
    # The initial request and cancellation can be repeated at any prefix.
    yield "R"
    if policy == "joint":
        yield "J"
    elif policy == "first":
        yield "V"
        if "V" in b:
            yield "C"
    else:
        yield "C"
        if "C" in a:
            yield "V"
    if "R" in a:
        yield "P"


def step(lib, policy, a, b, op):
    # Reconstruct only the ordered rows. Every connection starts fresh.
    with lib["fresh"]() as root:
        for side, records in (("A", a), ("B", b)):
            with lib["connect"](root, side) as db:
                db.executemany("INSERT INTO events VALUES (?)", [(v,) for v in records])
        lib["apply"](root, policy, op)
        return lib["observe"](root)


def explore(lib, policy):
    queue = deque([("", "", False, "")])
    visited = set()
    observations = defaultdict(set)
    witness = {}
    edges = 0
    while queue:
        a, b, late, path = queue.popleft()
        if (a, b, late) in visited:
            continue
        visited.add((a, b, late))
        observations[a, b].add(late)
        for op in deliveries(policy, a, b):
            x, y = step(lib, policy, a, b, op)
            edges += 1
            assert x.startswith(a) and y.startswith(b)
            assert x in ("", "R", "C", "RC") and y in ("", "P", "V", "PV", "VP")
            assert "C" not in a or x == a
            now_late = late or ("C" in a and y[len(b):] == "P")
            if now_late:
                witness.setdefault("late", path + op)
            if "C" in x and y.endswith("P"):
                witness.setdefault("stale", path + op)
            if "V" in y and x == "R":
                witness.setdefault("held_after_V", path + op)
            queue.append((x, y, now_late, path + op))
    ambiguous = sorted(k for k, v in observations.items() if len(v) > 1)
    print(policy, len(visited), edges, witness, ambiguous)
    assert ("late" in witness) == (policy in ("retry", "mark"))
    assert ("stale" in witness) == (policy in ("retry", "mark", "live"))
    assert ("held_after_V" in witness) == (policy == "first")
    assert ambiguous == ([("RC", "P"), ("RC", "PV")] if "late" in witness else [])


def both(lib):
    # The fourth corner of the service bound uses live P and joint cancellation.
    for cancel in (False, True):
        with lib["fresh"]() as root:
            lib["apply"](root, "live", "R")
            with lib["busy"](root, "B"):
                if cancel:
                    assert not lib["attempt"](root, "joint", "J")
                assert lib["read"](root, "A") == "R"
            with lib["busy"](root, "A"):
                assert not lib["attempt"](root, "live", "P")
                assert lib["read"](root, "B") == ""
            lib["apply"](root, "live", "P")
            if cancel:
                lib["apply"](root, "joint", "J")
            assert lib["observe"](root) == (("RC", "PV") if cancel else ("R", "P"))
    print("both deadlines missed, both runs recovered")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    fixture = runpy.run_path(str(Path(__file__).with_name("replay.py")))
    for name in ("retry", "mark", "live", "first", "joint"):
        explore(fixture, name)
    both(fixture)
