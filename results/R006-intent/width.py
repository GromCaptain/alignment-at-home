"""Exact late-effect bound for a finite precedence graph. Python 3.10+.
SPDX-License-Identifier: Apache-2.0
"""
from collections import defaultdict, deque
import json
import sys


def order(weights, before, probes, past, future):
    probes, past, future = map(set, (probes, past, future))
    if probes.intersection(weights):
        raise ValueError("use distinct events for a probe and a later effect")
    if any(type(w) is not int or w < 0 for w in weights.values()):
        raise ValueError("weights must be nonnegative integers")
    nodes = set(weights) | probes | past | future
    parents, children = defaultdict(set), defaultdict(set)
    for a, b in before:
        nodes.update((a, b))
        parents[b].add(a)
        children[a].add(b)
    if any(not isinstance(v, str) for v in nodes):
        raise ValueError("use string event names")
    ready = deque(sorted(v for v in nodes if not parents[v]))
    down = {}
    needed = {v: len(parents[v]) for v in nodes}
    while ready:
        v = ready.popleft()
        down[v] = {v}.union(*(down[u] for u in parents[v]))
        for w in sorted(children[v]):
            needed[w] -= 1
            if needed[w] == 0:
                ready.append(w)
    if len(down) != len(nodes):
        raise ValueError("cycle")
    known = set().union(*(down[v] for v in past))
    if known & future:
        raise ValueError("inconsistent cut facts")
    required = {v: set().union(*(down[p] for p in probes & down[v])) for v in weights}
    live = sorted(v for v in weights if v not in known and not required[v] & future)
    return down, known, required, live


def augment(capacity, source, sink):
    # Edmonds-Karp. Capacities encode weights directly, even large ones.
    residual = defaultdict(dict)
    for (a, b), c in capacity.items():
        residual[a][b] = c
        residual[b][a] = 0
    while True:
        parent = {source: None}
        todo = deque([source])
        while todo and sink not in parent:
            a = todo.popleft()
            for b, c in residual[a].items():
                if c and b not in parent:
                    parent[b] = a
                    todo.append(b)
        if sink not in parent:
            return set(parent), {(a, b): c-residual[a][b] for (a, b), c in capacity.items()}
        path = []
        b = sink
        while b != source:
            path.append((parent[b], b))
            b = parent[b]
        add = min(residual[a][b] for a, b in path)
        for a, b in path:
            residual[a][b] -= add
            residual[b][a] += add


def solve(weights, before, probes, past=(), future=()):
    down, known, required, live = order(weights, before, probes, past, future)
    total = sum(weights[v] for v in live)
    cap = {}
    for v in live:
        cap["start", ("L", v)] = cap[("R", v), "end"] = weights[v]
        for u in sorted(required[v].intersection(live)):
            cap[("L", u), ("R", v)] = total+1
    reachable, flow = augment(cap, "start", "end")
    chosen = [v for v in live if ("L", v) in reachable and ("R", v) not in reachable]
    links = [[a[1], b[1], w] for (a, b), w in flow.items()
             if a != "start" and b != "end" and w]
    cut = known.union(*(required[v] for v in chosen))
    value = sum(weights[v] for v in chosen)
    assert total - sum(w for _, _, w in links) == value
    return dict(value=value, antichain=chosen, early=sorted(cut), links=links)


def verify(result, weights, before, probes, past=(), future=()):
    """Check lower witness and upper packing without running max flow."""
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    future = set(future)
    down, known, required, live = order(weights, before, probes, past, future)
    cut = set(result["early"])
    assert known <= cut <= down.keys() and not cut & future
    assert all(down[v] <= cut for v in cut)
    late = {v for v in weights if v not in cut and required[v] <= cut}
    assert set(result["antichain"]) <= late
    value = result["value"]
    assert type(value) is int and value == sum(weights[v] for v in set(result["antichain"]))
    assert value == sum(weights[v] for v in late)
    used_left, used_right = defaultdict(int), defaultdict(int)
    for u, v, w in result["links"]:
        assert u in live and v in live and u in required[v]
        assert type(w) is int and w > 0
        used_left[u] += w
        used_right[v] += w
    assert all(max(used_left[v], used_right[v]) <= weights[v] for v in live)
    assert value == sum(weights[v] for v in live) - sum(used_left.values())


if __name__ == "__main__":
    if len(sys.argv) > 1:
        raise SystemExit("Pass one JSON object on standard input")
    data = json.load(sys.stdin)
    if "result" in data:
        verify(data.pop("result"), **data)
        print("certificate accepted")
    else:
        answer = solve(**data)
        verify(answer, **data)
        print(json.dumps(answer, indent=2))
