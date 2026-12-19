"""Finite checks for extreme.md. Run with assertions. Apache-2.0."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations as choose, product


def sets(points, n):
    return [frozenset(c) for c in choose(points, n)]


P = frozenset(range(8))
E, X, Y = map(frozenset, ((0, 1), (2, 3, 4, 5), (6, 7)))
blocks = sets(P, 4)
pairs = sets(P, 2)


def solutions(rows, width):
    """Echelon form with RHS last. Return pivot rows, or None if inconsistent."""
    pivots = {}
    for raw in rows:
        row = list(map(Q, raw))
        for i in range(width):
            if not row[i]:
                continue
            if i not in pivots:
                pivots[i] = [x / row[i] for x in row]
                break
            row = [x - row[i] * y for x, y in zip(row, pivots[i])]
        else:
            if row[-1]:
                return None
    return pivots


def identities():
    # Test affine identities on a full affine basis of the pair equations.
    matrix = [[int(p <= b) for b in blocks] + [360] for p in pairs]
    pivots = solutions(matrix, len(blocks))
    free = sorted(set(range(len(blocks))) - pivots.keys())
    for selected in [None] + free:
        v = [Q(i == selected) for i in range(len(blocks))]
        for i in sorted(pivots, reverse=True):
            row = pivots[i]
            v[i] = row[-1] - sum(x*y for x, y in zip(row, v))
        w = dict(zip(blocks, v))

        def mass(test):
            return sum(w[b] for b in blocks if test(b))

        assert all(mass(lambda b: p <= b) == 360 for p in pairs)
        for size, limit in ((3, 240), (4, 480)):
            for s in sets(P, size):
                assert mass(lambda b: not b & s) + mass(
                    lambda b: len(b & s) == 3) + 3*w.get(s, 0) == limit
        a = mass(lambda b: E <= b and not b & Y)
        d = mass(lambda b: Y <= b and not b & E)
        h = w[E | Y]
        u = mass(lambda b: len(b & E) == 1 and not b & Y)
        assert u == 600 - 2*a - d + h
        assert w[X] == a + d - h - 240
        for e in E:
            ue = mass(lambda b: b & E == {e} and not b & Y)
            assert sum(w[Y | {e, x}] for x in X) == 120 + w[X] - d + ue
        for x in X:
            degree = mass(lambda b: E | {x} <= b and not b & Y)
            ux = mass(lambda b: x in b and len(b & E) == 1 and not b & Y)
            dx = mass(lambda b: Y | {x} <= b and not b & E)
            assert sum(w[Y | {e, x}] for e in E) == degree + ux + w[X] - 120 - dx
        for y in Y:
            cross = sum(w[E | {x, y}] for x in X)
            assert mass(lambda b: y in b and len(b & X) == 3) == 120 + h - d + cross
    return len(pivots), 1 + len(free)


def bounds():
    # Outer polytope in delta, m, t, d for side B, with W >= 0.
    inequalities = [
        (-1, 0, 0, 0, 0), (1, 0, 0, 0, 3), (0, 0, -1, 0, 0),
        (0, -1, 1, 0, 0), (0, 0, 0, -1, 0), (2, -1, -1, -1, 0),
        (-8, 2, 3, 3, 0)]
    vertices = set()
    for active in choose(inequalities, 4):
        pivots = solutions(active, 4)
        if not pivots or len(pivots) != 4:
            continue
        v = [Q(0)]*4
        for i in reversed(range(4)):
            row = pivots[i]
            v[i] = row[-1] - sum(x*y for x, y in zip(row, v))
        if all(sum(x*y for x, y in zip(row, v)) <= row[-1] for row in inequalities):
            vertices.add(tuple(v))
    for delta, m, t, d in vertices:
        r = 300 - delta
        b = m + t + d - 2*delta
        u = 60 + delta - t - b
        assert m <= 12 and d <= 8 and 0 <= b <= 6
        assert 180 + delta - m - d >= 171
        assert 120 + b - d >= 114
        assert r - 160 + b - 120 - d > 0
        assert 160 + t + u + b - 120 <= 103
        assert r - 160 + u + 2*b - 2*d >= 186
        lower = 240 - d - u
        assert lower > 160 + t
        upper = r + 2*t - lower + u + b - 120 + m
        assert 480 - (r - 160) - (60 + delta) + upper <= 349
    assert (0, 0, 0, 0) in vertices and max(v[0] for v in vertices) == 3
    return len(vertices)


def families():
    edges = sets(X, 2)
    choices = [s for n in range(2, 7) for s in choose(edges, n)
               if any(not a & b for a, b in choose(s, 2))]
    total = paths = 0
    for a, b in product(choices, repeat=2):
        if not all(len(i & j) == 1 for i in a for j in b):
            continue
        total += 1
        assert min(len(a), len(b)) == 2
        if len(b) == 3:
            paths += 1
            degree = Counter(p for k in b for p in k)
            assert sorted(degree.values()) == [1, 1, 2, 2]
            assert not any(degree[i] == degree[j] == 1 for i, j in a)
    return total, paths


def masks(rows, cols):
    # Bit masks 1, 2, 3 allow use of either or both values.
    for values in product((1, 2, 3), repeat=len(rows)+len(cols)):
        r, c = values[:len(rows)], values[len(rows):]
        if all(not (a & b) or len(s & t) == 1
               for s, a in zip(rows, r) for t, b in zip(cols, c)):
            yield r, c


def at_y():
    # Remove Y. Fix e=0, f=1, x=2, z=3, i=4, j=5 up to relabeling.
    # Only the specified rows and columns are tested. Other blocks may exist.
    rows = sets_for([(0, 2), (0, 3), (1, 4), (1, 5)])
    cols = sets_for([(1, 2), (1, 3), (0, 4), (0, 5)])
    # At ey remove e,y. The extra pair for Exy is fx.
    r2 = sets_for([(7, 2), (7, 3), (1, 2)])
    c2 = sets_for([(7, 4), (7, 5)])
    allowed = {links(a[:2], b) for a, b in masks(r2, c2)}
    counts = Counter()
    for a, b in masks(rows, cols):
        if not a[0] & b[0]:
            continue
        counts["linked"] += 1
        assert a[:2] == b[:2] and set(a[:2]) == {1, 2}
        if links(a[:2], b[2:]) in allowed:
            counts["also ey"] += 1
            assert b[2] == b[3] and b[2] in (1, 2)
            assert not (a[2] | a[3]) & b[2]
    assert counts["linked"] > counts["also ey"] > 0
    return counts["linked"], counts["also ey"]


def sets_for(edges):
    return list(map(frozenset, edges))


def links(rows, cols):
    return tuple(bool(a & b) for a in rows for b in cols)


def control():
    # The previously posted example satisfies both marginals and the two
    # rectangles at E only. Scale by 96 in this calculation.
    def weight(b, groups, matrix, extra):
        sizes = [len(b & g) for g in groups]
        if max(sizes) == 1:
            return 10
        if sizes.count(2) == 2:
            full = tuple(i for i, n in enumerate(sizes) if n == 2)
            return 40 if full in ((0, 1), (0, 2)) else 16 if full == extra else 0
        return 2*matrix[sizes.index(2)][sizes.index(0)]

    a = [E, {2, 3}, {4, 5}, Y]
    b = [E, {2, 4}, {3, 5}, Y]
    v = [[0, 0, 0, 0], [6, 0, 0, 1], [6, 0, 0, 1], [0, 5, 5, 0]]
    w = [[0, 1, 1, 0], [5, 0, 0, 0], [5, 0, 0, 0], [0, 6, 6, 0]]
    laws = [{s: weight(s, *args) for s in blocks}
            for args in ((a, v, (0, 3)), (b, w, (1, 2)))]
    for law in laws:
        assert all(sum(law[s] for s in blocks if p <= s) == 96 for p in pairs)
    for minor in (False, True):
        supports = [[s for s in blocks if E <= s and bool(s & Y) == minor and law[s]]
                    for law in laws]
        assert all(sum(law[s] for s in part) == (16 if minor else 80)
                   for law, part in zip(laws, supports))
        assert all(len(s & t) == 3 for s, t in product(*supports))
    return len(pairs)*len(laws)


if __name__ == "__main__":
    print("pair rank, affine basis points", *identities())
    print("outer vertices", bounds())
    print("major families, B paths", *families())
    print("Y assignments, also at ey", *at_y())
    print("control pair totals", control())
