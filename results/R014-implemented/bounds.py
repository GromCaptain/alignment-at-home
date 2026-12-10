# SPDX-License-Identifier: Apache-2.0
"""Sharp binary contrasts from a randomized log. Use fractions or integers."""
from fractions import Fraction as F
from itertools import product


def interval(m, b, a, k):
    """Unnormalized masses. Y=B has mass b. A and B execute on masses a,k."""
    if min(b, m-b, a, k, m-a-k) < 0:
        raise ValueError("inconsistent masses")
    return max(0, k-b, a+b-m), min(a+k, b+k, m-b+a)


def witness(m, b, a, k, upper):
    """Allocate Y=B to A, B and other. Reverse priority for the lower bound."""
    lo, hi = interval(m, b, a, k)
    u = min(a, b) if upper else max(0, b-m+a)
    v = max(0, b-m+k) if upper else min(k, b)
    w = b-u-v
    assert 0 <= w <= m-a-k and u+k-v == (hi if upper else lo)
    return u, v, w


def local(row, b):
    """Worst signed mismatch contribution, conditional only on a fixed B mass."""
    m, terms = row
    return sum(weight * interval(m, b, a, k)[int(weight >= 0)]
               for weight, a, k in terms)


def knots(row):
    m, terms = row
    points = {F(0), F(m)}
    for weight, a, k in terms:
        interval(m, 0, a, k)
        points.update((F(a), F(m-k)) if weight >= 0 else (F(k), F(m-a)))
    return sorted(points)


def worst(rows, b, certificate=False):
    """One pre-assignment stratum. Return sharp upper contrast and attaining split.

    Each row is (ordinary context mass, [(signed route weight, A mass, B mass),...]).
    Route outcome masses include context mass but exclude assignment probability.
    Outcomes of different routes may be coupled freely given context and Y.
    """
    if any(m < 0 for m, _ in rows) or not 0 <= b <= sum(m for m, _ in rows):
        raise ValueError("inconsistent stratum")
    segments = []
    for i, row in enumerate(rows):
        grid = knots(row)
        slopes = []
        for left, right in zip(grid, grid[1:]):
            slope = F(local(row, right)-local(row, left), right-left)
            slopes.append(slope)
            segments.append((-slope, i, left, right))
        assert slopes == sorted(slopes, reverse=True)
    split = [F(0)]*len(rows)
    remaining = b
    for _, i, left, right in sorted(segments):
        if not remaining:
            break
        assert split[i] == left
        step = min(remaining, right-left)
        split[i] += step
        remaining -= step
    assert remaining == 0
    value = sum(local(row, u) for row, u in zip(rows, split))
    # A common supporting slope certifies the upper bound even at ties.
    price = next((-s for s,i,l,r in sorted(segments) if split[i] < r),
                 min((-s for s,*_ in segments), default=0))
    assert value == price*b + sum(
        max(local(row, u)-price*u for u in knots(row)) for row in rows)
    for (m, terms), u in zip(rows, split):
        for weight, a, k in terms:
            witness(m, u, a, k, weight >= 0)
    if certificate:
        return value, split, price
    return value, split


def observable(rows, b):
    """Construct an attaining linear upper bound from observable masses.

    Per context return coefficients on m and on each route's (a,k).
    The common price multiplies the stratum's protected B mass.
    """
    value, split, price = worst(rows, b, certificate=True)
    result = []
    for (m, terms), u in zip(rows, split):
        # Coefficients in order (latent B, m, a, k).
        plus = [(0,0,1,1), (1,0,0,1), (-1,1,1,0)]
        minus = [(0,0,0,0), (1,0,0,-1), (-1,1,-1,0)]
        extremes = []
        for weight, a, k in terms:
            forms = plus if weight>=0 else minus
            def at(t):
                return t[0]*u+t[1]*m+t[2]*a+t[3]*k
            active = sorted(t for t in forms if at(t)==min(map(at,forms)))
            extremes.append((abs(weight),active[0],active[-1]))
        low = sum(w*l[0] for w,l,h in extremes)
        high = sum(w*h[0] for w,l,h in extremes)
        # At zero the price can exceed the largest slope. At m it may
        # fall below the smallest. Compensate with u<=m or u>=0.
        t = min(high,max(low,price))
        assert t==price or (u==0 and t<price) or (u==m and t>price)
        q = F(t-low,high-low) if high>low else F(0)
        coeff = [[w*((1-q)*a+q*b1) for a,b1 in zip(l,h)] for w,l,h in extremes]
        assert sum(c[0] for c in coeff)==t
        cm = max(0,t-price)+sum(c[1] for c in coeff)
        result.append((cm,[(c[2],c[3]) for c in coeff]))
    total = price*b
    for (m,terms),(cm,weights) in zip(rows,result):
        total += cm*m+sum(ca*a+ck*k for (_,a,k),(ca,ck) in zip(terms,weights))
    assert total==value
    return price, result


def checks():
    # Integral transportation tables: enumerate all allocations without formulas.
    count = 0
    for m in range(9):
        for b, a, k in product(range(m+1), repeat=3):
            if a+k > m:
                continue
            possible = {u+k-v for u in range(a+1) for v in range(k+1)
                        if 0 <= b-u-v <= m-a-k}
            lo, hi = interval(m, b, a, k)
            assert (min(possible), max(possible)) == (lo, hi)
            if (m,b,a,k) == (2,1,1,1):
                assert possible == {0,2}  # Intermediate masses need divisibility.
            for upper in (False, True):
                witness(m, b, a, k, upper)
            count += 1
    print(count, "integer tables checked")
    # Include signed policy contrasts, unequal weights, an empty cell and ties.
    count = 0
    for signs in product((-1, 0, 1), repeat=3):
        rows = [(0, []), (5, [(signs[0], 2, 1), (F(signs[1], 3), 0, 4)]),
                (4, [(signs[2], 1, 3)]), (3, [(F(-1, 2), 1, 1)])]
        for b in range(13):
            value, _ = worst(rows, b)
            observable(rows,b)
            brute = max(sum(local(row, u) for row, u in zip(rows, split))
                        for split in product(*(range(m+1) for m,_ in rows))
                        if sum(split) == b)
            assert value == brute
            count += 1
    print(count, "signed allocation checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    checks()
