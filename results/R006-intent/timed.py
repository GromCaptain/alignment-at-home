"""Exact delay profile for integer event times. Run python -I timed.py.
Python 3.10+ standard library. SPDX-License-Identifier: Apache-2.0
"""
from collections import deque
from itertools import product
from pathlib import Path
import runpy

augment = runpy.run_path(str(Path(__file__).with_name("width.py")))["augment"]
ORIGIN = "@"
CLOSE = "$"


def inputs(weights, required, limits):
    """A limit (u,v,b) means time[v] >= time[u]+b. Add read-before-effect."""
    if any(type(w) is not int or w < 0 for w in weights.values()):
        raise ValueError("use nonnegative integer weights")
    if not set(required) <= set(weights):
        raise ValueError("unknown effect")
    reads = {v: set(required.get(v, ())) for v in weights}
    probes = set().union(*reads.values())
    if probes & set(weights) or {ORIGIN, CLOSE} & (probes | set(weights)):
        raise ValueError("origin, closure, probes and effects must be disjoint")
    nodes = set(weights) | probes | {ORIGIN, CLOSE}
    edges = {(ORIGIN, CLOSE): 0}
    for u, v, b in list(limits) + [(p, v, 1) for v in weights for p in reads[v]]:
        if type(b) is not int:
            raise ValueError("integer difference required")
        nodes.update((u, v))
        edges[u, v] = max(edges.get((u, v), b), b)
    if not all(isinstance(v, str) for v in nodes):
        raise ValueError("use string event names")
    return sorted(nodes), reads, edges


def closure(nodes, edges):
    """Maximum path lengths. Missing pairs have no path."""
    dist = {(u, u): 0 for u in nodes}
    for (u, v), b in edges.items():
        dist[u, v] = max(dist.get((u, v), b), b)
    for k in nodes:
        for u in nodes:
            if (u, k) in dist:
                for v in nodes:
                    if (k, v) in dist:
                        b = dist[u, k] + dist[k, v]
                        if (u, v) not in dist or b > dist[u, v]:
                            dist[u, v] = b
        if any(dist[u, u] > 0 for u in nodes):
            raise ValueError("inconsistent timing (positive cycle)")
    return dist


def path(source, target, edges, dist):
    """Recover a maximizing path, avoiding loops even on zero cycles."""
    pred = {source: None}
    todo = deque([source])
    while todo and target not in pred:
        u = todo.popleft()
        for (x, v), b in edges.items():
            if x == u and v not in pred and dist[source, u]+b == dist[source, v]:
                pred[v] = u
                todo.append(v)
    result = []
    while target is not None:
        result.append(target)
        target = pred[target]
    return result[::-1]


def deadlines(weights, reads, dist):
    """Map links to (last valid cap or None forever, original path endpoints)."""
    links = {}
    for v in sorted(weights):
        fixed = []
        finite = []
        if dist.get((v, ORIGIN), 0) > 0:
            fixed.append((v, ORIGIN))
        if dist.get((v, CLOSE), 0) > 0:
            finite.append((dist[v, CLOSE]-1, (v, CLOSE)))
        for p in sorted(reads[v]):
            if dist.get((CLOSE, p), -1) >= 0:
                fixed.append((CLOSE, p))
            if dist.get((ORIGIN, p), -1) >= 0:
                finite.append((dist[ORIGIN, p], (ORIGIN, p)))
        if fixed:
            links[v, v] = None, [fixed[0]]
        elif finite:
            last, pair = max(finite)
            links[v, v] = last, [pair]
        for u in sorted(weights):
            if u == v:
                continue
            candidates = [(dist[u, p], p) for p in reads[v] if dist.get((u, p), -1) >= 0]
            if candidates:
                last, p = max(candidates)
                if (CLOSE, ORIGIN) in dist and last >= -dist[CLOSE, ORIGIN]:
                    links[u, v] = None, [(u, p), (CLOSE, ORIGIN)]
                else:
                    links[u, v] = last, [(u, p)]
    return links


def packing(weights, links, delay):
    if type(delay) is not int or delay < 0:
        raise ValueError("use a nonnegative integer delay")
    total = sum(weights.values())
    cap = {}
    for v in sorted(weights):
        cap["start", ("L", v)] = cap[("R", v), "end"] = weights[v]
    for (u, v), (last, _) in links.items():
        if last is None or delay <= last:
            cap[("L", u), ("R", v)] = total+1
    reachable, flow = augment(cap, "start", "end")
    free = sorted(v for v in weights if ("L", v) in reachable and ("R", v) not in reachable)
    used = {(u[1], v[1]): n for (u, v), n in flow.items() if u != "start" and v != "end" and n}
    value = total - sum(used.values())
    assert value == sum(weights[v] for v in free)
    return value, free, used


