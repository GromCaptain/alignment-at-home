"""Count effects from a request up to D independent delegation rounds before closure.
Python 3.10+ standard library. SPDX-License-Identifier: Apache-2.0
"""
from itertools import product
from pathlib import Path
from random import Random
import runpy

api = runpy.run_path(str(Path(__file__).with_name("branching.py")))
INF = float("inf")


def tail(types, after):
    """Exact post-closure values, including infinity."""
    out = {}
    for u in types:
        result = api["solve"]([u], [], after)
        api["verify"](result, [u], [], after)
        out[u] = INF if result["value"] is None else result["value"]
    return out


def total(xs):
    xs = list(xs)
    return INF if INF in xs else sum(xs)


def step(values, rules):
    result = values.copy()  # every occurrence may wait
    for u, reward, children in rules:
        result[u] = max(result[u], total([reward, *(values[v] for v in children)]))
    return result


def first_bad(initial, base, rules, budget):
    """None means safe at every finite delay. Pseudo-polynomial in the budget."""
    if type(budget) is not int or budget < 0:
        raise ValueError("use a nonnegative integer budget")
    clip = lambda row: {u: min(budget+1, x) for u, x in row.items()}
    row = clip(base)
    d = 0
    while sum(row[u] for u in initial) <= budget:
        nxt = clip(step(row, rules))
        if nxt == row:
            return None
        row = nxt
        d += 1
    return d


def unary_first_bad(initial, base, rules, budget):
    """Binary lifting of the capped unary transition, including terminal rewards."""
    if type(budget) is not int or budget < 0:
        raise ValueError("use a nonnegative integer budget")
    stop = object()
    row = {u: min(budget+1, x) for u, x in base.items()}
    row[stop] = 0
    matrix = {u: {u: 0} for u in row}
    for u, reward, vs in rules:
        if len(vs) > 1:
            raise ValueError("requires at most one child per open move")
        v = vs[0] if vs else stop
        matrix[u][v] = max(matrix[u].get(v, 0), min(budget+1, reward))

    def apply(m, x):
        return {u: min(budget+1, max(w+x[v] for v, w in edges.items()))
                for u, edges in m.items()}

    def square(m):
        result = {u: {} for u in m}
        for u, edges in m.items():
            for v, a in edges.items():
                for w, b in m[v].items():
                    result[u][w] = max(result[u].get(w, 0), min(budget+1, a+b))
        return result

    def safe(x):
        return sum(x[u] for u in initial) <= budget

    if not safe(row):
        return 0
    powers = [matrix]
    if not safe(apply(powers[-1], row)):
        return 1
    while True:
        twice = square(powers[-1])
        if twice == powers[-1]:
            return None
        powers.append(twice)
        if not safe(apply(twice, row)):
            break
    d = 0
    for i in reversed(range(len(powers)-1)):
        nxt = apply(powers[i], row)
        if safe(nxt):
            d += 1 << i
            row = nxt
    return d+1


def growth(base, rules):
    """Per type: 'infinite', 'exponential', -1 for zero, or polynomial degree."""
    reach = {u: {u} for u in base}
    positive = {u for u in base if base[u] > 0}
    outgoing = {u: [] for u in base}
    for u, w, vs in rules:
        reach[u].update(vs)
        outgoing[u].append((w, vs))
        if w:
            positive.add(u)
    for k in base:
        for u in base:
            if k in reach[u]:
                reach[u].update(reach[k])
    degree = {}
    # Strict descendants have strictly smaller reachable sets.
    for u in sorted(base, key=lambda x: len(reach[x])):
        if u in degree:
            continue
        group = {v for v in reach[u] if u in reach[v]}
        below = reach[u]-group
        if any(base[v] == INF for v in reach[u]):
            d = "infinite"
        elif not reach[u] & positive:
            d = -1
        elif (any(degree[v] == "exponential" for v in below) or
              any(sum(x in group for x in vs) >= 2
                  for v in group for _, vs in outgoing[v])):
            d = "exponential"
        else:
            d = 0
            for v in group:
                for w, vs in outgoing[v]:
                    side = max([0 if w else -1] + [degree[x] for x in vs if x not in group])
                    if side >= 0:
                        d = max(d, side + int(any(x in group for x in vs)))
        degree.update(dict.fromkeys(group, d))
    return degree


