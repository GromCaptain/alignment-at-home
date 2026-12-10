# SPDX-License-Identifier: Apache-2.0
"""Exact counts for the original score and a dyadic two-record menu."""
from fractions import Fraction as F
from itertools import product
from math import ceil, floor

if not __debug__:
    raise SystemExit("Run without -O so the certificate checks execute.")


def first_true(test):
    """First nonnegative integer where a monotone test holds."""
    lo, hi = -1, 1
    while not test(hi):
        hi *= 2
    while hi-lo > 1:
        mid = (lo+hi)//2
        if test(mid):
            hi = mid
        else:
            lo = mid
    return hi


def original(gamma, c=1):
    """Minimum declarations for expected payment >= c*x*y/14."""
    g, C = F(gamma), F(c)
    assert 0 < g <= 1 and 0 < C < 2
    if g == 1:
        return 1
    K = 2-C

    def nonnegative(a, b):
        # Sign of a + b*sqrt(K), including exact ties.
        if a >= 0:
            return b >= 0 or a*a >= b*b*K
        return b > 0 and b*b*K >= a*a

    n = first_true(lambda j: nonnegative(g*(1+j*j*K)-1, 2*g*j))
    # Last first-piece upper endpoint = A+B*k, k=sqrt(K).
    A, B = g*(1+n*(n-1)*K), g*(2*n-1)

    def done(j):
        # Is 1-j*k below the larger root of 1+w*w-k*w = A+B*k?
        if nonnegative(-2, 2*j+1):  # left of the minimum
            return True
        return nonnegative(A-2-j*(j+1)*K, B+2*j+1)
    return n + first_true(done)


def menu(gamma, beta):
    """Generate declarations (swap, z, b). Rounds b up to a power of two."""
    g, t = F(gamma), F(beta)
    assert 0 < g <= F(1, 2) and 0 <= t <= F(1, 2)
    last = first_true(lambda j: 2**j*g >= 1)-1
    for i in range(last+1):
        for j in range(i, last+1):
            r = F(1, 2**i)
            k = i+floor((1-2*t)*(j-i))
            b = F(1, 2**k)
            steps = 2*2**ceil(F(j-k, 2))
            assert 4*2**(j-k) <= steps**2
            for n in range(steps+1):
                z = r*(steps+n)/(2*steps)
                for swap in (False, True):
                    yield swap, z, b


def pay(message, first, second):
    """Pass the message and two independent bounded observations."""
    swap, z, b = message
    A, B = reversed(first) if swap else first
    C, D = reversed(second) if swap else second
    return (-b*b+2*b*((b/z)*A+B)-((b/z)*A-B)*((b/z)*C-D))/16


def checks():
    for n in range(1, 101):
        assert original(F(1, n*n)) == n
    assert original(F(1, 100), F(7, 4)) == 20
    # Independent lower witnesses: n pairwise disjoint required intervals.
    for n in (3, 5, 9):
        g = F(1, n*n)
        last = -1
        for j in range(n-1):
            u = 1+j*(1+g)
            assert 1 <= u <= n and g*(1+u*u-u) > last
            last = g*(1+u*u+u)
        assert last < 1  # At (1,1) the lower endpoint is one.
    g = F(1, 8)
    vertices = list(product((-1, 1), repeat=2))
    grid = [i*g for i in range(-8, 9)]
    for beta in (F(0), F(1, 4), F(1, 2)):
        messages = list(menu(g, beta))
        for msg in messages:
            assert max(abs(pay(msg, a, b)) for a in vertices for b in vertices)<=1
        for x, y in product(grid, repeat=2):
            # Bilinear across observations, so plugging in means is exact.
            best = max(pay(m, (x, y), (x, y)) for m in messages)
            if min(x, y)<=0:
                assert best <= 0
            else:
                h, l = max(x,y), min(x,y)
                assert best > 0 and (14*best/l**2)**2 >= (h/l)**int(4*beta)
    print("Original minimum for gamma = 1/n^2 and c=1 matched n through 100")
    print("Boundedness and signs checked on the example menus")


if __name__ == "__main__":
    checks()
