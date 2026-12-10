# SPDX-License-Identifier: Apache-2.0
"""A continuous-announcement lower certificate. Standard library, integer checks."""

from fractions import Fraction as F
from math import ceil


if not __debug__:
    raise SystemExit("Run without -O so the certificate checks execute.")

START, MID, END = F(2, 27), F(1, 5), F(3, 10)
INFO = 10**14
WEIGHT = 10**10


def rate(q):
    if q <= START:
        return F(".9")
    if q <= MID:
        return F(".9") - F(".6") * (q - START) / (MID - START)
    return F(".3") + 6 * (q - MID)


def barrier(s):
    """Two rates giving exactly zero linked floor in group 0 at s."""
    p = rate(s)
    c = min(F(".01")*s, F(".01") - F(".04")*s)
    needed = F(".12")*s - F(".01")
    equal = needed / (F(".24")*s + c)
    h = p - min(1, max(0, 5 - 20*s)) * (p - equal)
    z = (needed - c*h) / (F(".24")*s)
    assert START < s <= END and F(1, 16) < z <= p and 0 < h <= p
    floor = ((1-s)*F(".01") + s*(F(".24")*z - F(".06") - F(".03")*h - F(".05"))
             + F(".04")*h*min(s, (1-s)/4))
    assert floor == 0
    assert rate(START) <= min(z, h) + 6*(s-START)
    return z, h


def series(n, d, upper):
    """Bound log((1+t)/(1-t)) for t=n/d in [0,1). Return numerator, denominator."""
    assert 0 <= n < d
    a, b = n*n, d*d
    num = 2*n*(105*b**3 + 35*a*b*b + 21*a*a*b + 15*a**3)
    den = 105*d**7
    if upper:
        # Add 2*t**9/(9*(1-t*t)).
        num = 9*(b-a)*num + 210*n**9
        den *= 9*(b-a)
    return num, den


def divergence(p, q, intercept):
    """Upper bound in units 1/INFO for D(p || min(p, intercept - 6q)).

    Keep unreduced integer pairs in the quadratic loop. These calculations
    include no floating point approximations.
    """
    a, b = p
    i, j = q
    k, l = intercept
    c, d = k*j - 6*i*l, l*j
    gap = a*d - b*c
    if gap <= 0:
        return 0
    assert 0 < c < d and 0 < a < b
    x, y = series(gap, a*d+b*c, True)
    u, v = series(gap, (b-a)*d+b*(d-c), False)
    num = INFO*(a*x*v-(b-a)*u*y)
    den = b*y*v
    assert num > 0
    return (num+den-1)//den


def required():
    # Strict lower bound on 0.9 log(19), using 19 = 2^4 * 19/16.
    def lower(t):
        return 2*sum(t**i/i for i in range(1, 32, 2))
    return F(9, 10)*(4*lower(F(1, 3)) + lower(F(3, 35)))


def pack(n, left):
    # Grid of alternative worlds only. The learner may use any real q.
    grid = [MID + (END-MID)*F(i, 30*n-29*i) for i in range(n+1)]
    assert grid[0] == MID and grid[-1] == END
    grid = [MID - F(".015")*F(i, 6*left-5*i) for i in range(left, 0, -1)] + grid
    assert all(x < y for x, y in zip(grid, grid[1:]))
    later = []
    for s in reversed(grid):
        p, q = rate(s).as_integer_ratio(), s.as_integer_ratio()
        z, h = [(v + 6*s).as_integer_ratio() for v in barrier(s)]
        i, j = q

        def upper(a, b):
            # At q=s from the left. Cell masses .48 and .02 are 24/50 and 1/50.
            num = i*(24*divergence(p, q, a) + divergence(p, q, b))
            return (num+50*j-1)//(50*j)

        used = sum(w*upper(a, b) for a, b, w in later)
        own = upper(z, h)
        weight = (WEIGHT*INFO - used)//own
        assert weight >= 0 and used + weight*own <= WEIGHT*INFO
        later.append((z, h, weight))
    total = F(sum(w for _, _, w in later), WEIGHT)
    bound = required()*total
    print("alternatives", len(grid), "total weight", total)
    whole, part = divmod(bound*1000//1, 1000)
    print("strict expected lower bound, rounded down to .001", f"{whole}.{part:03}")
    print("necessary integer horizon", ceil(bound))
    return bound


if __name__ == "__main__":
    pack(1024, 128)
