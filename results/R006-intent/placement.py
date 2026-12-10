"""Probe placement. Run with python -I placement.py next to trusted width.py.
Python 3.10+ standard library. SPDX-License-Identifier: Apache-2.0
"""
from functools import cache
from itertools import combinations, product
from random import Random

from pathlib import Path
import runpy

api = runpy.run_path(str(Path(__file__).with_name("width.py")))
order, solve, verify = api["order"], api["solve"], api["verify"]


def check(weights, costs, budget):
    if type(budget) is not int or budget < 0:
        raise ValueError("nonnegative integer late budget required")
    if any(type(w) is not int or w < 0 for w in weights.values()):
        raise ValueError("nonnegative integer weights required")
    if any(type(c) is not int or c <= 0 for c in costs.values()):
        raise ValueError("positive integer probe costs required")
    if set(weights) & set(costs) or not all(isinstance(v, str) for v in {*weights, *costs}):
        raise ValueError("use disjoint string names for effects and candidate probes")


def sides(weights, before, costs):
    down, _, _, _ = order(weights, before, costs, (), ())
    return {p: (set(weights) & down[p], {v for v in weights if p in down[v]})
            for p in costs}


def price(costs, selected):
    return sum(costs[p] for p in selected), tuple(sorted(selected))


def cover(weights, costs, budget, pairs, witnesses):
    """Optimize over just these necessary constraints. None certifies impossibility."""
    constraints = set()
    for witness in witnesses:
        a = set(witness)
        if sum(weights[v] for v in a) <= budget:
            raise ValueError("witness too light")
        hit = frozenset(p for p, (left, right) in pairs.items() if a & left and a & right)
        if not hit:
            return None
        constraints.add(hit)

    @cache
    def search(remaining):
        if not remaining:
            return 0, ()
        first = min(remaining, key=lambda x: (len(x), sorted(x)))
        return min(price(costs, (p,) + search(frozenset(h for h in remaining if p not in h))[1])
                   for p in first)

    optimum = search(frozenset(constraints))
    search.cache_clear()
    return optimum


def plan(weights, before, costs, budget):
    """Arbitrary DAG, exact. Return ((cost, names) or None, lower-bound witnesses)."""
    check(weights, costs, budget)
    before = tuple(before)
    pairs = sides(weights, before, costs)
    witnesses = []
    while True:
        answer = cover(weights, costs, budget, pairs, witnesses)
        if answer is None:
            return None, witnesses
        result = solve(weights, before, answer[1])
        verify(result, weights, before, answer[1])
        if result["value"] <= budget:
            return answer, witnesses
        # A smaller violating subset gives a stronger constraint.
        a = set(result["antichain"])
        total = result["value"]
        for v in sorted(a, key=lambda v: (weights[v], v)):
            if total - weights[v] > budget:
                total -= weights[v]
                a.remove(v)
        witnesses.append(tuple(sorted(a)))


def sweep(weights, before, costs, budget):
    """Exact for any DAG, practical only for small K. Each slot names the
    last effect or the probe chosen for its next transition. Zero means unused.
    Internally use numeric indices so even an empty event name is legal.
    """
    check(weights, costs, budget)
    down, _, _, _ = order(weights, before, costs, (), ())
    if sum(weights.values()) <= budget:
        return 0, ()
    if max(weights.values()) > budget:
        return None
    events = sorted(set(weights) | set(costs), key=lambda v: (len(down[v]), v))
    table = {(0,)*budget: (0, ())}
    for pos, v in enumerate(events, 1):
        probe = v in costs
        # Skipping a probe is always possible. Every effect must be assigned.
        new = table.copy() if probe else {}
        for slots, (cost, taken) in table.items():
            eligible = []
            for i, index in enumerate(slots):
                if not index:
                    if not probe:
                        eligible.append(i)
                else:
                    old = events[index-1]
                    if old in down[v] and (old in weights) == probe:
                        eligible.append(i)
            sizes = range(1, len(eligible)+1) if probe else (weights[v],)
            value = (cost+costs[v], tuple(sorted(taken+(v,)))) if probe else (cost, taken)
            for size in sizes:
                for indices in combinations(eligible, size):
                    target = list(slots)
                    for i in indices:
                        target[i] = pos
                    key = tuple(sorted(target))
                    if key not in new or value < new[key]:
                        new[key] = value
        table = new
    return min(table.values(), default=None)


