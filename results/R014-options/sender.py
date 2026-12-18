# SPDX-License-Identifier: Apache-2.0
"""R014 r1. What does the allocator learn from a sender who sees only q?"""

from fractions import Fraction as F
from itertools import combinations as choose
from math import comb

V = frozenset(range(16))
NONE = 16
TARGET = F(13, 16)


def block(t, n):
    """Mean fraction of two destinations in a random t-set, preferring it."""
    return sum(F(comb(n, j) * comb(16 - n, t - j), comb(16, t)) * min(2, j)
               for j in range(min(t, n) + 1)) / 2


def binary(t, n):
    # Mark t slots, report membership, prefer the opposite side.
    return block(t, n) + block(16 - t, n) - 1, F(t * (16 - t), 120)


def many(t, n):
    # Report a t-set missing q, prefer the reported set.
    return 1 - F(16, 16 - t) * (1 - block(t, n)), F(t, 15)


def mixture(curve, weight, n):
    low, high = curve(2, n), curve(3, n)
    return tuple(a + weight * (b - a) for a, b in zip(low, high))


def bounds():
    for curve, limit, weight, price in [
        (binary, 8, F(7, 11), F(7, 24)),
        (many, 15, F(19, 24), F(67, 360)),
    ]:
        x, y = curve(2, 11)
        u, v = curve(3, 11)
        slope = (v - y) / (u - x)
        assert slope > 0
        tight = []
        for t in range(limit + 1):
            gain, cost = curve(t, 11)
            slack = cost - price - slope * (gain - TARGET)
            assert slack >= 0
            if slack == 0:
                tight.append(t)
        assert tight == [2, 3]
        assert mixture(curve, weight, 11) == (TARGET, price)
        print(curve.__name__, "slope", slope, "tight", tight, "TV", price)
    assert binary(7, 11) == (1, F(21, 40))
    assert F(1 + TARGET, 1 - TARGET) == F(29, 3)
    assert TARGET * binary(7, 11)[1] == F(273, 640)


def likelihood():
    scores = [((16 - t) * (many(t, 11)[0] - TARGET), t) for t in range(1, 16)]
    best, size = max(scores)
    limit = 1 + 16 * TARGET / best
    assert (size, limit) == (5, F(21779, 2851))
    over = (16 - size) * (limit - 1)
    weight = over / (16 + over)
    assert weight * many(size, 11)[1] == F(13013, 47592)
    # A query appears in comb(15,4) reports. The others have larger weight.
    z = comb(15, 4) + comb(15, 5) * limit
    assert (limit - 1) * comb(15, 5) / z == weight
    assert (limit - 1) * comb(14, 4) / z == weight * many(size, 11)[1]
    return tuple(weight * many(size, n)[0] for n in (11, 12, 13))


def pair_counts(pool, marked, prefer):
    """Number of marked slots required in a pair and count of legal pairs."""
    i, j = len(pool & marked), len(pool - marked)
    k = min(i, 2) if prefer else max(0, 2 - j)
    return k, comb(i, k) * comb(j, 2 - k)


def direct(t, n, curve):
    # Enumerate masks for q=0 in the pool and count hits without using block().
    pool = set(range(n))
    total = hit = 0
    for row in choose(V, t):
        marked = set(row)
        if curve is many and 0 in marked:
            continue
        k, size = pair_counts(pool, marked, 0 not in marked)
        count = sum((0 in marked) + (i in marked) == k for i in pool - {0})
        hit += F(count, size)
        total += 1
    assert total == comb(15 if curve is many else 16, t)
    assert 1 - n * hit / (2 * total) == curve(t, n)[0]


def small_alphabet(seven):
    # Scaled deficits. Every vertex must receive one unit.
    cols = [[F(int(3*j <= q < 3*j+3)) for q in range(16)] for j in range(4)]
    if seven:
        for i in (12, 13, 14):
            cols.append([F(1, 3) if q == 15 else F(1, 2) if 12 <= q < 15 and q != i
                         else F(0) for q in range(16)])
    else:
        for i in (12, 14):
            cols.append([F(int(q in (i, i+1))) for q in range(16)])
    assert all(sum(col[q] for col in cols) == 1 for q in V)
    den = sum(map(max, cols)) - 1
    laws = [[(max(col) - col[q]) / den for q in range(16)] for col in cols]
    assert all(sum(row[q] for row in laws) == 1 for q in V)
    cost = sum(abs(row[i] - row[j]) for row in laws for i, j in choose(V, 2)) / 240
    gains = []
    for n in (11, 12, 13):
        # For each possible pool and message choose its two least likely queries.
        hits = sum(sum(sorted(row[q] for q in pool)[:2])
                   for pool in choose(V, n) for row in laws)
        gains.append(1 - hits / (2 * comb(16, n)))
    return gains + [cost]


def alphabet():
    six, seven = small_alphabet(False), small_alphabet(True)
    for result, weight in [(six, F(13, 20)), (seven, F(65, 72))]:
        assert result == [mixture(many, weight, n)[0] for n in (11, 12, 13)] + [
            mixture(many, weight, 11)[1]]
    blended = [(40*a + 51*b) / 91 for a, b in zip(six, seven)]
    assert blended == [mixture(many, F(19, 24), n)[0] for n in (11, 12, 13)] + [F(67, 360)]
    print("seven messages", *blended)


