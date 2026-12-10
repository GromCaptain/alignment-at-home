"""Direct schedule oracle and certificate tests. Python 3.10+.
SPDX-License-Identifier: Apache-2.0
"""
from itertools import combinations, permutations
from pathlib import Path
import runpy

api = runpy.run_path(str(Path(__file__).with_name("width.py")))
solve, verify = api["solve"], api["verify"]


def schedules(names, edges, weights, probes):
    # Generate every valid open order. Insert closure in every gap. A failed
    # probe cancels its descendants. No transitive closure or flow in this oracle.
    best = {}
    for seq in permutations(names):
        if any(seq.index(a) >= seq.index(b) for a, b in edges):
            continue
        for gap in range(len(seq)+1):
            early = frozenset(seq[:gap])
            blocked = set()
            late = 0
            for v in seq[gap:]:
                if v in probes or any(b == v and a in blocked for a, b in edges):
                    blocked.add(v)
                else:
                    late += weights.get(v, 0)
            best[early] = max(best.get(early, 0), late)
    return best


def exhaustive():
    names = "abcde"
    pairs = list(combinations(names, 2))
    tested = 0
    for bits in range(1 << len(pairs)):
        edges = [e for j, e in enumerate(pairs) if bits >> j & 1]
        for mask in range(1 << len(names)):
            probes = {v for j, v in enumerate(names) if mask >> j & 1}
            weights = {v: (j+bits) % 4 for j, v in enumerate(names) if v not in probes}
            oracle = schedules(names, edges, weights, probes)
            for past, future in [("", ""), ("a", "e"), ("e", "b")]:
                values = [v for cut, v in oracle.items() if set(past) <= cut and not cut & set(future)]
                inputs = weights, edges, probes, past, future
                try:
                    result = solve(*inputs)
                except ValueError:
                    assert not values
                else:
                    assert result["value"] == max(values)
                    verify(result, *inputs)
                tested += 1
    print("five-event comparisons", tested)


def controls():
    for args in [({}, [("x", "x")], []), ({"x": -1}, [], []), ({"x": 1}, [], ["x"])]:
        try:
            solve(*args)
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")
    assert solve({}, [], [])["value"] == 0
    args = ({"a": 5, "b": 2, "c": 4}, [("a", "check"), ("check", "b"), ("check", "c")], ["check"])
    answer = solve(*args)
    verify(answer, *args)
    assert answer["value"] == 6 and set(answer["antichain"]) == {"b", "c"}
    for change in (dict(value=5), dict(early=[]), dict(links=[]),
                   dict(links=[["a", "b", 5]]), dict(antichain=["a", "b"])):
        try:
            verify(answer | change, *args)
        except AssertionError:
            continue
        raise AssertionError("bad certificate accepted")
    # Fixed job order with one fresh sample per job versus a shared old sample.
    edges = [("a", "b"), ("b", "c")]
    assert solve(args[0], edges, [])["value"] == 11
    edges += [("a", "p"), ("p", "b"), ("b", "q"), ("q", "c")]
    assert solve(args[0], edges, ["p", "q"])["value"] == 5
    # Exercise many slots without expanding large integer weights.
    weights, edges, probes = {}, [], []
    for lane in range(24):
        prev = "start"
        for i in range(20):
            p, e = f"p{lane}-{i}", f"e{lane}-{i}"
            weights[e] = 10**12+lane+i
            probes.append(p)
            edges.extend([(prev, p), (p, e)])
            prev = e
    large = solve(weights, edges, probes)
    verify(large, weights, edges, probes)
    assert large["value"] == sum(10**12+lane+19 for lane in range(24))
    print("large example", len(weights), "effects, maximum", large["value"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    controls()
    exhaustive()
