# SPDX-License-Identifier: Apache-2.0
"""Check both sides of finite private-probe games by counting, without sampling."""
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb


def scanner(n, k, budget):
    labels = tuple(range(n))
    if k == 1:
        yield from product(labels, repeat=budget + 1)
    elif k < n - 1:
        yield from permutations(labels, k + 1)
    else:
        for a, b in product(labels, repeat=2):
            rest = tuple(i for i in labels if i != a and i != b)
            if a == b:
                yield rest + rest
            else:
                yield rest + (b, a) + rest


def mover(n, k, budget):
    labels = set(range(n))
    if k == 1:
        for word in product(range(n), repeat=budget + 1):
            yield tuple({x} for x in word)
    elif k < n - 1:
        t = k + 1
        s = t // 2
        for union in combinations(range(n), t):
            for new, old in permutations(union, 2):
                yield (set(union) - {new},) * s + (set(union) - {old},) * (t - s)
    else:
        for a, b in product(range(n), repeat=2):
            yield (labels - {a},) * (n - 1) + (labels - {b},) * (n - 1)


def value(n, k, budget):
    if k == 1:
        return Fraction(1, n ** (budget + 1))
    if k == n - 1:
        return Fraction(1, n ** 2)
    t = k + 1
    return Fraction(t * t // 4, comb(n, t) * t * (t - 1))


def worst_path(queries, n, k, budget):
    # All legal paths, even those with slack, early releases or no swaps.
    # Prefixes covering zero supported words cannot raise the maximum.
    sets = [set(c) for size in range(k + 1) for c in combinations(range(n), size)]

    def visit(i, last, remaining, alive):
        if not alive or i == len(queries[0]):
            return len(alive)
        worst = 0
        for busy in sets:
            charge = 0 if i == 0 else len(busy - last)
            if charge <= remaining:
                survivors = [w for w in alive if w[i] in busy]
                worst = max(worst, visit(i + 1, busy, remaining - charge, survivors))
        return worst

    return Fraction(visit(0, set(), budget, queries), len(queries))


def best_word(paths, n, k, budget, length):
    for path in paths:
        assert len(path) == length and all(len(b) <= k for b in path)
        assert sum(len(b - a) for a, b in zip(path, path[1:])) <= budget

    def visit(i, alive):
        if not alive or i == length:
            return len(alive)
        return min(visit(i + 1, [p for p in alive if x in p[i]])
                   for x in range(n))

    return Fraction(visit(0, paths), len(paths))


def main():
    cases = [(n, k, 1) for n in range(2, 6) for k in range(1, n)]
    cases.extend((3, 1, budget) for budget in (0, 2, 3))
    for n, k, budget in cases:
        queries = list(scanner(n, k, budget))
        paths = list(mover(n, k, budget))
        length = budget + 1 if k == 1 else (2 * k if k == n - 1 else k + 1)
        assert all(len(q) == length and set(q) <= set(range(n)) for q in queries)
        upper = worst_path(queries, n, k, budget)
        lower = best_word(paths, n, k, budget, length)
        assert upper == lower == value(n, k, budget)
        print(f"n={n} k={k} M={budget} T={length} miss={upper}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
