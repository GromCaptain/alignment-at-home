# SPDX-License-Identifier: Apache-2.0
"""R014 r1. What changes if the answer concerns a binding booking?"""

from itertools import combinations, permutations, product
from math import comb
from fractions import Fraction as F

V = frozenset(range(16))
HOME = frozenset(range(3))
# Canonical order of ab vs cd, followed by W, L(neither), L(both).
WEIGHTS = {
    'ffff': (613, 613, 613),
    'fffh': (611, 668, 826),
    'ffhf': (616, 564, 612),
    'ffhh': (624, 604, 826),
    'fhfh': (604, 604, 604),
    'fhhf': (588, 1032, 396),
    'fhhh': (644, 1288, 1242),
    'hfhf': (1087, 1087, 1087),
    'hfhh': (1339, 564, 564),
}


def weight(a, b, c, d, x):
    forward = ''.join('h' if j in HOME else 'f' for j in (a,b,c,d))
    back = forward[2:] + forward[:2]
    w, neither, both = WEIGHTS[min(forward,back)]
    if (b in x) != (d in x):
        return w, 0 if b in x else 2*w
    left = both if b in x else neither
    if forward == back:
        assert left == w
    return w, left if forward <= back else 2*w-left


def charge(a, b, x):
    # For one actual transcript, all rival bookings consistent with it.
    pairs = {(c,d): weight(a,b,c,d,x)[1]
             for c in V - x - {a,b} for d in V - {a,b,c}}
    allowed = 5 - len(x - HOME)
    worst = 0
    for row in combinations(V - {a,b}, 3):
        y = set(row)
        if len(y-x) <= allowed:
            total = sum(v for (c,d),v in pairs.items() if c not in y and d not in y)
            worst = max(worst,total)
    return worst


def first(a):
    maxima = {}
    for row in combinations(V-{a},3):
        x = frozenset(row)
        h = len(x & HOME)
        if h in maxima:
            continue
        examples = {}
        total = 0
        for b in V-{a}:
            kind = (b in HOME, b in x)
            if kind not in examples:
                examples[kind] = charge(a,b,x)
            total += examples[kind]
        maxima[h] = total
    print("first slot and maxima by retained home count", a, sorted(maxima.items()))
    return max(maxima.values())


def separation():
    total = 0
    for a,b,c,d in permutations(V,4):
        for x in (set(),{b},{d},{b,d}):
            w,l = weight(a,b,c,d,x)
            v,r = weight(c,d,a,b,x)
            assert w == v and min(l,r) >= 0 and l+r == 2*w
        total += w
    bound = 3*first(0) + 13*first(3)
    print("overlap allowed, required, gap", bound, total//2, total//2-bound)
    assert total%2 == 0 and 2*bound < total
    assert (bound, total//2) == (13656579, 13656630)


def replay(m):
    # X is uniform avoiding a. If b hits X, move every job outside X.
    none = 16
    def law(a,b,x):
        unit = F(1,comb(len(V-{a}),m))
        if b not in x:
            return {x: unit}
        pool = V-x-{a}
        p = unit/comb(len(pool),m)
        return {frozenset(y):p for y in combinations(pool,m)}
    def distance(a,b,c,d):
        shared = F(0)
        cache = {}
        for row in combinations(V-{a,c},m):
            x = frozenset(row)
            key = b in x, d in x
            if key not in cache:
                left,right = law(a,b,x),law(c,d,x)
                cache[key] = sum(min(p,right[y]) for y,p in left.items() if y in right)
            shared += cache[key]
        return 1-shared
    # Slot names matter only through equality. Enumerate even comparisons
    # changing both bookings arbitrarily, including absence of either.
    inputs = [(a,b) for a in (0,1,2,3,none) for b in (0,1,2,3,none)
              if a == none or a != b]
    worst = max(distance(*i,*j) for i,j in combinations(inputs,2))
    print("jobs, move budget, worst TV",m,2*m,worst)
    assert worst <= F(1,2)
    if m == 3:
        assert worst == F(226,455)


def strategies():
    # All one-question maps, with no side information. A no answer means
    # the queried slot is taken. If the response is absent, encode it as 16.
    none = 16
    largest = {False: 0, True: 0}
    maps = 0
    for q in V:
        for yes,no in product((q,none), (V | {none})-{q}):
            maps += 1
            for a,c in combinations(V | {none},2):
                b = no if a == q else yes
                d = no if c == q else yes
                used = len({a,b,c,d}-{none})
                flag = none in (a,c)
                largest[flag] = max(largest[flag],used)
    assert maps == 512 and largest == {False:3, True:2}
    assert F(comb(13,4),comb(15,4)) == F(11,21)
    assert F(comb(14,4),comb(16,4)) == F(11,20)
    assert 1-F(comb(10,2),comb(15,2)) == F(4,7)
    # Two preselected questions about 0 and 3. By relabeling these four
    # slots cover any distinct a,b,c,d.
    response = {a: (1 if a == 0 else none if a == 3 else 3) for a in V | {none}}
    assert all(b == none or b != a for a,b in response.items())
    assert response[0] == 1 and response[2] == 3
    print("one-question maps, largest unions, two-question comparison",maps,largest,"ok")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Enable assertions")
    separation()
    replay(2)
    replay(3)
    strategies()