def arbitrary_start(initial, past, at_request):
    """Allow any open prefix before the request. None denotes unbounded."""
    # Encode infinity by a repeatable positive loop after the cut.
    rules = [(u, 1, [u]) if w == INF else (u, w, []) for u, w in at_request.items()]
    return api["solve"](initial, past, rules)["value"]


def direct(tokens, base, rules, rounds):
    """Joint schedule oracle for tiny finite horizons."""
    if rounds == 0:
        return total(base[u] for u in tokens)
    choices = [[(0, [u])] + [(w, vs) for v, w, vs in rules if v == u] for u in tokens]
    return max(total([sum(w for w, _ in actions),
                      direct([x for _, vs in actions for x in vs], base, rules, rounds-1)])
               for actions in product(*choices))


def tests():
    rng = Random(606)
    for i in range(300):
        base = {u: rng.choice([0, 0, 1, 2, INF]) for u in "abc"}
        rules = [(rng.choice("abc"), rng.randrange(3), rng.choice(["", "a", "b", "c", "ab", "cc"]))
                 for _ in range(4)]
        row = base
        for d in range(3):
            assert direct("ab", base, rules, d) == total([row["a"], row["b"]])
            row = step(row, rules)
        unary = [r for r in rules if len(r[2]) <= 1]
        for k in (0, 2, 9, 50):
            assert unary_first_bad("ab", base, unary, k) == first_bad("ab", base, unary, k)
    print("joint schedule comparisons", 900, "unary comparisons", 1200)
    base = tail("abcdefghi", [("a", 1, []), ("h", 1, "h")])
    rules = [("b", 0, "ba"), ("c", 0, "cb"), ("d", 0, "dc"),
             ("e", 0, "ee"), ("e", 0, "a"), ("f", 0, "ff"),
             ("g", 0, "d"), ("i", 0, "h")]
    expected = dict(zip("abcdefghi", [0, 1, 2, 3, "exponential", -1, 3, "infinite", "infinite"]))
    assert growth(base, rules) == expected
    assert first_bad("i", base, rules, 999) == 1
    for u in "bcde":
        assert first_bad(u, base, rules, 100) == {"b": 101, "c": 15, "d": 10, "e": 8}[u]
    row = base
    for d in range(31):
        assert [row[u] for u in "abcd"] == [1, d, d*(d-1)//2, d*(d-1)*(d-2)//6]
        assert row["e"] == (2**(d-1) if d else 0)
        if d in (0, 1, 3, 10, 30):
            print("rounds", d, "a through e", [row[u] for u in "abcde"])
        if d == 1:
            assert arbitrary_start(["b"], [("b", "ba")], row) is None
            assert arbitrary_start(["b"], [("b", "a")], row) == 1
        row = step(row, rules)
    # A two-type recursive group, with two internal children at distinct positions.
    assert growth(dict(a=1, b=0), [("a", 0, "bb"), ("b", 0, "a")])["b"] == "exponential"
    assert growth(dict(a=1, b=0), [("a", 0, "b"), ("b", 1, "a")])["b"] == 1
    assert growth(dict(a=0, b=0), [("a", 1, "b"), ("b", 0, "b")])["a"] == 0
    assert step({"a": INF}, [("a", 10**400, "a")])["a"] == INF
    big = 10**60
    assert unary_first_bad("a", {"a": 0}, [("a", 3, "a")], big) == big//3+1
    print("growth examples and large unary budget passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    tests()
