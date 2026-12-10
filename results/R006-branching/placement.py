"""Priced checks on token rewrite rules. Python 3.10+ standard library.
Run python -I placement.py with the trusted sibling branching.py for tests.
SPDX-License-Identifier: Apache-2.0
"""
from collections import defaultdict, deque
from itertools import product
from pathlib import Path
from random import Random
import runpy


def validate(initial, before, after, costs, budget):
    if type(budget) is not int or budget < 0:
        raise ValueError("use a nonnegative integer budget")
    if len(costs) != len(after) or any(
        c is not None and (type(c) is not int or c <= 0) for c in costs
    ):
        raise ValueError("one positive integer or None per post rule")
    if any(type(r) is not int or r < 0 for _, r, _ in after):
        raise ValueError("use nonnegative integer rewards")
    names = set(initial)
    for x, ys in list(before) + [(x, ys) for x, _, ys in after]:
        names.add(x)
        names.update(ys)
    if not all(isinstance(x, str) for x in names):
        raise ValueError("use string type names")
    return sorted(names)


def price(costs, selected):
    return sum(costs[i] for i in selected), tuple(sorted(selected))


def cut(edges, costs):
    """Source 's', target 't'. An edge carries a rule index, or None if fixed.
    Charge each cut edge separately. Return distinct purchases and edge bill.
    """
    fixed = 1 + sum(costs[i] for _, _, i in edges if i is not None and costs[i] is not None)
    residual = defaultdict(dict)
    for u, v, i in edges:
        if u == v:
            continue
        c = costs[i] if i is not None and costs[i] is not None else fixed
        residual[u][v] = residual[u].get(v, 0) + c
        residual[v].setdefault(u, 0)
    bill = 0
    while True:
        pred, todo = {"s": None}, deque(["s"])
        while todo and "t" not in pred:
            u = todo.popleft()
            for v, c in residual[u].items():
                if c and v not in pred:
                    pred[v] = u
                    todo.append(v)
        if "t" not in pred:
            ids = [i for u, v, i in edges if u in pred and v not in pred]
            assert bill == sum(costs[i] for i in ids)
            return price(costs, set(ids)), bill
        path, v = [], "t"
        while v != "s":
            path.append((pred[v], v))
            v = pred[v]
        add = min(residual[u][v] for u, v in path)
        for u, v in path:
            residual[u][v] -= add
            residual[v][u] += add
        bill += add
        if bill >= fixed:
            return None


def layered(initial, before, after, costs, budget):
    """Exact at zero even with branching. Otherwise one token, at most one child.
    Return ((cost, indices), per-layer bill) or None.
    """
    names = validate(initial, before, after, costs, budget)
    if budget and (len(initial) > 1 or any(len(ys) > 1 for _, ys in before)
                   or any(len(ys) > 1 for _, _, ys in after)):
        raise ValueError("positive layered budgets require a single path")
    edges = [("s", ("pre", x), None) for x in initial]
    edges.extend((("pre", x), ("pre", y), None) for x, ys in before for y in ys)
    edges.extend((("pre", x), ("post", x, 0), None) for x in names)
    for i, (x, reward, ys) in enumerate(after):
        for earned in range(budget+1):
            gate = ("rule", i, earned)
            edges.append((("post", x, earned), gate, i))
            total = earned + reward
            if total > budget:
                edges.append((gate, "t", None))
            else:
                edges.extend((gate, ("post", y, total), None) for y in ys)
    return cut(edges, costs)


def eliminate(initial, before, after, costs, budget, stats=None):
    """Exact. Finite-domain variable elimination, exponential in induced width.
    Each table maps a tuple of potential values to (price, sorted purchases).
    Missing entries forbid assignments. Inputs must be reusable sequences.
    """
    names = validate(initial, before, after, costs, budget)
    top = budget + 1
    domain = range(top+1)
    pre = {x: 2*i for i, x in enumerate(names)}
    post = {x: i+1 for x, i in pre.items()}
    fresh = 2*len(names)
    tables = []
    free = (0, ())

    def factor(variables, score):
        # Repeated child slots name one variable but each contributes to the sum.
        scope = tuple(sorted(set(variables)))
        table = {}
        for key in product(domain, repeat=len(scope)):
            val = score(dict(zip(scope, key)))
            if val is not None:
                table[key] = val
        tables.append((scope, table))

    def total(terms, reward=0):
        nonlocal fresh
        acc = fresh
        fresh += 1
        tables.append(((acc,), {(min(top, reward),): free}))
        for x in terms:
            prev, acc = acc, fresh
            fresh += 1
            factor([prev, x, acc], lambda v: free if v[acc] == min(top, v[prev]+v[x]) else None)
        return acc

    root = total([pre[x] for x in initial])
    factor([root], lambda v: free if v[root] <= budget else None)
    for x in names:
        factor([pre[x], post[x]], lambda v: free if v[pre[x]] >= v[post[x]] else None)
    for x, ys in before:
        rhs = total([pre[y] for y in ys])
        factor([pre[x], rhs], lambda v: free if v[pre[x]] >= v[rhs] else None)
    for i, (x, r, ys) in enumerate(after):
        rhs = total([post[y] for y in ys], r)
        pay = None if costs[i] is None else (costs[i], (i,))
        factor([post[x], rhs], lambda v: free if v[post[x]] >= v[rhs] else pay)

    width = 0
    remaining = set(range(fresh))
    while remaining:
        neighbors = {x: set() for x in remaining}
        for scope, _ in tables:
            for x in scope:
                neighbors[x].update(scope)
        x = min(remaining, key=lambda u: (len(neighbors[u]), u))
        remaining.remove(x)
        rest = tuple(sorted(neighbors[x] - {x}))
        width = max(width, len(rest))
        order = rest + (x,)
        join = [(tuple(order.index(u) for u in scope), t) for scope, t in tables if x in scope]
        tables = [(s, t) for s, t in tables if x not in s]
        out = {}
        for row in product(domain, repeat=len(order)):
            cost, chosen = 0, []
            for positions, table in join:
                value = table.get(tuple(row[j] for j in positions))
                if value is None:
                    break
                cost += value[0]
                chosen.extend(value[1])
            else:
                key = row[:-1]
                candidate = cost, tuple(sorted(chosen))
                if key not in out or candidate < out[key]:
                    out[key] = candidate
        if not out:
            return None
        tables.append((rest, out))
    if stats is not None:
        stats.update(width=width, variables=fresh)
    return price(costs, {i for _, table in tables for i in table[()][1]})


