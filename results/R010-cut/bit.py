"""Finite checks for bit.md. Run with assertions. Apache-2.0."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations as choose, product
from math import comb


def sets(points, size):
    return [frozenset(c) for c in choose(points, size)]


def rectangles():
    # Extras outside e. Each side is a nonempty family of edges.
    edges = sets(range(6), 2)
    counts = Counter()
    for size in range(1, len(edges) + 1):
        for rows in choose(edges, size):
            cols = [b for b in edges if all(len(a & b) == 1 for a in rows)]
            for k in range(1, len(cols) + 1):
                for part in choose(cols, k):
                    counts['all'] += 1
                    # Test both possible intersections for each individual edge.
                    if any(len({a & b for b in part}) < 2 for a in rows):
                        continue
                    if any(len({a & b for a in rows}) < 2 for b in part):
                        continue
                    common = {a & b for a in rows for b in part}
                    assert len(common) == 4
                    counts['flexible'] += 1
    assert (comb(8, 2) * 2 * 4) % 3 != 0
    return counts['all'], counts['flexible']


def graphs():
    # The complement of a four-regular graph on n vertices has n-5
    # neighbors per vertex. Every edge needs two different completions.
    for n in range(5, 8):
        vertices = range(n)
        pairs = sets(vertices, 2)
        regular = possible = 0
        for missing in choose(pairs, n * (n - 5) // 2):
            deg = Counter(i for pair in missing for i in pair)
            if any(deg[i] != n - 5 for i in vertices):
                continue
            regular += 1
            g = set(pairs) - set(missing)
            triangles = [t for t in sets(vertices, 3) if set(sets(t, 2)) <= g]
            if all(sum(e <= t for t in triangles) >= 2 for e in g):
                possible += 1
                assert n in (5, 6)
                if n == 5:
                    # Coefficients in total - degrees of i,j + pair ij.
                    for e, t in product(pairs, triangles):
                        assert 1 - len(e & t) + int(e <= t) == int(not e & t)
                else:
                    assert len(triangles) == 8
                    assert all(sum(e <= t for t in triangles) == 2 for e in g)
        print("vertices, regular, two completions", n, regular, possible)


def feasible(inequalities):
    """Eliminate variables in order. Each row says a*x + ... + constant >= 0."""
    rows = {tuple(map(F, row)) for row in inequalities}
    while rows and len(next(iter(rows))) > 1:
        lower, upper = [], []
        new = set()
        for a, *rest in rows:
            if a == 0:
                new.add(tuple(rest))
            else:
                (lower if a > 0 else upper).append([x / abs(a) for x in rest])
        for lo, hi in product(lower, upper):
            new.add(tuple(x + y for x, y in zip(lo, hi)))
        rows = new
    return all(c >= 0 for (c,) in rows)


def odds():
    # h[i,j] is the fraction sent to triple i at the input shared with j.
    # Average with the swap of 2 and 3. This preserves h[0,1] and the
    # mean for triple 0, and preserves every linear ratio constraint.
    ratio = F(107, 100)
    low = 1 - ratio / 2
    high = 1 - 1 / (2 * ratio)
    alpha = low / ratio
    assert 4 * alpha / (1 - alpha) > F(26, 9)
    pairs = [(0, 1), (0, 2), (1, 2)]
    h, rows = {}, []
    for k, (i, j) in enumerate(pairs):
        unit = tuple(int(l == k) for l in range(3))
        h[i, j] = unit + (0,)
        h[j, i] = tuple(-x for x in unit) + (1,)
        rows.extend([h[i, j], h[j, i]])
    for i in (0, 1):
        h[i, 3], h[3, i] = h[i, 2], h[2, i]
    h[2, 3] = h[3, 2] = (0, 0, 0, F(1, 2))
    for i, j, k in product(range(4), repeat=3):
        if len({i, j, k}) == 3:
            rows.append(tuple(ratio * x - y for x, y in zip(h[i, j], h[i, k])))
    mean = tuple(sum(col) * F(1, 3) for col in zip(*(h[0, j] for j in (1, 2, 3))))
    for f, target, sign in ((mean, low, -1), (mean, high, 1), (h[0, 1], alpha, -1)):
        def test(t):
            return feasible(rows + [tuple(sign * x for x in f[:-1]) + (sign * (f[-1] - t),)])
        assert test(F(1, 2))
        if f == mean:
            assert test(target)
        else:
            assert not test(target)
        assert not test(target + sign * F(1, 1000000))
    return high / low


def counts(limit):
    # Variables p, q. Try every pair of positive completion counts.
    margin = F(4, 3) * (limit - 1)
    survivors = []
    for m in range(1, 5):
        for n in range(1, 6 - m):
            inequalities = [
                (0, 1, -F(1, 2)), (1, 0, 0),
                (limit, -1, 0), (-1, limit, 0),
                (-m * limit, m - 2, m * margin + F(2, 3)),
                (n - 2, -n * limit, n * margin + F(2, 3)),
            ]
            if feasible(inequalities):
                survivors.append((m, n))
    return survivors


if __name__ == "__main__":
    print("rectangles, flexible", *rectangles())
    graphs()
    bound = odds()
    print("marginal ratio", bound)
    assert not counts(bound)
    print("survivors at the bound", counts(bound))
    assert counts(F(23, 20)) == [(2, 3)]
    print("survivors at 23/20", counts(F(23, 20)))