def outside(gains):
    """Exact overlap of the two visible layouts, including absent claims."""
    def conditional(a, b, q, c, d, r, inside):
        # X has size three. Only membership of the named slots matters.
        x = inside | frozenset(sorted(V - {a, b, c, d, q, r})[:3-len(inside)])
        common = V - x - {a, b, c, d}
        extra = common - {q, r}

        def mass(h, i, j, pair):
            pool = V - x - {h, i}
            n = len(pool)
            gain = gains[n] if j in pool else F(0)
            weight = 1 - gain if j in pair else 1 + 2 * gain / (n - 2)
            return F(weight, comb(len(V - {h}), 3) * len(x - {i}) * comb(n, 2))

        result = 0
        for k in range(3):
            for named in choose(common & {q, r}, k):
                result += comb(len(extra), 2-k) * min(
                    mass(a, b, q, named), mass(c, d, r, named))
        return len(x - {b, d}) * result

    def tv(a, b, q, c, d, r):
        tags = {b, d, q, r} - {a, c, NONE}
        other = V - tags - {a, c}
        overlap = sum(comb(len(other), 3-k) *
                      conditional(a, b, q, c, d, r, frozenset(row))
                      for k in range(4) for row in choose(tags, k))
        return 1 - overlap

    names = [0, 1, 2, 3, 4, NONE]
    cases = [(a, b) for a in names for b in names if a != b or a == NONE]
    same = [tv(a, b, 0, c, d, 0) for (a, b), (c, d) in choose(cases, 2)
            if a == c or b == d or 0 in (a, c)]
    changed = [tv(a, b, 0, a, d, 1) for a, b in cases for c, d in cases if a == c]
    assert (len(same), len(changed)) == (239, 161)
    assert tv(0, 1, 0, 2, 3, 0) == (234 - 8 * gains[11]) / 455
    return max(same), max(changed)


def visible(t):
    # Fix (a,b)=(0,1), (c,d)=(2,3), q=0. The observer sees the mask.
    overlap = 0
    for u in range(3):
        for inside in choose([1, 3], u):
            x = set(inside) | set(range(4, 7-u))
            left, right = V - x - {0, 1}, V - x - {2, 3}
            weight = comb(12, 3-u) * len(x - {1, 3})
            for row in choose(V, t):
                marked = set(row)
                k, p = pair_counts(left, marked, 0 not in marked)
                j, s = pair_counts(right, marked, 0 not in marked)
                if k == j:
                    both = left & right
                    count = comb(len(both & marked), k) * comb(len(both - marked), 2-k)
                    overlap += F(weight * count, max(p * len(x - {1}), s * len(x - {3})))
    return 1 - overlap / (455 * comb(16, t))


def relaxed():
    # Keep everything on a miss, keep one on a hit. Non-disjoint comparisons
    # already have enough common unchanged layouts.
    base = (comb(12, 3) + 12 * F(comb(11, 2), 2 * comb(12, 2))) / 455
    assert base == F(225, 455) < F(1, 2) < F(comb(13, 3), 560)
    for curve, bound in [(binary, F(7, 24)), (many, F(67, 360))]:
        gain, cost = curve(4, 11)
        same, changed = outside({n: curve(4, n)[0] for n in (11, 12, 13)})
        assert max(same, changed) == (234 - 8 * gain) / 455
        upper = (5 * (1 - base) + 11 * same) / 16
        price = 11 * cost / 16
        print("relaxed", curve.__name__, "outside at most", upper, "internal", price)
        assert upper < F(1, 2) and price < bound


if __name__ == "__main__":
    bounds()
    for n in (11, 12, 13):
        for t in (2, 3, 4, 5, 7):
            for curve in (binary, many):
                direct(t, n, curve)
    plans = {
        "no signal": (F(0),) * 3,
        "exclude": (F(1),) * 3,
        "noisy": (TARGET,) * 3,
        "weighted": likelihood(),
        "one bit": tuple(mixture(binary, F(7, 11), n)[0] for n in (11, 12, 13)),
        "larger": tuple(mixture(many, F(19, 24), n)[0] for n in (11, 12, 13)),
    }
    expected = {
        "no signal": (F(18, 35), F(17, 70)),
        "exclude": (F(226, 455), F(538, 1365)),
        "noisy": (F(1, 2), F(2273, 6240)),
        "weighted": (F(1, 2), F(1315597, 3609060)),
        "one bit": (F(1, 2), F(6773, 18480)),
        "larger": (F(1, 2), F(48605, 132496)),
    }
    for name, row in plans.items():
        same, changed = outside(dict(zip((11, 12, 13), row)))
        print(name, "gains", *row, "outside", same, changed)
        assert (same, changed) == expected[name]
    public = (4 * visible(2) + 7 * visible(3)) / 11
    print("visible mask", public)
    assert public == F(2389, 4200) > F(1, 2)
    alphabet()
    relaxed()
