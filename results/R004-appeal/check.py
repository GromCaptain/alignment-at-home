# SPDX-License-Identifier: Apache-2.0
"""Exact author checks for the shared-hour example. Run without -O."""
from fractions import Fraction as F
from itertools import combinations, product
from math import prod


ROWS = tuple(product(range(2), repeat=3))  # plain, highlighted, private
PAIRS = tuple(combinations(range(3), 2))
ZERO, ONE, HALF = F(0), F(1), F(1, 2)


def law(t):
    """Mix two parity tables with two fixed rows of mass 1/10 each."""
    return {r: (t if sum(r) % 2 else 1 - t) / 5 + F(r in ((0, 1, 1), (1, 0, 0)), 10)
            for r in ROWS}


def projections(counts):
    return tuple(tuple(sum(w for r, w in counts.items() if (r[i], r[j]) == key)
                       for key in product(range(2), repeat=2)) for i, j in PAIRS)


def check_tables():
    # Construct every 20-case table with the first observed pair. Retain the
    # other two projections. No parity restriction in this enumeration.
    target = ((4, 6, 6, 4), (4, 6, 6, 4), (6, 4, 4, 6))
    matches = []
    for splits in product(*(range(n + 1) for n in target[0])):
        cells = [v for k, n in zip(splits, target[0]) for v in (k, n - k)]
        counts = dict(zip(ROWS, cells))
        if projections(counts) == target:
            matches.append(counts)
    assert len(matches) == 5
    assert all({r: 20 * w for r, w in law(F(i, 4)).items()} in matches for i in range(5))
    print("20-case tables:", len(matches), "new losses (holder, applicant):",
          sorted((c[0, 1, 0], c[1, 0, 1]) for c in matches))


def replay(t, route, ask, names="AB"):
    """route = probability of highlighting. ask[display][reply] = appeal rate."""
    applicant, holder = names
    served, errors, lost, blocked, forms = [ZERO] * 5
    for (n, p, y), w in law(t).items():
        for display, (reply, chance) in enumerate(((n, 1 - route), (p, route))):
            a = ask[display][reply]
            assert 0 <= a <= 1 and 0 <= chance <= 1
            for form, weight in ((False, 1 - a), (True, a)):
                mass = w * chance * weight
                recipient = names[1 - (y if form else reply)]
                right = names[1 - y]
                served += mass
                errors += mass * (recipient != right)
                lost += mass * (recipient == applicant and right == holder and n == y)
                blocked += mass * (recipient == holder and right == applicant and n == y)
                forms += mass * form
    assert served == 1
    return errors, lost, blocked, forms


def intersection(rows):
    # Three active constraints. Discard singular triples.
    a = [list(map(F, row)) for row in rows]
    for i in range(3):
        j = next((j for j in range(i, 3) if a[j][i]), None)
        if j is None:
            return None
        a[i], a[j] = a[j], a[i]
        a[i] = [v / a[i][i] for v in a[i]]
        for j in range(3):
            if j != i:
                a[j] = [x - a[j][i] * y for x, y in zip(a[j], a[i])]
    return tuple(row[-1] for row in a)


def optimum(lo, hi):
    # Variables n, q0, q1 as in the note. Each row is lhs <= last entry.
    constraints = [(-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, 0),
                   (1, 1, 0, 1), (1, 0, 1, 1), (3, 1, 1, 1),
                   (0, 4 * (1 - lo), 0, 1), (0, 0, 4 * hi, 1)]
    costs = []
    for basis in combinations(constraints, 3):
        point = intersection(basis)
        if point is None:
            continue
        n, q0, q1 = point
        if all(a*n + b*q0 + c*q1 <= d for a, b, c, d in constraints):
            costs.append(1 - n - (q0 + q1) / 2)
    return min(costs)


def check_policies():
    no = (ZERO, ZERO)
    never = (no, no)
    both = (ONE, ONE)
    assert optimum(ZERO, ONE) == F(7, 12)
    for i in range(21):
        t = F(i, 20)
        assert optimum(t, t) == HALF
        for names in ("AB", "BA"):
            assert replay(t, ZERO, never, names) == (F(3, 5), ZERO, ZERO, ZERO)
            assert replay(t, ONE, never, names) == (F(2, 5), t/5, (1-t)/5, ZERO)
            assert replay(t, ONE, (both, both), names) == (ZERO, ZERO, ZERO, ONE)
            # Use plain 1/6 of the time. On the other 5/6 ask with probability 7/10.
            robust = replay(t, F(5, 6), (no, (F(7, 10),) * 2), names)
            assert robust == (F(1, 5), t/20, (1-t)/20, F(7, 12))
            informed = replay(t, ONE, (no, (1-t, t)), names)
            assert informed == (F(1, 5), t*(1-t)/5, t*(1-t)/5, HALF)
    print("Minimum expected forms: all tables 7/12, known table 1/2 (21 points)")
    print("Replay: 5 policies x 21 points x 2 name orders passed")


def slope(n):
    # Max derivative over every randomized statistic in [0,1] at t = 1/2.
    total = ZERO
    low, high, mid = law(ZERO), law(ONE), law(HALF)
    for sample in product(ROWS, repeat=n):
        derivative = sum((high[r] - low[r]) *
                         prod(mid[s] for j, s in enumerate(sample) if j != i)
                         for i, r in enumerate(sample))
        total += max(ZERO, derivative)
    return total


def pooled(t):
    weights = law(t)
    mean = ZERO
    for sample in product(ROWS, repeat=3):
        odds = sum(sum(row) % 2 for row in sample)
        keep = (F(odds, 3) + (odds >= 2)) / 2
        mean += prod(weights[r] for r in sample) * keep
    return mean


def check_learning():
    assert [slope(n) for n in range(3)] == [ZERO, F(4, 5), F(23, 25)]
    for i in range(5):  # Both expressions have degree at most three.
        t = F(i, 4)
        m = pooled(t)
        assert m == t - F(64, 125) * (t - HALF)**3
        assert max(t * (1 - m), (1 - t) * m) <= F(1, 4)
    print("Derivative ceilings (0, 1, 2 triples): 0, 4/5, 23/25")
    print("Pooled rule: 512 ordered triples at each of 5 points, cubic verified")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    check_tables()
    check_policies()
    check_learning()
