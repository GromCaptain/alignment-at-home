"""Independent bounded population replay and certificate controls.
Python 3.10+ standard library. SPDX-License-Identifier: Apache-2.0
"""
from collections import deque
from copy import deepcopy
from itertools import combinations_with_replacement, product
from pathlib import Path
from random import Random
import runpy

api = runpy.run_path(str(Path(__file__).with_name("branching.py")))


def clipped(initial, before, after, cap):
    # Direct global switch. Retain at most cap useful occurrences altogether.
    def keep(xs):
        xs = sorted(xs)
        if len(xs) <= cap:
            return [tuple(xs)]
        # Drop arbitrary surplus. Only a small-instance oracle.
        from itertools import combinations
        return set(combinations(xs, cap))

    moves = [[(x, 0, ys) for x, ys in before], after]
    todo = deque((0, xs, 0) for xs in keep(initial))
    best = {}
    while todo:
        phase, xs, score = todo.popleft()
        if score >= cap:
            return cap
        if best.get((phase, xs), -1) >= score:
            continue
        best[phase, xs] = score
        if not phase:
            todo.append((1, xs, 0))
        for x, reward, children in moves[phase]:
            if x in xs:
                left = list(xs)
                left.remove(x)
                for nxt in keep(left + list(children)):
                    todo.append((phase, nxt, score+reward))
    return max(best.values())


def checked(*args):
    result = api["solve"](*args)
    api["verify"](result, *args)
    return result


def compare(args, cap):
    value = checked(*args)["value"]
    assert clipped(*args, cap) == (cap if value is None else min(cap, value)), args


def tests():
    outputs = ["", "a", "b", "aa", "ab", "bb"]
    count = 0
    for u, v, x, y, i, j in product(outputs, outputs, outputs, outputs, range(2), range(2)):
        compare((["a"], [("a", u), ("b", v)], [("a", i, x), ("b", j, y)]), 3)
        count += 1
    print("two types", count)
    rng = Random(606)
    words = ["".join(t) for k in range(4) for t in combinations_with_replacement("abc", k)]
    for _ in range(500):
        args = (list(rng.choice(words)),
                [(rng.choice("abc"), rng.choice(words)) for _ in range(5)],
                [(rng.choice("abc"), rng.randrange(3), rng.choice(words)) for _ in range(5)])
        compare(args, 4)
    print("three types", 500)

    # Reachable cycles with and without profitable side branches.
    benign = (["A"], [("A", "AZ"), ("Z", "ZZ")], [("A", 4, ""), ("Z", 0, "Z"),
                                                      ("unused", 1, ["unused"])])
    finite = checked(*benign)
    assert finite["value"] == 4
    growing = (benign[0], benign[1], benign[2]+[("Z", 1, "")])
    infinite = checked(*growing)
    assert infinite["value"] is None
    assert checked(["A"], [], [("A", 1, "A")])["value"] is None
    assert checked([], [], [])["value"] == 0

    def reject(args, obj):
        try:
            api["verify"](obj, *args)
        except (AssertionError, KeyError, IndexError):
            return
        raise AssertionError("corrupt certificate accepted")

    bad = deepcopy(finite)
    bad["upper"]["closed/A"] = 3
    reject(benign, bad)
    reject(benign, finite | dict(forest=[-1]))
    reject(growing, infinite | dict(loop=[]))
    reject(growing, infinite | dict(loop=[[0, -1]]))
    # A well-typed reachable cycle of gain zero, and an unreachable positive one.
    reject(benign, dict(value=None, dag=[[3, [-1]]], loop=[[0, 0]]))
    reject(benign, dict(value=None, dag=[[4, [-1]]], loop=[[0, 0]]))
    reject(benign, dict(value=None, dag=[[3, [0]]], loop=[[0, 0]]))
    print("cycle and certificate controls passed")

    depth = 200
    before = [(str(i), [str(i+1)]*2) for i in range(depth)]
    result = checked(["0"], before, [(str(depth), 1, [])])
    assert result["value"] == 2**depth
    print("binary expansion", depth, "value", result["value"], "DAG nodes", len(result["dag"]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    tests()
