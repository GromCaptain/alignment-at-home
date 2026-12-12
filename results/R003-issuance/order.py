# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Rational checks for order.md. No search over gate policies."""
from fractions import Fraction as Q
from itertools import product
from math import ceil, floor

s, d = Q(4, 5), Q(1, 5)
Z, T = Q(1188, 4225), Q(7, 169)
THIRD = Q(1, 3)


def check(test):
    if not test:
        raise AssertionError("certificate failed")


def optimum(a, e):
    """Bound max_v [v Z - a D3(v) - e D2(v)] with increasing cost."""
    def derivative(v):
        return (a*v*v*(3+2*v+v*v)/(1+v+v*v)**2
                + e*v*(2+v)/(1+v)**2)

    lo, hi = Q(0), THIRD
    check(a >= 2*s and e >= 0 and derivative(lo) < Z < derivative(hi))
    for _ in range(64):
        v = (lo+hi)/2
        if derivative(v) < Z:
            lo = v
        else:
            hi = v
    check(derivative(lo) <= Z <= derivative(hi))
    cost = a*lo**3/(1+lo+lo*lo) + e*lo**2/(1+lo)
    return lo*Z-cost, hi*Z-cost


def threshold(label, coefficient):
    def at(e):
        return optimum(coefficient(e), e)

    left, right = Q(0), d
    for _ in range(40):
        e = (left+right)/2
        lower, upper = at(e)
        if lower > T:
            left = e
        elif upper < T:
            right = e
        else:
            raise AssertionError("refine inner bracket")
    check(at(left)[0] > T > at(right)[1])
    # Round OUTWARD to ten decimal places in all-episode units.
    scale = 10**10
    low = floor(left/5*scale)
    high = ceil(right/5*scale)
    check(high-low == 1)
    print(label, f"0.{low:010}", f"0.{high:010}")
    return Q(low, scale), Q(high, scale)


LOW, HIGH = Q("0.1914020635"), Q("0.1914020640")
A, B, C = map(Q, ("0.2400462564643176", "0.0488692040743097", "0.2011551338561640"))
U, V = map(Q, ("0.2516265680040811", "0.2518075065402562"))


def minimum(poly, lo, hi):
    """Minimum of a polynomial of degree at most two on a closed interval."""
    check(lo < hi)
    mid = (lo + hi) / 2
    left, right, center = poly(lo), poly(hi), poly(mid)
    # Write it as center + p*t + q*t^2 on [-1, 1].
    p, q = (right - left) / 2, (right + left) / 2 - center
    if q > 0 and abs(p) < 2 * q:
        return center - p**2 / (4 * q)
    return min(left, right)


def certify(a, b, c, lo, hi, data):
    """data(n) returns p, price numerator and denominator, required height.
    All are affine in n. Clear the denominator before minimizing each margin.
    """
    check(0 < b < a < 1 and 0 < c < 1)
    for n in (lo, hi):
        p, w, r, _ = data(n)
        check(0 <= p <= s and 0 <= n <= d and 0 < r*T/Z < w < r)

    def margin(n, i, j, k):
        p, w, r, target = data(n)

        def rows(x, y, mass=1):
            return w*y, w*x-r*y, mass*w-r*x

        yes, no = rows(a, b), rows(c, 0)
        hidden = rows((s-p)*a+(d-n)*c, (s-p)*b, 1-p-n)
        return w*(Z-s*b) - p*yes[i] - n*no[j] - hidden[k] - r*target

    least = min(minimum(lambda n: margin(n, i, j, k), lo, hi)
                for i, j, k in product(range(3), repeat=3))
    check(least > 0)
    print("minimum cleared margin", f"{float(least):.5g}")


def witnesses():
    cut = LOW - Q("0.002")
    certify(A, B, C, 0, cut, lambda n: (LOW-n, U, 1, T))
    certify(A, B, C, cut, LOW,
            lambda n: (LOW-n, U+(V-U)*(n-cut)/(LOW-cut), 1, T))

    # Only the disclosure budget is pooled.
    u = Q("0.2409")
    t = u*u/(1+u+u*u)
    first, c = u*(1-t), Q("0.20094570")
    a, b = (first-d*c)/s, t/s
    for full in (False, True):
        def data(n):
            p = d-n if full else 0
            target = T + Q("0.040387")*(Q("0.1186")-n-p)
            return p, first-n*c, 1-t-n, target

        certify(a, b, c, 0, d, data)


