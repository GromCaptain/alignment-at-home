"""Exact stop comparisons. Python 3.10+, standard library.
SPDX-License-Identifier: Apache-2.0
"""
from functools import cache
from itertools import combinations, permutations, product


def subsets(n):
    return range(1 << n)


def predicted(n, edges, needed):
    """Vertices that can occupy rank needed (one-based). Edges include paths."""
    return sum(1 << v for v in range(n)
               if sum(j == v for i, j in edges) < needed
               <= n - sum(i == v for i, j in edges))


def separates(cuts, need, mask):
    good = {x & mask for x in cuts if x.bit_count() >= need}
    return all(x & mask not in good for x in cuts if x.bit_count() < need)


def check_orders(n):
    # Every finite order can be numbered in a topological order.
    # Enumerate distinct transitive relations with that numbering.
    pairs = list(combinations(range(n), 2))
    orders = tests = 0
    for bits in subsets(len(pairs)):
        edges = {p for k, p in enumerate(pairs) if bits >> k & 1}
        if any((i, k) not in edges for i, j in edges for h, k in edges if j == h):
            continue
        orders += 1
        # Independent oracle: insert stop at every gap of every legal permutation.
        cuts = {0}
        for perm in permutations(range(n)):
            if all(perm.index(i) < perm.index(j) for i, j in edges):
                prefix = 0
                for v in perm:
                    prefix |= 1 << v
                    cuts.add(prefix)
        assert {x.bit_count() for x in cuts} == set(range(n + 1))
        for need in range(n + 2):
            required = predicted(n, edges, need)
            for mask in subsets(n):
                assert separates(cuts, need, mask) == (required & mask == required)
                tests += 1
    return orders, tests


def depth(n):
    # Independent optimal adaptive decision tree, including off-diagonal queries.
    # Rectangles stay rectangles. Both bounds inclusive.
    @cache
    def solve(a, b, c, d):
        if a + c >= n or b + d < n:
            return 0
        costs = [max(solve(a, x, c, d), solve(x+1, b, c, d)) for x in range(a, b)]
        costs.extend(max(solve(a, b, c, y), solve(a, b, y+1, d)) for y in range(c, d))
        return 1 + min(costs)
    return solve(0, n, 0, n)


def check_projection():
    # One stop, three other events, any subset counted. Compare full orders
    # with all downsets of the induced order on the ambiguous effects.
    n = 4
    pairs = list(combinations(range(n), 2))
    tests = 0
    for bits in subsets(len(pairs)):  # redundant DAGs intentional
        arcs = {p for k, p in enumerate(pairs) if bits >> k & 1}
        orders = [p for p in permutations(range(n))
                  if all(p.index(i) < p.index(j) for i, j in arcs)]
        before = {(i, j) for i, j in pairs if all(p.index(i) < p.index(j) for p in orders)}
        for stop in range(n):
            others = set(range(n)) - {stop}
            for flags in product((False, True), repeat=n-1):
                counted = {i for i, yes in zip(sorted(others), flags) if yes}
                past = {i for i in counted if (i, stop) in before}
                future = {i for i in counted if (stop, i) in before}
                free = sorted(counted - past - future)
                edges = {(free.index(i), free.index(j)) for i, j in before
                         if i in free and j in free}
                observed = {frozenset(counted.intersection(p[:p.index(stop)])) for p in orders}
                expected = {frozenset(past | {v for j, v in enumerate(free) if x >> j & 1})
                            for x in subsets(len(free))
                            if all(not (x >> j & 1) or x >> i & 1 for i, j in edges)}
                assert observed == expected
                # Permit comparisons even on events that are not counted.
                all_cuts = {frozenset(p[:p.index(stop)]) for p in orders}
                for need in range(len(counted) + 2):
                    mask = predicted(len(free), edges, need - len(past))
                    required = {v for j, v in enumerate(free) if mask >> j & 1}
                    for bits_seen in subsets(n):
                        if bits_seen >> stop & 1:
                            continue
                        seen = {i for i in others if bits_seen >> i & 1}
                        labels = {(c & seen, len(c & counted) >= need) for c in all_cuts}
                        exact = len(labels) == len({obs for obs, _ in labels})
                        assert exact == (required <= seen)
                tests += 1
    return tests


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    print("projection cases", check_projection())
    for n in range(6):
        print("events, orders, mask tests", n, *check_orders(n))
    for n in range(1, 17):
        edges = {(i, j) for i, j in combinations(range(2*n), 2) if i // n == j // n}
        fixed = predicted(2*n, edges, n).bit_count()
        adaptive = depth(n)
        assert fixed == 2*n and adaptive == (2*n).bit_length()
        print("chain length, fixed, adaptive", n, fixed, adaptive)
