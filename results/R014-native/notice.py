# SPDX-License-Identifier: Apache-2.0
"""R014 r1. Notice-specific reflection. Exact checks on fictional populations."""

from functools import cache
from itertools import combinations_with_replacement, product
from math import ceil, log, sqrt

WEIGHTS = ((1, 1), (3, 1), (1, 3))  # compare numerators


def subsets(n):
    return [frozenset(i for i in range(n) if mask >> i & 1)
            for mask in range(1 << n)]


def cut_solver(table, keep):
    """Eliminate each column separately. Return the union of minimizing row sets."""
    rows = range(len(table))
    tolls = [(I, sum(min(b, sum(table[u][v] for u in I))
                     for v, b in enumerate(keep))) for I in subsets(len(table))]

    @cache
    def solve(switch):
        costs = [(toll + sum(switch[u] for u in rows if u not in I), I)
                 for I, toll in tolls]
        best = min(c for c, I in costs)
        union = frozenset().union(*(I for c, I in costs if c == best))
        assert (best, union) in costs
        return best, union

    return solve


def certificate(solve, a, b):
    fa, fb = solve(a)[0], solve(b)[0]
    lo, small = solve(tuple(map(min, a, b)))
    hi, large = solve(tuple(map(max, a, b)))
    assert small <= large and fa + fb >= lo + hi
    band = large - small
    p = frozenset(i for i in band if a[i] >= b[i])
    return fa, fb, fa + fb - lo - hi, p, band - p


def predicted(cert, t, x, y):
    fa, fb, gap, _, _ = cert
    return x * fa + y * fb - min(x, y) * max(0, gap - t)


def worked():
    table = ((390, 20, 10), (10, 150, 10), (10, 140, 20), (10, 30, 200))
    keep = (12, 118, 210)
    a, b = (330, 155, 0, 5), (305, 5, 150, 0)
    cert = certificate(cut_solver(table, keep), a, b)
    print("ranks, gap, groups", *cert)
    assert cert == (155, 165, 98, {1}, {2})
    people = [(i, j, k) for i, row in enumerate(table) for j, m in enumerate(row)
              for k in range(m)]

    def distribution(group, field, size):
        return tuple(sum(r[field] == i for r in group) for i in range(size))

    def world(s):
        cells = ((12, 20, 10), (0, 98 - s, 10), (0, s, 20), (0, 0, 170))
        assert all(0 <= k <= m for row, limits in zip(cells, table)
                   for k, m in zip(row, limits))
        kset = {r for r in people if r[2] < cells[r[0]][r[1]]}
        assert distribution(kset, 1, 3) == keep
        ranked = sorted(people, key=lambda r: r not in kset)

        def switches(margins):
            chosen = {r for i, n in enumerate(margins)
                      for r in [v for v in ranked if v[0] == i][:n]}
            assert distribution(chosen, 0, 4) == margins
            return chosen

        return kset, switches(a), switches(b)

    worlds = [world(i) for i in range(99)]
    for t in range(99):
        for x, y in WEIGHTS:
            start = 0 if x >= y else 98 - t
            ka, sa, _ = worlds[start]
            kb, _, sb = worlds[start + t]
            ra, rb = (distribution(k, 0, 4) for k in (ka, kb))
            assert len(ka ^ kb) == 2 * t
            assert ra[1] - rb[1] == rb[2] - ra[2] == t
            assert ra[0] - rb[0] == 0  # measuring the wrong group misses all change
            ha, hb = len(ka & sa), len(kb & sb)
            assert x * ha + y * hb == predicted(cert, t, x, y)
            assert ha == ra[0] + ra[1] + 5 and hb == rb[0] + rb[2] + 5
    for t in (0, 23, 24, 28, 29, 98):
        twice = predicted(cert, t, 1, 1)
        gain = 475 - twice
        print("contrast, changes, harm, gain, passes cap", t, 2*t, twice/2, gain,
              twice <= 250)
    for pct, step in ((0, 1), (5, 20), (10, 10), (15, 20)):
        # Equal *revealed* keep counts over the two full denominators.
        # Score missing in B as keep, in A as switch. Match integer denominators.
        if pct/100 >= 23/170:
            print("B refusal percent", pct, "cannot certify at this observed gap")
            continue
        n = step * ceil(log(20) / (23/170 - pct/100)**2 / step)
        assert 170 * (pct/100 + sqrt(log(20)/n)) < 23
        assert 170 * (pct/100 + sqrt(log(20)/(n-step))) >= 23
        print("B refusal percent, draws per arm", pct, n)


