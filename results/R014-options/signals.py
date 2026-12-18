# SPDX-License-Identifier: Apache-2.0
"""R014 r1. One shared occupancy question. Exact joint transcript laws."""

from fractions import Fraction as F
from itertools import combinations, product
from math import comb

H = frozenset(range(5))
D = frozenset(range(5, 16))
NONE = 16
# Weights of concrete patterns for Y. See signals.md for the row keys.
HOME = {
    '0DD+': {'1211': 3, '1220': 17, '2111': 4, '2120': 20},
    '0DH+': {'0320': 14, '1211': 5, '1220': 25},
    '0DQ': {'0320': 17, '1220': 15, '2120': 9, '2300': 3},
    '0Du': {'0320': 10, '1211': 2, '1220': 17, '2111': 5, '2120': 7, '2300': 3},
    '0HD+': {'1220': 19, '2120': 25},
    '0HH+': {'0320': 19, '1220': 25},
    '0HQ': {'0320': 19, '1220': 9, '2120': 10, '2300': 3},
    '0Hu': {'0320': 14, '1220': 20, '2120': 8, '2300': 3},
    '1DD+': {'0221': 7, '1121': 25, '1220': 12},
    '1DH+': {'0221': 22, '0320': 18},
    '1DQ+': {'0320': 9, '1220': 35},
    '1Du': {'0320': 6, '1121': 11, '1220': 21, '1301': 6},
    '1HD+': {'0221': 8, '1121': 27, '1220': 9},
    '1HH+': {'0221': 24, '0320': 20},
    '1HQ+': {'0320': 13, '1220': 31},
    '1Hu': {'0221': 2, '0320': 10, '1121': 7, '1220': 21, '1301': 5},
}
OUTSIDE = {
    '0DD+': {'1211': 27, '1220': 62, '2111': 18, '2120': 49},
    '0DH+': {'0320': 22, '1211': 40, '1220': 93},
    '0DQ': {'0320': 33, '1220': 46, '2120': 40, '2300': 36},
    '0Du': {'0320': 14, '1211': 22, '1220': 46, '2111': 22, '2120': 28, '2300': 24},
    '0HD+': {'1211': 26, '1220': 56, '2111': 17, '2120': 56},
    '0HH+': {'0311': 1, '0320': 35, '1211': 38, '1220': 81},
    '0HQ': {'0320': 38, '1220': 55, '2120': 32, '2300': 30},
    '0Hu': {'0311': 1, '0320': 30, '1211': 21, '1220': 55, '2111': 14, '2120': 16, '2300': 19},
    '0QD+': {'1220': 87, '2120': 68},
    '0QH+': {'0320': 31, '1220': 124},
    '0Qu': {'0320': 21, '1220': 69, '2120': 42, '2300': 24},
    '1DD+': {'1121': 85, '2021': 47, '2120': 23},
    '1DH+': {'0221': 15, '1121': 85, '1220': 55},
    '1DQ+': {'1220': 110, '2120': 45},
    '1Du': {'0221': 11, '1121': 4, '1220': 78, '2021': 23, '2120': 17, '2201': 22},
    '1HD+': {'1121': 56, '2021': 52, '2120': 25},
    '1HH+': {'0221': 32, '1121': 57, '1220': 65},
    '1HQ+': {'1220': 140, '2120': 15},
    '1Hu': {'0221': 24, '1220': 98, '2021': 14, '2201': 18},
}


SIX = {
    'D3D': {'0203': 5, '0230': 15, '1103': 22, '1202': 57, '1211': 139, '2003': 21, '2012': 25, '2030': 5, '2120': 16},
    'D3D+': {'0203': 20, '0212': 2, '0221': 11, '0230': 5, '1103': 36, '1112': 31, '1121': 6, '1202': 27, '1211': 54, '1220': 8, '2003': 36, '2012': 35, '2030': 6, '2120': 27},
    'D3H': {'1103': 35, '1202': 80, '1211': 108, '1220': 8, '2003': 36, '2012': 23, '2120': 14},
    'D3H+': {'0203': 59, '0212': 7, '0221': 34, '0230': 15, '1103': 27, '1112': 23, '1121': 4, '1202': 40, '1211': 81, '1220': 13},
    'D4D': {'0302': 44, '0311': 31, '0320': 14, '1202': 25, '1220': 5},
    'D4D+': {'0302': 18, '0311': 9, '0320': 3, '1202': 68, '1220': 19},
    'D4H': {'0302': 44, '0311': 28, '0320': 7, '1202': 37, '1220': 2},
    'D4H+': {'0302': 67, '0311': 37, '0320': 14},
    'H3D': {'0203': 7, '1103': 31, '1202': 66, '1211': 89, '2003': 30, '2012': 19, '2120': 4},
    'H3D+': {'0203': 26, '0212': 2, '0221': 4, '1103': 48, '1112': 23, '1121': 2, '1202': 29, '1211': 34, '1220': 2, '2003': 48, '2012': 25, '2120': 4},
    'H3H': {'0203': 1, '1103': 46, '1202': 88, '1211': 51, '2003': 48, '2012': 13},
    'H3H+': {'0203': 77, '0212': 5, '0221': 11, '1103': 36, '1112': 17, '1121': 1, '1202': 44, '1211': 51, '1220': 3},
    'H4D': {'0302': 83, '0311': 35, '0320': 9, '1202': 47, '1220': 3},
    'H4D+': {'0302': 32, '0311': 10, '0320': 2, '1202': 121, '1220': 12},
    'H4H': {'0302': 80, '0311': 27, '0320': 3, '1202': 66, '1220': 1},
    'H4H+': {'0302': 127, '0311': 41, '0320': 9},
}