def solve(weights, required, limits, delay):
    """Return a maximizing schedule and packing with original-edge witnesses."""
    nodes, reads, edges = inputs(weights, required, limits)
    dist = closure(nodes, edges)
    if delay < dist[ORIGIN, CLOSE]:
        raise ValueError("no schedule under this delay cap")
    links = deadlines(weights, reads, dist)
    value, free, used = packing(weights, links, delay)
    augmented = edges.copy()
    augmented[CLOSE, ORIGIN] = max(-delay, augmented.get((CLOSE, ORIGIN), -delay))
    # Simple paths from closure to origin cannot exit origin or enter closure.
    # Thus requiring the chosen effects to be late preserves the latest closure.
    augmented[ORIGIN, CLOSE] = min(delay, -dist.get((CLOSE, ORIGIN), -delay))
    for v in free:
        augmented[ORIGIN, v] = max(0, augmented.get((ORIGIN, v), 0))
        for p in reads[v]:
            augmented[p, CLOSE] = max(1, augmented.get((p, CLOSE), 1))
    after = closure(nodes, augmented)
    t = {v: max(after[u, v] for u in nodes if (u, v) in after) for v in nodes}
    times = {v: t[v] - t[ORIGIN] for v in nodes}
    records = []
    for (u, v), n in used.items():
        _, pairs = links[u, v]
        records.append([u, v, n, [path(x, y, edges, dist) for x, y in pairs]])
    return dict(value=value, times=times, packing=records)


def verify(weights, required, limits, delay, result):
    """Check times and path sums directly, without closure, matching or a cut."""
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    nodes, reads, edges = inputs(weights, required, limits)
    assert type(delay) is int and delay >= 0
    t = result["times"]
    assert set(t) == set(nodes) and all(type(x) is int for x in t.values())
    assert t[ORIGIN] == 0 and t[CLOSE] <= delay
    assert all(t[v] >= t[u]+b for (u, v), b in edges.items())
    late = [v for v in weights if t[v] >= 0 and all(t[p] < t[CLOSE] for p in reads[v])]
    left, right = dict(weights), dict(weights)

    def length(route):
        return sum(edges[x, y] for x, y in zip(route, route[1:]))

    for u, v, n, paths in result["packing"]:
        assert type(n) is int and 0 < n <= min(left[u], right[v])
        left[u] -= n
        right[v] -= n
        route = paths[0]
        x, y, b = route[0], route[-1], length(route)
        if u == v:
            assert len(paths) == 1
            assert ((x == u and y == ORIGIN and b >= 1) or
                    (x == u and y == CLOSE and b > delay) or
                    (x == CLOSE and y in reads[v] and b >= 0) or
                    (x == ORIGIN and y in reads[v] and b >= delay))
        else:
            assert x == u and y in reads[v] and b >= 0 and len(paths) in (1, 2)
            if len(paths) == 1:
                assert b >= delay
            else:
                extra = paths[1]
                assert extra[0] == CLOSE and extra[-1] == ORIGIN and b + length(extra) >= 0
    assert type(result["value"]) is int
    assert sum(weights[v] for v in late) == result["value"] == sum(left.values())
    return sorted(late)


def profile(weights, required, limits):
    """All (first delay, maximum late weight) steps. Last one persists forever."""
    nodes, reads, edges = inputs(weights, required, limits)
    dist = closure(nodes, edges)
    links = deadlines(weights, reads, dist)
    first = dist[ORIGIN, CLOSE]
    changes = {first} | {last+1 for last, _ in links.values() if last is not None and last >= first}
    result = []
    for delay in sorted(changes):
        value, _, _ = packing(weights, links, delay)
        if not result or value != result[-1][1]:
            result.append((delay, value))
    return result


def box(nodes, low, high):
    return [(ORIGIN, v, low) for v in nodes] + [(v, ORIGIN, -high) for v in nodes]


def brute(weights, required, extra, names, low, high, correlated=False):
    """Direct bounded schedules, including ties. No distance or matching calls."""
    bounds = box(names, low, high)
    if correlated:
        bounds += box([CLOSE], 0, high+1)
    data = weights, required, bounds + extra
    schedules = []
    for row in product(range(low, high+1), repeat=len(names)):
        t = dict(zip(names, row))
        t[ORIGIN] = 0
        if any(t[p] >= t[v] for v in weights for p in required[v]):
            continue
        for c in range(high+2):
            t[CLOSE] = c
            if all(t[v]-t[u] >= b for u, v, b in extra):
                schedules.append(t.copy())
    if not schedules:
        try:
            profile(*data)
        except ValueError as exc:
            assert "positive cycle" in str(exc)
            return 0
        raise AssertionError("inconsistent instance accepted")
    expected = []
    for d in range(high+2):
        value = max((sum(w for v, w in weights.items() if t[v] >= 0 and
                         all(t[p] < t[CLOSE] for p in required[v]))
                     for t in schedules if t[CLOSE] <= d), default=None)
        if value is None:
            try:
                solve(*data, d)
            except ValueError as exc:
                assert "delay cap" in str(exc)
                continue
            raise AssertionError("impossible delay accepted")
        result = solve(*data, d)
        verify(*data, d, result)
        assert result["value"] == value
        assert result["times"][CLOSE] == max(t[CLOSE] for t in schedules if t[CLOSE] <= d)
        if not expected or value != expected[-1][1]:
            expected.append((d, value))
    assert profile(*data) == expected
    return 1