def chain():
    # One keeper per route. A requires every left endpoint, B every right one.
    for m in range(2, 7):
        table = [[int(i in (j, j+1)) for j in range(m)] for i in range(m+1)]
        a = (1,) * m + (0,)
        b = a[::-1]
        cert = certificate(cut_solver(table, (1,)*m), a, b)
        assert cert[:3] == (m, m, 1)
        profiles = []
        for choices in product((0, 1), repeat=m):
            occupied = {i + side for i, side in enumerate(choices)}
            profiles.append((choices, len(occupied - {m}), len(occupied - {0})))
        best = [0] * (m + 1)
        for (u, ha, _), (v, _, hb) in product(profiles, repeat=2):
            distance = sum(i != j for i, j in zip(u, v))
            best[distance] = max(best[distance], ha + hb)
        assert best[0] == max(best[:-1]) == 2*m-1 and best[-1] == 2*m
        print("routes, first individual disagreement count for full loss", m, 2*m)


def partitions(groups):
    """Group all individual binary assignments by their marginal counts."""
    out = {}
    for mask in range(1 << len(groups)):
        key = tuple(sum(mask >> i & 1 for i, g in enumerate(groups) if g == j)
                    for j in range(max(groups) + 1))
        out.setdefault(key, []).append(mask)
    return out


def exhaustive(n, nr, nc):
    # A sorted word of cell IDs labels distinct people even within the same cell.
    # Skip empty trailing rows/columns, which occur at the smaller dimensions.
    tables = signatures = tests = pairs = 0
    for word in combinations_with_replacement(range(nr*nc), n):
        row = tuple(k // nc for k in word)
        col = tuple(k % nc for k in word)
        if max(row) != nr-1 or max(col) != nc-1:
            continue
        tables += 1
        table = [[word.count(i*nc+j) for j in range(nc)] for i in range(nr)]
        switch = partitions(row)
        row_mask = [sum(1 << i for i in range(n) if row[i] in group)
                    for group in subsets(nr)]

        def mask(group):
            return row_mask[sum(1 << j for j in group)]

        # For a fixed keeper assignment, maximize hits by trying every switch mask.
        hits = {s: [max((k & m).bit_count() for m in choices) for k in range(1 << n)]
                for s, choices in switch.items()}
        for keep, allowed in partitions(col).items():
            solve = cut_solver(table, keep)
            for a, b in product(switch, repeat=2):
                signatures += 1
                cert = certificate(solve, a, b)
                gap, pm, qm = cert[2], mask(cert[3]), mask(cert[4])
                # Indices 0,1 check either single test, 2 imposes BOTH at once.
                best = [[[-1] * (gap+2) for _ in WEIGHTS] for _ in range(3)]
                for ka, kb in product(allowed, repeat=2):
                    pairs += 1
                    dp = (pm & ka).bit_count() - (pm & kb).bit_count()
                    dq = (qm & kb).bit_count() - (qm & ka).bit_count()
                    for side, delta in enumerate((dp, dq, max(dp, dq))):
                        t = max(delta, 0)
                        if t > gap+1:
                            continue
                        for w, (x, y) in enumerate(WEIGHTS):
                            score = x * hits[a][ka] + y * hits[b][kb]
                            best[side][w][t] = max(score, best[side][w][t])
                for side, group in enumerate(best):
                    for w, (x, y) in enumerate(WEIGHTS):
                        actual = -1
                        for t, score in enumerate(group[w]):
                            actual = max(actual, score)
                            tests += 1
                            assert actual == predicted(cert, t, x, y), (
                                table, keep, a, b, side, t, w, actual, cert)
    print("n rows cols tables signatures keeper-pairs tests", n, nr, nc,
          tables, signatures, pairs, tests)
    return tables, signatures, pairs, tests


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    worked()
    chain()
    counts = [exhaustive(n, r, c) for n in range(1, 5)
              for r in range(1, 4) for c in range(1, 3)]
    print("totals", *(sum(x) for x in zip(*counts)))