def choose_row(a, b, x, q):
    if q == 'any':
        # The allocator cannot see the caller's choice of slot.
        first = 'D' if a in D else 'H'
        last = ('D' if b in D else 'H') + ('+' if b in x else '')
        return SIX[first + str(len(x & D)) + last]
    if q is None:
        # Fixed-input baseline in PR #104, comment 7691248050.
        if b in x:
            w = (9, 6, 0, 0) if b in H else (0, 4, 11, 0)
        else:
            w = (14, 0, 16, 5) if a in D else (4, 0, 3, 1)
        return dict(zip(('0320', '1220', '2120', '2300'), w))
    if q in H:
        table = HOME
        first = 'H' if a in H else 'D'
    else:
        table = OUTSIDE
        first = 'Q' if a == q else 'D' if a in D else 'H'
    if b in x:
        last = 'Q+' if b == q else 'H+' if b in H else 'D+'
    else:
        last = 'Q' if b == q else 'u'
    return table[str(int(q in x)) + first + last]


def second(a, b, x, q):
    """Probability of each actual Y given X, including no-request cases."""
    row = choose_row(a, b, x, q)
    if q == 'any':
        groups = [g - {a, b} for g in (x & H, x & D, H - x, D - x)]
    else:
        marked = set() if q is None else {q}
        groups = [g - {a, b} - marked for g in (x & H, x & D, D - x)]
        groups.append(marked - {a, b})
    law = {}
    for key, w in row.items():
        if not w:
            continue
        pools = [list(combinations(g, int(k))) for g, k in zip(groups, key)]
        outcomes = [frozenset(h+f+new+flag) for h, f, new, flag in product(*pools)]
        assert outcomes
        p = F(w, sum(row.values()) * len(outcomes))
        for y in outcomes:
            assert len(y) == 5 and not y & {a, b}
            assert len(x-H)+len(y-x) <= (6 if q == 'any' else 5)
            assert y not in law
            law[y] = p
    assert sum(law.values()) == 1
    return law


def first_mass(a, s, policy):
    prob = F(1)
    if policy == 'any':
        three = F(304 if a in D else 246, 423)
        prob = three if s == 3 else 1-three
    return prob/(comb(len(H-{a}), 5-s)*comb(len(D-{a}), s))


def overlap(a, b, c, d, slot, policy):
    """Mass shared by (a,b) and (c,d), separately for each reported bit."""
    z = [F(0), F(0)]
    for s in ((3, 4) if policy == 'any' else (3,)):
        left, right = first_mass(a, s, policy), first_mass(c, s, policy)
        counts = {}
        cache = {}
        for homes in combinations(H-{a,c}, 5-s):
            for other in combinations(D-{a,c}, s):
                x = frozenset(homes+other)
                key = (int(slot in x), b in x, d in x)
                counts[key] = counts.get(key, 0)+1
                if key not in cache:
                    l = second(a, b, x, policy)
                    r = second(c, d, x, policy)
                    cache[key] = sum(min(p*left, r[y]*right) for y,p in l.items() if y in r)
        for k, n in counts.items():
            z[k[0]] += n*cache[k]
    return z


def worst(slot, policy):
    # Fix the changed first pair before minimizing over the common second
    # response to each bit. For a change to the second strategy, fix only a.
    slots = sorted(H | D | {NONE})
    kind = lambda i: 'Q' if i == slot else 'H' if i in H else 'D' if i in D else '-'
    records = {}
    for a in slots:
        for c in slots:
            if c != a and kind(c) < kind(a):
                continue
            tag = ('second', kind(a)) if a == c else ('first', kind(a), kind(c))
            if tag in records:
                continue
            options = [b for b in slots if b == NONE or b not in (a, c)]
            pairs = combinations(options, 2) if a == c else ((b,b) for b in options)
            answers = {}
            for b,d in pairs:
                code = tuple(sorted((kind(b),kind(d))))
                if code not in answers:
                    answers[code] = overlap(a, b, c, d, slot, policy)
            records[tag] = 1 - sum(map(min, zip(*answers.values())))
    assert len(records) == 12
    first, second_tv = [max(v for k,v in records.items() if k[0] == t)
                        for t in ('first','second')]
    print("slot, policy, first, second", slot, policy, first, second_tv)
    return max(first, second_tv)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Enable assertions")
    for q, expected in [(0, F(13, 22)), (5, F(74687, 126000))]:
        assert worst(q, None) == expected
        assert worst(q, q) == F(1, 2)
        assert worst(q, 'any') < F(1, 2)