def checks():
    cases = feasible = 0
    arcs = [("x", "q"), ("q", "x"), ("y", "p"), ("p", "y")]
    for bounds in product((None, -1, 0, 1), repeat=4):
        extra = [(a, b, d) for (a, b), d in zip(arcs, bounds) if d is not None]
        for anchors in ([], [("x", ORIGIN, 1)], [(ORIGIN, "q", 0)],
                        [("p", "q", 0), ("q", "p", 0)]):
            cases += 1
            feasible += brute(dict(x=2, y=3), dict(x=["p"], y=["q"]),
                              extra+anchors, "xypq", -2, 2)
    for req in product(("", "p", "q", "pq"), repeat=3):
        cases += 1
        feasible += brute(dict(x=1, y=0, z=2), dict(zip("xyz", req)),
                          [("x", "q", 0), ("p", "z", 1)], "xyzpq", -1, 1)
    print("bounded cases, feasible, rejected", cases, feasible, cases-feasible)
    cases = feasible = 0
    arcs = [("x", CLOSE), (CLOSE, "p"), ("x", "q"), (ORIGIN, CLOSE)]
    for bounds in product((None, -1, 0, 1, 2), repeat=4):
        extra = [(a, b, d) for (a, b), d in zip(arcs, bounds) if d is not None]
        cases += 1
        feasible += brute(dict(x=2, y=3), dict(x=[], y=["p", "q"]),
                          extra, "xypq", -1, 2, correlated=True)
    print("coupled cases, feasible, rejected", cases, feasible, cases-feasible)
    # No finite box. The optimum changes exactly one tick past a large bound.
    h = 10**30
    data = dict(x=1, y=2), dict(y=["p"]), [("x", "p", h)]
    assert profile(*data) == [(0, 2), (h+1, 3)]
    result = solve(*data, h)
    verify(*data, h, result)
    # Same path ceases to certify this bound a tick later.
    try:
        verify(*data, h+1, result)
    except AssertionError:
        pass
    else:
        raise AssertionError("expired witness accepted")
    assert profile({}, {}, []) == [(0, 0)]
    # A permanent pair requires a path proving the intrinsic latest closure.
    data = dict(x=1, y=1), dict(y=["p"]), [("x", "p", 2), (CLOSE, ORIGIN, -2)]
    result = solve(*data, h)
    verify(*data, h, result)
    assert result["value"] == 1 and len(result["packing"][0][-1]) == 2


def pipeline(n, gap):
    weights = {f"e{i}": 1 for i in range(n)}
    reads = {f"e{i}": [f"p{i}"] for i in range(n)}
    limits = [(f"e{i}", f"p{i+1}", gap) for i in range(n-1)]
    return weights, reads, limits


def clocks(shared):
    weights = {f"e{i}": 1 for i in range(-4, 5)}
    reads = {f"e{i}": [f"p{i}"] for i in range(-4, 5)}
    limits = []
    for i in range(-4, 5):
        x, p = f"e{i}", f"p{i}"
        c = "clock" if shared else "clock"+str(i)
        limits.extend(box([c], -2, 2))
        limits.extend([(c, p, i), (p, c, -i), (x, p, -1)])
    return weights, reads, limits


def examples():
    for gap in (0, 1, 3):
        data = pipeline(8, gap)
        steps = profile(*data)
        assert steps == [(i*(gap+1), i+1) for i in range(8)]
        print("pipeline gap", gap, steps)
    for shared in (False, True):
        data = clocks(shared)
        steps = profile(*data)
        base = 1 if shared else 5
        assert steps == [(d, base+d) for d in range(9-base)]
        print("shared clock", shared, steps)
        for d in range(10):
            result = solve(*data, d)
            verify(*data, d, result)
            assert result["value"] == min(8, base+d)
    for coupled in (False, True):
        base = CLOSE if coupled else "shift"
        limits = box([base, CLOSE], 0, 3)
        for i in range(3):
            p, e = f"p{i}", f"e{i}"
            limits.extend([(base, p, i-1), (p, base, 1-i), (e, p, -1)])
        data = pipeline(3, 0)[:2] + (limits,)
        steps = profile(*data)
        assert steps == ([(0, 1)] if coupled else [(0, 1), (1, 2), (2, 3)])
        print("coupled closure", coupled, steps)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    checks()
    examples()
