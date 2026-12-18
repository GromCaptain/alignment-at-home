# SPDX-License-Identifier: Apache-2.0
"""Exact witnesses for R008 r1. Run with python -I -S -B check.py."""
from fractions import Fraction as F
from itertools import combinations
from math import comb


def require(ok):
    if not ok:
        raise ArithmeticError("failed witness")


def C(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def guess(n):
    """Unread count on a clean table under the unconditional optimum."""
    i = next(i for i in range(3, n) if 20*C(i+1, 4) >= C(n, 4))
    p = F(C(n, 4) - 20*C(i, 4), 20*C(i, 3))
    return {u: w for u, w in ((i, 1-p), (i+1, p)) if w}


def room(B, d, v, e):
    return C(B, e) - sum(w*C(u-d, e) for u, w in v.items() if u >= d)


def counts(B, d, v, y, m):
    """Numbers of permutations up to the common factor m!(n-m)!."""
    quick = sum(w*C(u, m) for u, w in v.items() if u >= d)
    bad_quick = quick if m >= 4 else 0
    bad_late = sum(w*C(u, m) for u, w in v.items() if u < d) if m >= 4 else 0
    for e, value in y.items():
        term = value*C(d, m-e)
        quick += term
        if m-e >= 4:
            bad_quick += term
    late = C(B+d, m) - quick
    return quick, late, bad_quick, bad_late


def verify(n, B, rho, v, y):
    d = n-B
    require(0 <= rho < 1 and d >= 4)
    require(sum(v.values()) == 1 and all(3 <= u <= n and x >= 0 for u, x in v.items()))
    require(all(1 <= e <= B and 0 <= t <= room(B, d, v, e) for e, t in y.items()))
    for m in range(n+1):
        q, l, f, g = counts(B, d, v, y, m)
        require(0 <= f <= q and 0 <= g <= l)
        require(20*(f + rho*g) <= q + rho*l and 20*g <= l)
    return n - sum(u*w for u, w in v.items())


def solve(rows):
    """Rational elimination, one RHS column. Witnesses are checked separately."""
    a = [list(map(F, row)) for row in rows]
    for j in range(len(a)):
        i = next(i for i in range(j, len(a)) if a[i][j])
        a[j], a[i] = a[i], a[j]
        a[j] = [t/a[j][j] for t in a[j]]
        for k, row in enumerate(a):
            if k != j and row[j]:
                a[k] = [t-row[j]*x for t, x in zip(row, a[j])]
    return [row[-1] for row in a]


def middle(D, u_fast):
    """Deadline 280, rho=1/D. Search only proposed the supports."""
    n, B, d = 384, 280, 104
    atoms = (103, u_fast)
    totals = range(4, 22)
    hits = range(1, 18)
    edge = range(18, 22)

    def label(m, u):
        return C(u, m)*(19*D+1 if u >= d else 20)

    def coefficient(m, e):
        return C(d, m-e)*(19*D+1 if m-e >= 4 else 1-D)

    rows = [[1, 1] + [0]*len(hits) + [1]]
    for m in totals:
        rows.append([label(m, u) for u in atoms] +
                    [coefficient(m, e) for e in hits] + [C(n, m)])
    solution = solve(rows)
    v = dict(zip(atoms, solution[:2], strict=True))
    y = dict(zip(hits, solution[2:], strict=True))
    upper = verify(n, B, F(1, D), v, y)

    # Tight mass columns at the two atoms, tight hit columns through 17.
    rows = [[0] + [coefficient(m, e) for m in totals] + [0] for e in hits]
    for u in atoms:
        rows.append([1] + [label(m, u) - sum(coefficient(m, e)*C(u-d, e)
                                             for e in edge) for m in totals] + [u])
    lam, *prices = solve(rows)
    z = dict(zip(totals, prices, strict=True))
    w = {e: -sum(z[m]*coefficient(m, e) for m in totals) for e in edge}
    require(min(prices) >= 0 and min(w.values()) >= 0)
    for e in range(1, B+1):
        require(sum(z[m]*coefficient(m, e) for m in totals) + w.get(e, 0) >= 0)
    for u in range(3, n+1):
        require(lam + sum(z[m]*label(m, u) for m in totals)
                + sum(w[e]*C(u-d, e) for e in edge) >= u)
    lower = n - lam - sum(z[m]*C(n, m) for m in totals) - sum(w[e]*C(B, e) for e in edge)
    print("B=280", D, float(lower), float(upper), "fast mass", float(v[u_fast]))
    if D == 10:
        require(F("263.22820") < lower <= upper < F("263.22821"))
        rates = []
        for m in range(4, n+1):
            q, l, f, g = counts(B, d, v, y, m)
            rates.append(((100*f+g)/(100*q+l), m))
        value, m = max(rates)
        require(m == 21 and F(10, 29)-F(1, 10**12) < value <= F(10, 29))
        print("worst after two lights", m, float(value))
    if D == 100:
        require(F("279.18278") < lower <= upper < F("279.18280"))
    if D == 1000:
        require(F("280.81784") < lower <= upper < F("280.81786"))


def rank_example():
    # Enumerate initial hit patterns on 19 errors. The other 365 are in the middle.
    quick = F(0)
    for u, weight in guess(384).items():
        unit = weight / C(384, u)
        total = bad = 0
        multiplicity = [C(365, u-19+i) for i in range(20)]
        for mask in range(1 << 19):
            # One means observed. Bits 15 through 18 represent positions 381..384.
            count = multiplicity[mask.bit_count()]
            total += count
            last = mask.bit_length()
            if last <= 15:
                bill = 384-u + last-mask.bit_count()
            else:
                bill = 384-(19-last)
            fail = 19-last >= 4
            require((bill <= 280) == fail)
            if fail:
                bad += count
        require(total == C(384, u))
        quick += unit*bad
    require(quick == F(1, 20))
    print("rank example, quick iff failure", quick)


def frontier(n, D):
    """Feasibility of the unconditional price when B=n-4 and rho=1/D."""
    v = guess(n)
    B = n-4
    weights = v[max(v)].denominator
    require(min(v) >= 4 and D >= 1 and all((weights*p).denominator == 1 for p in v.values()))
    # Previous y entries have a shared integer scale. Avoid huge gcds.
    scale = weights
    window = [0]*4
    for e in range(B, -1, -1):
        m = e+4
        future = sum(C(4, j)*window[3-j] for j in range(4))
        rhs = scale*C(n, m) + (D-1)*future
        scale *= 19*D+1
        early = sum(int(scale*p)*C(u, m) for u, p in v.items())
        if rhs < early:
            return e
        free = scale*C(B, e) - sum(int(scale*p)*C(u-4, e) for u, p in v.items())
        value = min(free, rhs-early)
        require(free >= 0 and (e != 0 or value == 0))
        window = [value] + [(19*D+1)*x for x in window[:3]]
    return None


def deadlines():
    n = 384
    v = guess(n)
    base = n - sum(u*p for u, p in v.items())
    print("unconditional", float(base))
    require(set(v) == {182, 183})
    for B, k, rho in [(310, 4, F(99, 100)), (360, 5, F(1, 10))]:
        y = {e: room(B, n-B, v, e) for e in range(1, k+1)}
        require(verify(n, B, rho, v, y) == base)
        print("floor attained", B, k, rho)
    B = 309
    y = {e: room(B, n-B, v, e) for e in range(1, 5)}
    f = counts(B, n-B, v, y, 8)[2] / C(n, 8)
    require(f > F(1, 20))
    print("B=309 eight-error obstruction", float(f))
    require(verify(n, 202, F(1, 10), {181: F(1)}, {}) == 203)
    for size, power in [(64, 7), (80, 10), (384, 54)]:
        require(frontier(size, 10**power) is None)
        first = frontier(size, 10**(power+1))
        require(first is not None)
        print("last deadline", size, "passes 10^-", power, "next fails at e", first)


def toy():
    # Compare counts to actual binary strings, including misses after the first look.
    n, B = 12, 7
    d = n-B
    v = {4: F(1, 3), 7: F(2, 3)}
    prob = {1: F(1, 2), 2: F(1), 3: F(1, 7)}
    y = {e: p*room(B, d, v, e) for e, p in prob.items()}
    for m in range(n+1):
        q = l = f = g = F(0)
        for errors in combinations(range(n), m):
            e = sum(i < B for i in errors)
            for u, mass in v.items():
                if all(i >= n-u for i in errors):
                    if u >= d:
                        q += mass
                        f += mass*(m >= 4)
                    else:
                        l += mass
                        g += mass*(m >= 4)
                else:
                    part = mass*prob.get(e, 0)
                    q += part
                    f += part*(m-e >= 4)
                    l += mass-part
        require((q, l, f, g) == counts(B, d, v, y, m))
    print("toy counts agree on all", 2**n, "strings")


if __name__ == "__main__":
    toy()
    rank_example()
    deadlines()
    middle(10, 134)
    middle(100, 136)
    middle(1000, 136)
