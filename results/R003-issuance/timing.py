# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Author checks for the three-window game. No external inputs."""
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product

ZERO, ONE = F(0), F(1)
NOMINAL = (1, 2, 4)
DEADLINE = {1: 2, 2: 3, 3: 5}
START = tuple((j, tuple(t for t in NOMINAL if t != j)) for j in NOMINAL)
LAMBDA = F(44, 169)
P, Q = F(1, 5), F(27, 125)
R = LAMBDA * Q
X, Y = (R - Q + P) / P, (Q - P) / (1 - P)


def require(ok):
    if not ok:
        raise AssertionError("counterexample")


def weights(u):
    return tuple(z / (1 + u + u*u) for z in (ONE, u, u*u))


def worst_after(t, deadline, queue, lost):
    """Issue now. Try every still-legal suppression until success or deadline."""
    if not queue or t > deadline:
        return False
    if queue[0] > t:
        return worst_after(t + 1, deadline, queue, lost)
    outcomes = [True]  # allow the attempt to succeed
    if not lost:
        outcomes.append(worst_after(t + 1, deadline, queue, True))
    return all(outcomes)


@cache
def policies(t, states, lost):
    """Earlier observable prefix common to states. Never condition on hidden j."""
    # A row gives (omission, issued, timely), separately for each private seed.
    if not states or t > 3:
        return {tuple((j, 0, 0) for j, _ in states)}
    rows = {tuple((j, 1, int(worst_after(t, DEADLINE[t], queue, lost)))
                  for j, queue in states)}
    # Wait, see whether an attempt occurs, then decide whether it fails.
    idle, busy = [], []
    for j, queue in states:
        (busy if queue and queue[0] <= t else idle).append((j, queue))
    left = policies(t + 1, tuple(idle), lost)
    right = set(policies(t + 1, tuple((j, q[1:]) for j, q in busy), lost))
    if not lost:
        right.update(policies(t + 1, tuple(busy), True))
    rows.update(tuple(sorted(l + r)) for l, r in product(left, right))
    return rows


def points(w):
    return {(sum(weight * i for weight, (_, i, _) in zip(w, row)),
             sum(weight * s for weight, (_, _, s) in zip(w, row)))
            for row in policies(1, START, False)}


def mix(a, b, weight):
    return tuple(weight * i + (1 - weight) * j for i, j in zip(a, b))


def cuts(rows, rate):
    """All two-policy mixtures that hit an exact rate."""
    result = {c for r, c in rows if r == rate}
    for l, h in combinations(sorted(rows), 2):
        if l[0] < rate < h[0]:
            result.add(mix(l, h, (h[0] - rate) / (h[0] - l[0]))[1])
    return result


def two_classes(early, rest, p, q, r):
    # Clip the convex hull of the second class *after* allowing randomization.
    cap = (q - p) / (1 - p)
    opt = {(i, j) for i, j in rest if i <= cap}
    opt.add((cap, min(cuts(rest, cap))))
    pooled = {mix(a, b, p) for a, b in product(early, opt)}
    # Only the cheapest point at each pooled rate can affect the minimum.
    by_rate = {}
    for i, j in pooled:
        by_rate[i] = min(j, by_rate.get(i, j))
    return min(cuts(set(by_rate.items()), r)) / r


def bound(p, q, rate, u):
    b = weights(u)[2]
    return u * max(ZERO, rate - b, rate - (q - p) - p*b) / rate


def grid():
    # Compute against legal real-time callers, without the price reduction.
    cases = 0
    for u in (ZERO, F(1, 12), F(1, 3), F(2, 5), F(3, 4), ONE):
        w = weights(u)
        rows = points(w)
        b = w[2]
        require((b, 0) in rows and (1, w[1] + w[2]) in rows)
        for t in range(25):
            z = F(t, 24)
            require(min(cuts(rows, z)) == u * max(ZERO, z - b))
        for i in range(6):
            for j in range(max(1, i), 7):
                p, q = F(i, 6), F(j, 6)
                for lam in (F(1, 8), LAMBDA, F(1, 2), ONE):
                    r = lam * q
                    require(two_classes(rows, rows, p, q, r) == bound(p, q, r, u))
                    cases += 1
    return cases


def common():
    # Four caller choices upper-bound ANY gate with these two prefix rates.
    top = ZERO
    best = []
    late_top = ZERO
    count = 0
    for i in range(40):
        for j in range(i + 1):
            a, b = F(i, 39), F(j, 39)
            rows = {(ZERO, ZERO), (b, ZERO), (a, b), (ONE, a)}
            z = (P * min(cuts(rows, X)) + (1 - P) * min(cuts(rows, Y))) / R
            late = min(Y, b)
            early = (R - (1-P)*late) / P
            late_top = max(late_top, P * min(cuts(rows, early)) / R)
            if z > top:
                top, best = z, []
            if z == top:
                best.append((a, b))
            count += 1
    require(top == late_top == F(175, 1188) and best == [(F(4, 13), F(1, 13))])
    # Small-b branch of the continuous upper bound.
    require((X + F(1, 80))**2 < 4 * F(1, 80))
    require((X + 4*Y + F(1, 40))**2 < 4 * F(1, 40))
    require(max(Y + F(1, 80), F(1, 40)) < F(7, 169))
    print("prefix grid", count, "max", top, "at", best, "last start", late_top)


def slope(z):
    return z*z * (3 + 2*z + z*z) / (1 + z + z*z)**2


def bracket(rate):
    lo, hi = ZERO, ONE
    for _ in range(40):
        mid = (lo + hi) / 2
        if slope(mid) < rate:
            lo = mid
        else:
            hi = mid
    require(slope(lo) <= rate <= slope(hi))
    return lo, hi


def visible():
    lo, hi = bracket(Y)
    # Upper bound with v*y <= hi*y and D(v) >= D(lo).
    lower = two_classes(points(weights(F(1, 3))), points(weights(lo)), P, Q, R)
    upper = (P * F(7, 169) + (1-P)*(hi*Y - lo**3/(1+lo+lo*lo))) / R
    require(F(1635, 10000) < lower <= upper < F(164, 1000))
    require(upper - lower < F(1, 10**11))
    print("visible flag", f"{float(lower):.10f}", f"{float(upper):.10f}")
    z = R / P
    lo, hi = bracket(z)
    # Outside the early class all valid starts are now 3. Check there and retry.
    perfect = {(ZERO, ZERO), (ONE, ONE)}
    lower = two_classes(points(weights(lo)), perfect, P, Q, R)
    upper = hi - lo**3 / (1 + lo + lo*lo) / z
    require(F(2549, 10000) < lower <= upper < F(255, 1000))
    require(upper - lower < F(1, 10**11))
    print("visible flag and last start", f"{float(lower):.10f}", f"{float(upper):.10f}")


if __name__ == "__main__":
    require((X, Y) == (F(34, 169), F(1, 50)))
    require(slope(F(1, 3)) == X and slope(F(2, 5)) == LAMBDA)
    print("distinct outcome rows", len(policies(1, START, False)))
    print("two-class comparisons", grid())
    for p, u, expected in ((ZERO, F(2, 5), ZERO), (P, F(2, 5), F(125, 891)),
                           (P, F(1, 3), F(175, 1188)), (Q, F(2, 5), F(8, 33))):
        rows = points(weights(u))
        value = two_classes(rows, rows, p, Q, R)
        require(value == expected == bound(p, Q, R, u))
        print("p", p, "price", u, "conditional", value)
    common()
    visible()
