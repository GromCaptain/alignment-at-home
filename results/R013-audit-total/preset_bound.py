# SPDX-License-Identifier: Apache-2.0
"""R013. Lower bounds on preselected sets. Charge columns Q=7,9. Q=8 is free."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

Q = (7, 8, 9)
A = """1222 1 1
1322 -4 4
1332 -1 -1"""
B = """2223 32 28
3212 279 -168
2213 0 -168
2212 0 126
3312 -93 -93
3221 93 -56
3220 116 0
2222 0 -42
3222 0 42
3211 -93 -93
3311 31 31
2221 0 28"""


def verify(known, data):
    groups = defaultdict(list)
    for x in range(1 << 16):
        t = x.bit_count()
        if t in Q:
            p = tuple(((x >> i) & 15).bit_count() for i in range(0, 16, 4))
            yes = sum(max(n, 4-n) for n in p) > 10
            if data == A:
                key = (p[0], *sorted(p[1:], reverse=True))
            elif x & known == 0:
                key = (*sorted(p[:3], reverse=True), p[3])
            else:
                key = None
            groups[key].append((x, yes))
    boards = dict(item for g in groups.values() for item in g)
    assert len(boards) == 35750
    weights = defaultdict(Counter)
    for line in data.splitlines():
        p, a, b = line.split()
        group = groups[tuple(map(int, p))]
        assert group
        for x, _ in group:
            for q, w in [(7, int(a)), (9, int(b))]:
                weights[x][q] += Fraction(w, len(group))
                weights[x ^ 65535][16-q] += Fraction(w, len(group))
    totals = Counter()
    for x, row in weights.items():
        for q, w in row.items():
            totals[x.bit_count(), q] += w
    assert not any(totals.values())

    results = Counter()
    for i, j in combinations(range(16), 2):
        holes = (1 << i) | (1 << j)
        if holes & known:
            continue

        def compatible(x):
            return [y for y in (x, x ^ (1 << i), x ^ (1 << j), x ^ holes) if y in boards]

        if i//4 != j//4:
            assert any(y.bit_count() == x.bit_count() and boards[y] != boards[x]
                       for x in boards for y in compatible(x))
            results["impossible"] += 1
            continue
        cost = 0
        for prefix in {x & ~holes for x in weights}:
            xs = compatible(prefix)

            def legal(q):
                return all(len({boards[x] for x in xs if (x.bit_count() == q) == reply}) <= 1
                           for reply in (False, True))

            cost += min(sum(weights.get(x, {}).get(q, 0) for x in xs) for q in Q if legal(q))
        assert cost > 0
        results[str(cost)] += 1
    print(dict(results))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    verify(7, A)
    verify(273, B)