def series_parallel(weights, costs, budget, expr):
    """Exact for a supplied expression of distinct leaves and S/P binary joins.

    Return (cost, names), or None. Unmarked string leaves are neutral events.
    """
    check(weights, costs, budget)
    seen = set()

    def visit(node, boundary):
        if isinstance(node, str):
            if node in seen:
                raise ValueError("repeated leaf")
            seen.add(node)
            w = weights.get(node, 0)
            result = {(False, w, w, w): (0, ())} if w <= budget else {}
            if node in costs:
                result[True, 0, 0, 0] = (costs[node], (node,))
            return result
        op, left, right = node
        if op not in ("S", "P"):
            raise ValueError("expected S or P")
        # If all ancestors are parallel, they will use only this peak.
        need = boundary or op == "S"
        a, b = visit(left, need), visit(right, need)
        result = {}
        for (h, peak, front, back), (c, x) in a.items():
            for (g, other, start, end), (d, y) in b.items():
                if op == "P":
                    key = h or g, peak+other, front+start, back+end
                else:
                    key = (h or g, max(peak, other, back+start),
                           front if h else front+start, end if g else back+end)
                if key[1] <= budget:
                    if not boundary:
                        key = False, key[1], 0, 0
                    candidate = c+d, tuple(sorted(x+y))
                    if key not in result or candidate < result[key]:
                        result[key] = candidate
        return result

    table = visit(expr, False)
    if not (set(weights) | set(costs)) <= seen:
        raise ValueError("missing leaf")
    return min(table.values(), default=None)


def charged(weights, before, costs, budget):
    """Pay per unit of matching. Return (placement, charge, factor), or None.

    Simple successive shortest paths. May need one augmentation per unit.
    """
    check(weights, costs, budget)
    pairs = sides(weights, before, costs)
    demand = sum(weights.values()) - budget
    if demand <= 0:
        return (0, ()), 0, 1
    # No parallel or antiparallel original arcs. Reverse arcs cancel prior flow.
    cap, cost = {}, {}

    def arc(u, v, size, toll=0):
        cap[u, v], cap[v, u] = size, 0
        cost[u, v], cost[v, u] = toll, -toll

    for v, w in weights.items():
        arc("source", ("L", v), w)
        arc(("R", v), "sink", w)
    factor = 1
    for p, (left, right) in pairs.items():
        bound = min(demand, budget, sum(weights[v] for v in left), sum(weights[v] for v in right))
        factor = max(factor, bound)
        arc(("in", p), ("out", p), bound, costs[p])
        for v in sorted(left):
            arc(("L", v), ("in", p), bound)
        for v in sorted(right):
            arc(("out", p), ("R", v), bound)

    while demand:
        dist, pred = {"source": 0}, {}
        for _ in range(2 + 2*len(weights) + 2*len(costs)):
            changed = False
            for (u, v), available in cap.items():
                if available and u in dist:
                    d = dist[u] + cost[u, v]
                    if v not in dist or d < dist[v]:
                        dist[v], pred[v], changed = d, u, True
            if not changed:
                break
        else:
            raise AssertionError("negative residual cycle")
        if "sink" not in pred:
            return None
        path, v = [], "sink"
        while v != "source":
            path.append((pred[v], v))
            v = pred[v]
        amount = min([demand] + [cap[u, v] for u, v in path])
        for u, v in path:
            cap[u, v] -= amount
            cap[v, u] += amount
        demand -= amount

    load = {p: cap[("out", p), ("in", p)] for p in costs}
    chosen = price(costs, [p for p in costs if load[p]])
    return chosen, sum(costs[p]*load[p] for p in costs), factor


def graph(expr):
    """Expand a supplied expression for comparison with the unrestricted solvers."""
    if isinstance(expr, str):
        return {expr}, []
    op, x, y = expr
    a, left = graph(x)
    b, right = graph(y)
    cross = sorted(product(a, b)) if op == "S" else []
    return a | b, left + right + cross


def subsets(items):
    items = list(items)
    for mask in range(1 << len(items)):
        yield {v for i, v in enumerate(items) if mask >> i & 1}


def direct(nodes, weights, before, costs):
    """Independent tiny oracle. Enumerate prefixes and propagate blocked nodes."""
    cuts = [a for a in subsets(nodes) if all(y not in a or x in a for x, y in before)]
    table = {}
    for selected in subsets(costs):
        peak = 0
        for early in cuts:
            blocked = selected - early
            while True:
                more = {y for x, y in before if x in blocked} - blocked
                if not more:
                    break
                blocked.update(more)
            peak = max(peak, sum(w for v, w in weights.items() if v not in early | blocked))
        table[price(costs, selected)] = peak
    return table


def compare(nodes, weights, before, costs, expr=None):
    table = direct(nodes, weights, before, costs)
    for budget in range(sum(weights.values())+1):
        exact = min((p for p, w in table.items() if w <= budget), default=None)
        candidate, witnesses = plan(weights, before, costs, budget)
        assert candidate is None or table[candidate] <= budget
        assert candidate == cover(weights, costs, budget, sides(weights, before, costs), witnesses)
        # A tie in the lower-bound relaxation need not return the same feasible set.
        assert (candidate and candidate[0]) == (exact and exact[0])
        if expr is not None:
            assert series_parallel(weights, costs, budget, expr) == exact
        if budget <= 6:
            assert sweep(weights, before, costs, budget) == exact
        approx = charged(weights, before, costs, budget)
        if exact is None:
            assert approx is None
        else:
            chosen, charge, factor = approx
            assert table[chosen] <= budget
            assert exact[0] <= chosen[0] <= charge <= factor*exact[0]
    return sum(weights.values())+1