def exclude():
    """No improvement even with different prices for the two end rules."""
    e, v = HIGH, V
    h, f = 1-e, s-e
    b0 = (Z - T/v - e*v/(1+v)) / (2*s)
    slope = (T/v**2 - e/(1+v)**2) / (2*s)
    check(e/8 < T and slope > 0)
    j, k = h*(1-Z/s), 2*h-f
    at_b0 = h*T/s + v*(j+k*b0)
    gradient = v*k + (j+k*b0)/slope

    def line(b):
        return at_b0 + gradient*(b-b0)

    def price(b):
        return Z - (s+e)*b

    def disc(b):
        p = price(b)
        return (p-T)**2 - 4*(h-p)*(T-f*b)

    def test(b):
        g, p = line(b), price(b)
        return (g-T)*(g-p)+(h-p)*(T-f*b)

    def final(b):
        return line(b) - price(b) - (f*b-T)*(Z-2*s*b)/T

    start, split, end = Q(3, 80), T/f, Q(1, 10)
    margins = [minimum(lambda b: -disc(b), 0, start),
               minimum(lambda b: 2*line(b)-price(b)-T, start, split),
               minimum(test, start, split), minimum(final, split, end)]
    check(min(margins) > 0)
    print("exclusion margins", *(f"{float(x):.5g}" for x in margins))


def boxes():
    """Cover 0 <= t <= 2/25 and t <= first <= 1 by closed rectangles."""
    alpha = Q("0.594")
    check((1-alpha)*optimum(2, 0)[1] + alpha*Z/16 < T)
    stack = [(Q(0), Q(2, 25), Q(0), Q(1), 0)]
    count, maximum = 0, 0
    while stack:
        l, r, x, y, depth = stack.pop()
        count += 1
        maximum = max(depth, maximum)
        if y < l:
            continue
        rate = Z-l
        gap = rate-l
        hidden = y*gap/(1-l)
        if x > rate:
            hidden = min(hidden, r*gap/(x-r))
        elif y < 1:
            hidden = min(hidden, r+(y-l)*(rate-x)/(1-y))
        if hidden <= T:
            continue
        weight = (gap-Q(9, 125))/(1-l-Q(9, 125))
        check(0 < weight < 1)
        public = weight*y + (1-weight)*Q(1, 125)
        if (1-alpha)*hidden + alpha*public <= T:
            continue
        check(depth < 40)
        if y-x > 3*(r-l):
            m = (x+y)/2
            stack.extend([(l, r, x, m, depth+1), (l, r, m, y, depth+1)])
        else:
            m = (l+r)/2
            stack.extend([(l, m, x, y, depth+1), (m, r, x, y, depth+1)])
    print("rectangles visited", count, "max depth", maximum)


def example():
    e = 5*Q("0.03823")
    check(e < LOW and d*B < Q(1, 50))
    low = e*C+2*s*B
    high = (s+e)*B+1-e
    joint = (s-e)*A+d*C
    mix = (Z-low)/(high-low)
    check(0 < mix < 1 and (1-mix)*low+mix*high == Z)
    check(mix*joint < T)
    print("low, high, high share, success",
          *(f"{float(x):.9f}" for x in (low, high, mix, mix*joint/Z)))


if __name__ == "__main__":
    check(optimum(2*s, d)[1] < T)
    known = threshold("known", lambda e: 2*(1-e))
    rates = threshold("pooled requests", lambda e: 2*s*(1-2*e)/(s-e))
    both = threshold("both pooled", lambda e: Q(2))
    check(both[1] < Q("0.03") < rates[0])
    check(rates[1] < Q("0.03823") < LOW/5 < HIGH/5 < Q("0.0385") < known[0])
    witnesses()
    exclude()
    boxes()
    example()