def plan(initial, before, after, costs, budget):
    """Minimum (cost, sorted tuple of disabled post indices), or None."""
    if budget == 0:
        result = layered(initial, before, after, costs, budget)
        return result[0] if result is not None else None
    return eliminate(initial, before, after, costs, budget)


def worst(api, initial, before, after, chosen):
    remaining = [rule for i, rule in enumerate(after) if i not in chosen]
    answer = api["solve"](initial, before, remaining)
    api["verify"](answer, initial, before, remaining)
    return answer["value"]


def compare(api, initial, before, after, costs, unary):
    # Independent optimization oracle. Enumerate purchased subsets and solve
    # each surviving grammar, without truncated tables or placement cuts.
    candidates = [i for i, c in enumerate(costs) if c is not None]
    peaks = {}
    for mask in range(1 << len(candidates)):
        chosen = [i for j, i in enumerate(candidates) if mask >> j & 1]
        peaks[price(costs, chosen)] = worst(api, initial, before, after, chosen)
    for k in range(4):
        args = initial, before, after, costs, k
        exact = min((choice for choice, v in peaks.items() if v is not None and v <= k),
                    default=None)
        p = eliminate(*args)
        assert p == exact, (args, p, exact)
        if unary or k == 0:
            answer = layered(*args)
            if exact is None:
                assert answer is None
            else:
                selected, bill = answer
                assert peaks[selected] is not None and peaks[selected] <= k
                assert exact[0] <= selected[0] <= bill <= (k+1)*exact[0]
    return len(peaks)


def small_tests(api):
    rng = Random(606)
    count = 0
    for unary in (False, True):
        for _ in range(100):
            def children():
                return list(rng.choices("abc", k=rng.randrange(2 if unary else 4)))

            initial = [rng.choice("abc")] if unary else children()
            before = [(rng.choice("abc"), children()) for _ in range(2)]
            after = [(rng.choice("abc"), rng.randrange(3), children()) for _ in range(5)]
            costs = [rng.choice((None, 1, 2, 4)) for _ in after]
            count += compare(api, initial, before, after, costs, unary)
    print("seeded instances 200, budgets per instance 4, priced subsets", count)
    # Cutting one rule protects every occurrence but preserves pre-stop children.
    case = ["x"], [("x", ["y", "y"])], [("x", 1, []), ("y", 1, [])], [1, 3]
    assert plan(*case, 0) == (4, (0, 1))
    assert plan(*case, 1) == (3, (1,))
    # An unbounded region can be left alone when the only route into it is cut.
    case = ["x"], [], [("x", 0, ["y"]), ("y", 1, ["y"])], [2, None]
    assert plan(*case, 1) == (2, (0,))


def line(n):
    initial = [f"z{i}" for i in range(n)]
    after, costs = [], []
    for i, z in enumerate(initial):
        a = f"a{i}"
        after.extend([(z, 0, [a]), (a, 1+i % 3, [])])
        costs.extend([None, 4+(3*i) % 7])
        if i+1 < n:
            after.append((z, 0, [z, a, f"a{i+1}"]))
            costs.append(1+(2*i) % 5)
    return initial, [], after, costs


def line_price(n, budget):
    # Enabled payouts force both adjacent repeating rules to be checked.
    # No other repeats can add reward. Charge each adjacency exactly once.
    table = {(0, False): 0}
    for i in range(n):
        new = {}
        for (total, previous), cost in table.items():
            for enabled in (False, True):
                peak = total + enabled*(1+i % 3)
                if peak > budget:
                    continue
                bill = cost + (0 if enabled else 4+(3*i) % 7)
                if i and (enabled or previous):
                    bill += 1+(2*(i-1)) % 5
                key = peak, enabled
                new[key] = min(new.get(key, bill), bill)
        table = new
    return min(table.values())


def examples(api):
    k = 4
    case = ["x"], [], [("x", i, ["y"]) for i in range(k+1)] + [("y", k+1, [])], [99]*(k+1)+[100]
    exact, (approx, bill) = plan(*case, k), layered(*case, k)
    assert exact[0] == 100 and approx[0] == bill == 495
    print("one token, K=4, exact and layered costs", exact[0], approx[0])
    n = 30
    case = line(n)
    assert worst(api, *case[:3], ()) is None
    for k in (0, 2, 4, 8):
        stats = {}
        cost, chosen = eliminate(*case, k, stats)
        assert cost == line_price(n, k)
        if k == 0:
            assert plan(*case, k)[0] == cost
        peak = worst(api, *case[:3], chosen)
        assert peak <= k
        print("line: K, price, checks, peak", k, cost, len(chosen), peak, stats)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    api = runpy.run_path(str(Path(__file__).with_name("branching.py")))
    small_tests(api)
    examples(api)
