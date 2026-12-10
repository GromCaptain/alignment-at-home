# SPDX-License-Identifier: Apache-2.0
"""Certify the minimum number of histories in horizon.md. Python 3.10+."""

from fractions import Fraction as F
from math import comb

if not __debug__:
    raise SystemExit("Run without -O so the certificate checks execute.")

UNIT = 10**32
SLOPE_UNIT = 10**12
NULL = F(11, 18)
# refusal, cap, slope numerator, anchor (eligible, ones), tie per mille,
# dual price numerator over 10**9
DESIGNS = (
    (F(0), 166619, 630697033660, 1660, 1047, 420, 1007196421),
    (F(".04"), 485318, 622601120033, 4812, 2996, 563, 1004238454),
)


def pass_per_mille(design, eligible, ones):
    """Use a fresh uniform draw from 1..1000 and pass up to this number."""
    _, cap, slope, k0, y0, tie, _ = design
    if not 0 <= ones <= eligible <= cap:
        raise ValueError("invalid counts")
    delta = (ones-y0)*SLOPE_UNIT - (eligible-k0)*slope
    return 1000 if delta > 0 else 0 if delta < 0 else tie


def seeds(n, a, b):
    """Lower masses at one central cell per retained row, in UNITs.

    b is the denominator of the eligible success probability a/b.
    Adjacent row seeds differ by one newly eligible history. Their exact
    ratio uses which of the two eligible cells gets that history.
    """
    def center(k):
        return (k+1)*a//b

    def up(k):
        # Ratio from row k's center to row k+1's center.
        y = center(k+1)
        if y == center(k)+1:
            return (n-k)*a, 99*b*y
        return (n-k)*(b-a), 99*b*(k+1-y)

    k0 = (n+1)//100
    y0 = center(k0)
    mass = (UNIT*comb(n, k0)*99**(n-k0)*comb(k0, y0)
            * a**y0*(b-a)**(k0-y0)) // (100**n*b**k0)
    rows = {k0: (y0, mass)}
    w = mass
    for k in range(k0, n):
        num, den = up(k)
        w = w*num//den
        if not w:
            break
        rows[k+1] = (center(k+1), w)
    w = mass
    for k in range(k0-1, -1, -1):
        num, den = up(k)
        w = w*den//num
        if not w:
            break
        rows[k] = (center(k), w)
    return rows


def row(k, seed, a, b):
    """Joint lower masses at each retained number of ones in this row."""
    if seed is None:
        return {}
    y0, w = seed
    cells = {y0: w}
    for y in range(y0, k):
        w = w*(k-y)*a//((y+1)*(b-a))
        if not w:
            break
        cells[y+1] = w
    w = seed[1]
    for y in range(y0, 0, -1):
        w = w*y*(b-a)//((k+1-y)*a)
        if not w:
            break
        cells[y-1] = w
    return cells


def enclose(design, n):
    """Bound size and power of our test, and power of ANY size-.05 test."""
    v, cap, _, _, _, _, price = design
    assert n <= cap
    plan = F(1, 4)+F(2, 5)*(1-v)
    assert plan > NULL and price >= 0
    a, b = plan.as_integer_ratio()
    c, d = NULL.as_integer_ratio()
    P, Q = seeds(n, a, b), seeds(n, c, d)
    sp = sq = accepted_p = accepted_q = excess = 0
    for k in P.keys() | Q.keys():
        p = row(k, P.get(k), a, b)
        q = row(k, Q.get(k), c, d)
        sp += sum(p.values())
        sq += sum(q.values())
        for y in p.keys() | q.keys():
            x, z = p.get(y, 0), q.get(y, 0)
            excess += max(0, 10**9*x-price*z)
            coin = pass_per_mille(design, k, y)
            accepted_p += x*coin
            accepted_q += z*coin
    # Charge all omitted and rounded mass, including unvisited rows.
    dp, dq = UNIT-sp, UNIT-sq
    assert 0 <= dp < UNIT//10**18 and 0 <= dq < UNIT//10**18
    size_upper = F(accepted_q+1000*dq, 1000*UNIT)
    power_lower = F(accepted_p, 1000*UNIT)
    optimum_upper = F(price, 20*10**9)+F(excess+10**9*dp, UNIT*10**9)
    return size_upper, power_lower, optimum_upper


def check(design):
    v, n = design[:2]
    before = enclose(design, n-1)[2]
    size, power, upper = enclose(design, n)
    assert before < F(".95") <= power <= upper and size <= F(".05")
    # Also verify the outward decimal enclosures in the note.
    bounds = ((".0499999947", ".9500003385", ".9499993221") if not v else
              (".0499999997", ".9500002459", ".9499998960"))
    assert size <= F(bounds[0]) and power >= F(bounds[1]) and before <= F(bounds[2])
    print("Refusal", v, "minimum history cap", n)
    print("Previous optimum at most %.12f" % float(before))
    print("Size at most %.12f, power at least %.12f (rounded)" %
          (float(size), float(power)))


if __name__ == "__main__":
    for design in DESIGNS:
        check(design)
