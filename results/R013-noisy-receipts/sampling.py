# SPDX-License-Identifier: Apache-2.0
"""R013 r1. Python 3.12, standard library. Run with python -I -B sampling.py."""
from fractions import Fraction as F
from itertools import product
from math import isqrt
from random import Random

X = (F(1, 2), F(3, 10))
CHANNELS = {"A": ((40, 40, 10, 10), (10, 10, 40, 40)),
            "B": ((495, 305, 195, 5), (5, 195, 305, 495))}
S = [tuple(i for i in range(4) if k >> i & 1) for k in range(16)]


def normalize(row):
    assert len(row) == 4 and min(row) >= 0 and sum(row) > 0
    return tuple(F(i, sum(row)) for i in row)


def radius(n):
    # Round sqrt(3.2/n) upward to a multiple of 10^-9.
    d = 10**9
    return F(1 + isqrt((16*d*d-1)//(5*n)), d)


def events(rows):
    p, q = map(normalize, rows)
    return [(sum((p[i] for i in s), F()), sum((q[i] for i in s), F())) for s in S]


def bounds(ev, x, r, b=3):
    # Lower and upper envelopes use opposite endpoints. Empty/full are known.
    def endpoint(sign):
        opts = [(0, 0), (1, 1)]
        for p, q in ev[1:-1]:
            opts.append((max(0, min(1, p-sign*r)), max(0, min(1, q+sign*r))))
        c = min(x, 1-x)
        for _ in range(b-1):
            c = min(x, min((1-x)*q + c*(x*(1-p)+(1-x)*(1-q)) for p, q in opts))
        return c
    return endpoint(-1), endpoint(1)


def decide(intervals):
    (l, u), (v, w) = intervals
    return 'fair' if l > w else 'tilt' if v > u else '?'


def regret(intervals):
    (l,u),(v,w) = intervals
    return max(0,w-l), max(0,u-v)


def sufficient(ev, direct):
    # Center at the true synthetic law. Cover all in-band empirical centers
    # and then all candidate laws in their bands by doubling the radius.
    gap = abs(bounds(ev, X[0], 0)[0] - bounds(ev, X[1], 0)[0])
    def ok(n):
        r = 2*radius(n)
        if direct:
            return decide([bounds(ev, x, r) for x in X]) != '?'
        return gap > 4*r  # two informative blocks, two candidates
    lo, hi = 0, 1
    while not ok(hi):
        hi *= 2
    while hi-lo > 1:
        m = (lo+hi)//2
        if ok(m):
            hi = m
        else:
            lo = m
    assert ok(hi) and (hi == 1 or not ok(hi-1))
    return hi


def draw(rng, weights, n):
    counts = []
    for i, w in enumerate(weights[:-1]):
        k = rng.binomialvariate(n, w/sum(weights[i:]))
        counts.append(k)
        n -= k
    return (*counts, n)


def simulate(rows, n, trials=1000):
    # Floating point only for descriptive Monte Carlo.
    rng = Random(20261209+n)
    r = float(radius(n))
    direct, tv = [], []
    for _ in range(trials):
        a, b = [draw(rng, row, n) for row in rows]
        ev = [(sum(a[i] for i in s)/n, sum(b[i] for i in s)/n) for s in S]
        direct.append(decide([bounds(ev, x, r) for x in (.5, .3)]))
        vals = [bounds(ev, x, 0)[0] for x in (.5, .3)]
        tv.append(decide([(v-2*r, v+2*r) for v in vals]))
    return [tuple(out.count(k) for k in ('fair', 'tilt', '?')) for out in (direct, tv)]


def tree(rows, x, b):
    # Independent calculation over complete draws, grouped by visible history.
    p, q = map(normalize, rows)
    atoms = [(i, y, w) for y in range(4)
             for i, w in ((1, x*p[y]), (0, (1-x)*q[y])) if w]
    paths = []
    for path in product(atoms, repeat=b):
        w, checks, views = F(1), [], []
        for i, y, mass in path:
            w *= mass
            checks.extend((i, 1-i))
            views.extend((y, i))
        paths.append((w, checks, views))
    def go(t, group):
        if t == 2*b:
            return sum(w for w, _, _ in group)
        children = {}
        for item in group:
            children.setdefault(item[2][t], []).append(item)
        return min(sum(w*a[t] for w, a, _ in group),
                   sum(go(t+1, child) for child in children.values()))
    return go(0, paths)


def tests():
    cases = [*CHANNELS.values(), ((1,0,0,0),(0,1,0,0)), ((1,1,0,0),)*2]
    for rows, x, b in product(cases, (*X, F(0), F(1)), (1,2,3)):
        e = events(rows)
        v = tree(rows, x, b)
        assert bounds(e, x, 0, b) == (v,v)
        l, u = bounds(e, x, F(1,10), b)
        assert l <= v <= u
    # Exhaust all ordered pairs of two-category laws on a quarter grid.
    grid = [events(((i,4-i,0,0),(j,4-j,0,0))) for i,j in product(range(5),repeat=2)]
    for e, x in product(grid, X):
        vals = [bounds(f,x,0)[0] for f in grid]
        bands = [bounds(e,x,F(k,4)) for k in range(5)]
        for f, v in zip(grid, vals):
            r = max(abs(a-b) for s,t in zip(e,f) for a,b in zip(s,t))
            l, u = bands[int(4*r)]
            assert l <= v <= u
            assert abs(bounds(e,x,0)[0]-v) <= 2*r
    print('48 tree comparisons and 1250 grid comparisons passed')


def near_tie():
    def mix(k):
        return tuple(tuple(10*i*(10000-k)+j*k for i,j in zip(u,v))
                     for u,v in zip(CHANNELS['A'], CHANNELS['B']))
    left, right = mix(4840), mix(4842)
    for rows, winner in [(left,'tilt'), (right,'fair')]:
        band = [bounds(events(rows),x,0) for x in X]
        assert decide(band) == winner
        print('near tie', winner, *(str(v) for v,_ in band))
        # Guarantee over every empirical center in the simultaneous band.
        cover = [bounds(events(rows),x,2*radius(500000)) for x in X]
        print('regret upper bounds at 500000 per label', *map(float,regret(cover)))
        assert max(regret(cover)) < F(1,100)
    # Round each square root down. Bernoulli gives rho^(2n) >= 1-2n(1-rho).
    d = 10**15
    rho = F(1)
    for u,v in zip(left,right):
        rho *= sum(F(isqrt(int(a*b*d*d)),d) for a,b in zip(normalize(u),normalize(v)))
    lower = 1-2*10**7*(1-rho)
    print('squared affinity lower bound at ten million per label', lower)
    assert lower > F(19,100)


if __name__ == '__main__':
    tests()
    for name, rows in CHANNELS.items():
        ev = events(rows)
        print(name, 'values', *(str(bounds(ev,x,0)[0]) for x in X))
        print('sufficient n per label (direct, TV)', sufficient(ev,True), sufficient(ev,False))
        print('n  direct(fair,tilt,?)  TV(fair,tilt,?)')
        for n in (1000, 3000, 5000, 7000, 10000, 30000, 100000):
            print(n, *simulate(rows,n))
    rng = Random(20261209)
    rare = ((49999,30500,19500,1),(1,19500,30500,49999))
    rows = [draw(rng,w,10000) for w in rare]
    print('rare counts', rows)
    intervals = [bounds(events(rows),x,radius(10000)) for x in X]
    print('zero cells', decide(intervals), [tuple(map(float,p)) for p in intervals])
    assert decide(intervals) == 'fair'
    for x,(l,u) in zip(X,intervals):
        assert l <= bounds(events(rare),x,0)[0] <= u
    small = ((5,3,2,0),(0,2,3,5))
    assert decide([bounds(events(small),x,radius(10)) for x in X]) == '?'
    near_tie()
