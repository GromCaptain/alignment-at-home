# SPDX-License-Identifier: Apache-2.0
"""Durable safety under rolling disclosure. See frontier.md.

The exact LP checker is independent of the constructive schedule. It is
exponential in the block length. Only use it on small fictional ledgers.
"""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import gcd


def plan(n, k, lag):
    """Return optimal safety and independent (length, quota) pieces.

    For zero safety any hard-budget law will do. If a positive answer is
    returned, sample each piece via rolling.schedules and concatenate.
    """
    if n <= 0 or not 0 <= k <= n or lag < 0:
        raise ValueError("invalid length, budget or lag")
    if k * (lag + 1) < n:
        return Q(0), [(n, k)]
    if lag * min(k, n-k) >= n - gcd(n, k):
        return Q(k, n), [(n, k)]
    if 2*k > n:
        raise ValueError("intermediate dense case, use feasibility bounds")
    r = n - lag*k
    j, extra = divmod(k, r)
    return Q(j, lag*j + 1), [(lag*b + 1, b)
                              for b in [j+1]*extra + [j]*(r-extra)]


def _feasible(constraints, count):
    """Rational dual simplex with zero objective and Bland's pivot order.

    Nonnegative variables 0..count-1. Each constraint (a, v) represents
    a + sum(v[i]*x[i]) >= 0. Verify either the primal witness or the
    nonnegative combination of constraints contradicting feasibility.
    """
    rows = {count+i: (c, v.copy()) for i, (c, v) in enumerate(constraints)}

    def add_scaled(target, src, factor):
        for i, x in src.items():
            z = target.get(i, 0) + factor*x
            if z:
                target[i] = z
            else:
                target.pop(i, None)

    while True:
        leave = min((i for i, (a, _) in rows.items() if a < 0), default=None)
        if leave is None:
            x = [rows.get(i, (Q(0),))[0] for i in range(count)]
            assert min(x) >= 0
            assert all(a + sum(x[i]*c for i, c in v.items()) >= 0
                       for a, v in constraints)
            return True
        a, v = rows.pop(leave)
        enter = min((i for i, c in v.items() if c > 0), default=None)
        if enter is None:
            # Move nonbasic slacks to the left. Substitute their original
            # definitions. Negative constant and nonpositive coefficients
            # on original variables contradict the weighted inequalities.
            weights = {i: -c for i, c in v.items() if i >= count}
            if leave >= count:
                weights[leave] = Q(1)
            assert all(w >= 0 for w in weights.values())
            total, terms = Q(0), {}
            for i, w in weights.items():
                c, u = constraints[i-count]
                total += w*c
                add_scaled(terms, u, w)
            assert total < 0 and all(z <= 0 for z in terms.values())
            return False
        pivot = -v.pop(enter)
        v[leave] = Q(-1)
        b, w = a/pivot, {i: c/pivot for i, c in v.items()}
        for i, (c, u) in rows.items():
            if enter in u:
                factor = u.pop(enter)
                add_scaled(u, w, factor)
                rows[i] = c + factor*b, u
        rows[enter] = b, w


def feasible(n, k, lag, target):
    """Is there ANY distribution on k-subsets meeting the conditional floor?"""
    if not isinstance(target, (int, Q)):
        raise TypeError("use an exact target")
    if n <= 0 or not 0 <= k <= n or lag < 0 or not 0 <= target <= 1:
        raise ValueError("invalid problem")
    cols = list(combinations(range(n), k))
    margins = defaultdict(dict)
    for i, row in enumerate(cols):
        for t in range(n):
            key = t, tuple(j for j in row if j < t-lag)
            coeff = Q(int(t in row)) - target
            if coeff:
                margins[key][i] = coeff
    # Homogeneous conditional constraints. Any positive total rescales.
    rows = [(Q(-1), dict.fromkeys(range(len(cols)), Q(1)))]
    rows.extend((Q(0), v) for v in margins.values())
    return _feasible(rows, len(cols))


def bracket(n, k, lag, steps):
    lo, hi = Q(0), Q(k, n)
    if feasible(n, k, lag, hi):
        return hi, hi
    for _ in range(steps):
        mid = (lo + hi)/2
        if feasible(n, k, lag, mid):
            lo = mid
        else:
            hi = mid
    return lo, hi


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so certificates are checked")
    tests = 0
    for n in range(1, 8):
        for k in range(n+1):
            for lag in range(n):
                cap = Q(k, n)
                try:
                    v, _ = plan(n, k, lag)
                except ValueError:
                    assert 2*k > n and not feasible(n, k, lag, cap)
                    tests += 1
                    continue
                assert feasible(n, k, lag, v)
                tests += 1
                if v < cap:
                    assert not feasible(n, k, lag, v + Q(1, 10000))
                    tests += 1
    print("verified primal or dual certificates", tests)
    lo, hi = bracket(3, 2, 1, 24)
    assert lo*lo+lo <= 1 < hi*hi+hi
    print("dense example", lo, hi)
