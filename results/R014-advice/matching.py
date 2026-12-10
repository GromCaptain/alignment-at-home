# SPDX-License-Identifier: Apache-2.0
"""Exact binary consultation game. Run with python -I matching.py."""
from fractions import Fraction as F
from itertools import product, combinations

# Mass order 000,001,...,111 in (X,S,Y) order. Units may be counts.
SIGNS = tuple((-1)**i.bit_count() for i in range(8))
ACTIONS = "AB-"
# A one-letter route acts immediately. A two-letter route buys S, then
# uses the letter at index S. A plan specifies routes for X=0 and X=1.
ROUTES = tuple(ACTIONS) + tuple(map("".join, product(ACTIONS, repeat=2)))
PLANS = tuple(product(ROUTES, repeat=2))


def endpoints(seed):
    if len(seed) != 8 or min(seed) < 0 or not sum(seed):
        raise ValueError("need eight nonnegative masses with positive total")
    lo = -min(v for v, s in zip(seed, SIGNS) if s == 1)
    hi = min(v for v, s in zip(seed, SIGNS) if s == -1)
    return tuple(tuple(v + s*t for v, s in zip(seed, SIGNS)) for t in (lo, hi))


def loss(plan, world, d, c):
    total = 0
    for i, mass in enumerate(world):
        x, s, y = i >> 2, (i >> 1) & 1, i & 1
        route = plan[x]
        ask = len(route) == 2
        a = route[s] if ask else route
        total += mass * (ask*c + (d if a == "-" else int(a != "AB"[y])))
    return F(total, sum(world))


def lines(worlds, d, c):
    return {p: tuple(loss(p, w, d, c) for w in worlds) for p in PLANS}


def mix(a, b, t):
    return a + t*(b-a)


def solve(rows):
    """Saddle certificate from the lower envelope of affine losses."""
    # Equal slopes need only their lowest intercept.
    by_slope = {}
    for p, (a, b) in rows.items():
        k = b-a
        by_slope[k] = min(by_slope.get(k, (a,p)), (a,p))
    cuts = {F(0), F(1)}
    for (k,(a,_)), (j,(b,_)) in combinations(by_slope.items(), 2):
        t = F(b-a, k-j)
        if 0 < t < 1:
            cuts.add(t)
    v, t = max((min(a+t*k for k,(a,_) in by_slope.items()), t) for t in cuts)
    active = sorted((k,p) for k,(a,p) in by_slope.items() if a+t*k == v)
    l, p = active[0]
    h, q = active[-1]
    if t == 0 or l == 0:
        rule = [(p,F(1))]
    elif t == 1 or h == 0:
        rule = [(q,F(1))]
    else:
        rule = [(p,F(h,h-l)), (q,F(-l,h-l))]
    verify(rows, v, t, rule)
    return v, t, rule


def verify(rows, v, t, rule):
    assert 0 <= t <= 1 and sum(w for _,w in rule) == 1
    assert all(w >= 0 for _,w in rule)
    assert min(mix(a,b,t) for a,b in rows.values()) == v
    assert max(sum(w*rows[p][i] for p,w in rule) for i in (0,1)) == v


def summary(seed, d, c):
    worlds = endpoints(seed)
    rows = lines(worlds,d,c)
    print("worlds",worlds,"defer",d,"price",c)
    print("skip",min(max(r) for p,r in rows.items() if all(len(x)==1 for x in p)))
    print("pure",min((max(r),p) for p,r in rows.items()))
    print("saddle",solve(rows))
    for p,w in solve(rows)[2]:
        print(w,p,*rows[p])
    print("known endpoints",*(min((r[i],p) for p,r in rows.items()) for i in (0,1)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    summary((2,1,1,2,3,0,0,1), F(1,4), F(1,20))
