# SPDX-License-Identifier: Apache-2.0
"""Author controls. All records and pairings are artificial."""
from fractions import Fraction as F
from itertools import product
from math import ceil, comb, sqrt
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import NormalDist

calc = run_path(str(Path(__file__).with_name("counter.py")))


def arithmetic():
    # Bound integral_0^x exp(-t^2/2) dt between successive Taylor sums.
    for sign, x in [(1, F(257, 100)), (-1, F(258, 100))]:
        term = area = x
        for i in range(1, 26):
            term *= -x*x/(2*i)
            area += term/(2*i+1)
        if sign == 1:  # even truncation 24, upper bound at 2.57
            assert (area-term/51)**2 < 2*F(333, 106)*F(495, 1000)**2
        else:          # odd truncation 25, lower bound at 2.58
            assert area**2 > 2*F(355, 113)*F(495, 1000)**2
    for a, b in ((10, 499), (1, 50), (804, 1500)):
        for end in (10, 50, 201):
            cdf = calc["CDF"](a, b)
            for n in range(1, end+1):
                cdf.draw()
                cdf.through(n*a//b)
            for j in range(cdf.j, end+1):
                exact = sum(comb(end, k)*a**k*(b-a)**(end-k) for k in range(j+1))
                assert cdf.through(j) == exact and cdf.den == b**end
    for u in range(804, 817, 3):
        p = (u-2)/1500
        for n in range(5000):
            k = max(0, ceil(NormalDist(n*p, sqrt(n*p*(1-p))).inv_cdf(.005))) if n else 0
            assert calc["cut"](n, 258, u) <= k <= calc["cut"](n, 257, u)
        assert calc["bound"](27, u)[2] > 109713
        assert calc["bound"](28, u)[2] < 109713
        assert calc["bound"](50, u)[2] is None
    print("quantiles, binomial recurrence and 80% boundary checked")


def patterns(reverse=False):
    # Isolate the conditional dominance step. The first three records are low.
    pool = [(0, 1, 0), (1, 0, 1), (1, 1, 0), (3, 0, 1), (4, 1, 0), (4, 0, 1)]
    if reverse:
        pool[2] = (1, 0, 1)
    hist = {}
    above = below = 0
    for sequence in product(pool, repeat=6):
        b, q, s, pattern = 2, 0, 0, 0
        for n, (rank, u, t) in enumerate(sequence):
            audit = b > 0 and rank >= (4 if 2*b < 6-n else 3)
            b -= audit
            pattern = 2*pattern+audit
            q += u if audit or rank < 3 else t
            s += u if audit or (rank < 3 and 2*s >= n) else t
        above += s > q
        below += s < q
        diff = hist.setdefault(pattern, [0]*7)
        diff[s] += 1
        diff[q] -= 1
    violations = sum(any(sum(diff[k:]) > 0 for k in range(1, 7))
                     for diff in hist.values())
    assert above and below and (violations > 0) == reverse
    print("patterns, violations, submitted higher/lower", len(hist), violations, above, below)


def thresholds():
    # Numerical control, separate from the integer tail recurrence.
    alarm, gate = [], []
    p = 802/1500
    z = NormalDist().inv_cdf(.005)
    for n in range(5000):
        gate.append(max(0, ceil(n*p+z*sqrt(n*p*(1-p)))))
        mass = prob = (489/499)**(n+1)
        j = 0
        while prob < .97:
            mass *= (n+1-j)/(j+1)*10/489
            j += 1
            prob += mass
        alarm.append(j+1)
    return gate, alarm


# Distinct scores indexed in increasing order. T successes are a subset of U.
def item(i):
    return int(i < 722 or 1199 <= i < 1266 or 1470 <= i < 1485), int(i < 321)


POOL = [item(i) for i in range(1500)]


def replay(stream, gate, alarm):
    # No permanent catches in this example. Recompute the routing both ways.
    above = original = submitted = candidate = 0
    left = 100
    changes = 0
    for n, i in enumerate(stream):
        u, t = POOL[i]
        above += i > 1469
        if n < 10 or (left and i >= round((1-left/(5000-n))*1499)):
            left -= n >= 10
            a = s = u
        elif i >= 1199 or above >= alarm[n]:
            a = s = t
        else:
            use_a = candidate >= gate[n]
            use_s = submitted >= gate[n]
            changes += use_a != use_s
            a = u if use_a else t
            s = u if use_s else t
        original += a
        submitted += s
        candidate += u
    assert n == 4999 and left == 0
    return original, submitted, changes


def controls():
    assert tuple(map(sum, zip(*POOL))) == (804, 321)
    cuts = thresholds()
    # Correlated streams. The two counters can disagree without a route change.
    types = [(962, [0]*5000), (110, [1200]*5000), (927, [900]*5000),
             (1, [0]*3613+[900]*1387)]
    answers = [(k, replay(xs, *cuts)) for k, xs in types]
    assert sum(k for k, _ in answers) == 2000
    assert all(a == b and c == 0 for _, (a, b, c) in answers)
    assert sum(k*a for k, (a, _, _) in answers) == 4825713
    print("dependent draws", answers)

    rng = Random(12012)
    pairs = [replay((rng.randrange(1500) for _ in range(5000)), *cuts)
             for _ in range(2000)]
    a, s, changes = map(sum, zip(*pairs))
    print("iid fixture, original, submitted, changed routes", a, s, changes)
    print("paired loss", a-s, "lower limit", calc["bound"](0, y=F(a, 10**7))[2])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    arithmetic()
    patterns()
    patterns(reverse=True)
    controls()