def expressions(leaves):
    if len(leaves) == 1:
        yield leaves[0]
    for cut in range(1, len(leaves)):
        for op, left, right in product("SP", expressions(leaves[:cut]), expressions(leaves[cut:])):
            yield op, left, right


def small_tests():
    cases = 0
    for expr in expressions("abcd"):
        nodes, before = graph(expr)
        for effects in subsets("abcd"):
            weights = {v: i+1 for i, v in enumerate("abcd") if v in effects}
            costs = {v: 4-i for i, v in enumerate("abcd") if v not in effects}
            cases += compare(nodes, weights, before, costs, expr)
    print("series/parallel budget tests", cases)
    rng = Random(606)
    cases = 0
    for _ in range(120):
        nodes = "abcdefgh"
        before = [(x, y) for x, y in product(nodes, repeat=2) if x < y and rng.randrange(3) == 0]
        weights, costs = {}, {}
        for v in nodes:
            role = rng.randrange(5)
            if role < 2:
                weights[v] = rng.randrange(4)
            elif role < 4:
                costs[v] = rng.randrange(1, 7)
        cases += compare(nodes, weights, before, costs)
    print("other DAG budget tests", cases)


def lane_check(weights, costs, lanes):
    """Separate check for the large fork. Try all 128 partitions of each lane,
    charging its largest uninterrupted block. Combine independent lane peaks.
    """
    prices = {0: 0}
    for lane in lanes:
        nodes, edges = graph(lane)
        sequence = sorted(nodes, key=lambda x: sum(y == x for _, y in edges))
        local = {}
        for selected in subsets(nodes & costs.keys()):
            peak = current = 0
            for v in sequence:
                current = 0 if v in selected else current + weights.get(v, 0)
                peak = max(peak, current)
            cost, _ = price(costs, selected)
            local[peak] = min(local.get(peak, cost), cost)
        new = {}
        for x, a in prices.items():
            for y, b in local.items():
                new[x+y] = min(new.get(x+y, a+b), a+b)
        prices = new
    return prices


def join(op, terms):
    if len(terms) == 1:
        return terms[0]
    i = len(terms)//2
    return op, join(op, terms[:i]), join(op, terms[i:])


def examples():
    # Two individually useless additions can be valuable together.
    weights = dict(a=1, b=1, x=1, y=1)
    before = [("a", "p"), ("p", "x"), ("a", "q"), ("q", "y"), ("b", "r"), ("r", "x")]
    costs = dict(p=1, q=2, r=2)
    assert [solve(weights, before, s)["value"] for s in ("", "p", "pq", "pr", "pqr")] == [4, 3, 3, 3, 2]
    answer, witnesses = plan(weights, before, costs, 2)
    assert answer == (4, ("q", "r"))
    print("complementary probes", answer, "witnesses", witnesses)

    # One shared probe versus one individually cheaper probe for each target.
    n = 8
    weights, costs, before = {"a": n}, {"shared": 100}, [("a", "shared")]
    for i in range(n):
        v, p = f"v{i}", f"p{i}"
        weights[v], costs[p] = 1, 99
        before.extend([("shared", v), ("a", p), (p, v)])
    answer, witnesses = plan(weights, before, costs, n)
    chosen, charge, factor = charged(weights, before, costs, n)
    assert answer == (100, ("shared",)) and chosen[0] == charge == 792 and factor == 8
    print("shared vs per use", answer[0], chosen[0], "witness count", len(witnesses))

    # A fork of unequal serial stages. No exhaustive subset search here.
    weights, costs, lanes = {}, {}, []
    for i in range(8):
        terms = []
        for j in range(8):
            v, p = f"e{i}.{j}", f"p{i}.{j}"
            weights[v] = 1 + (i+j) % 3
            if j:
                costs[p] = 1 + (3*i+5*j) % 7
                terms.append(p)
            terms.append(v)
        lanes.append(join("S", terms))
    expr = join("P", lanes)
    _, before = graph(expr)
    prices = lane_check(weights, costs, lanes)
    for budget in (23, 24, 32, 48):
        answer = series_parallel(weights, costs, budget, expr)
        assert (answer and answer[0]) == min((c for w, c in prices.items() if w <= budget),
                                             default=None)
        if answer is None:
            assert solve(weights, before, costs)["value"] > budget
            print("fork", budget, "infeasible")
        else:
            cost, selected = answer
            cert = solve(weights, before, selected)
            verify(cert, weights, before, selected)
            assert cert["value"] <= budget and price(costs, selected) == answer
            print("fork budget, cost, count, peak", budget, cost, len(selected), cert["value"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    small_tests()
    examples()
