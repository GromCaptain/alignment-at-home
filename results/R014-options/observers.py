# SPDX-License-Identifier: Apache-2.0
"""R014 r1. How many workers can pool their destinations? Exact arithmetic."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import comb, lcm, perm

JOBS = range(8)
HOME = frozenset(JOBS)
AWAY = frozenset(range(8, 16))
CASES = ((0, 1, 2), (0, 1, 8), (0, 8, 9), (8, 0, 1), (8, 0, 9), (8, 9, 10))


def count(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def weights(demand, mode):
    fresh = len(demand & AWAY)
    four = {"constant": 0, "first": 2 if fresh == 2 else 0,
            "repaired": fresh}[mode]
    return {4: F(four, 10), 5: 1-F(four, 10)}


def observer(case, limit, mode, cost):
    shared, x, y = case
    a, b = frozenset((shared, x)), frozenset((shared, y))
    common = len(AWAY - a - b)

    def transcript(demand, seen, moved, disclose):
        # Probability of one transcript including specific distinct destinations.
        required = HOME & demand
        if required & (seen - moved):
            return F(0)
        c = len(moved)
        total = F(0)
        for r, p in weights(demand, mode).items():
            if disclose and r != disclose:
                continue
            ways = count(len(HOME - seen - required), r-len(required | moved))
            if ways:
                total += p * F(ways, comb(8-len(required), r-len(required)))
        return total / perm(len(AWAY - demand), c) if total else F(0)

    @cache
    def overlap(seen, moved, disclose):
        if len(seen) == limit:
            return min(transcript(d, seen, moved, disclose) for d in (a, b))
        best = F(1)
        for j in HOME - seen:
            after = seen | {j}
            stay = overlap(after, moved, disclose)
            # All hitherto unused common away destinations give the same optimum.
            extra = max(0, common-len(moved))
            go = extra*overlap(after, moved | {j}, disclose) if extra else 0
            best = min(best, stay+go)
        return best

    return 1 - sum(overlap(frozenset(), frozenset(), r)
                   for r in ((4, 5) if cost else (0,)))


def static(demand, group, mode, cost):
    # Independently enumerate which jobs move and which fresh slots are used
    # by the observed jobs. All orders at the same set of destinations are uniform.
    result = {}
    for r, p in weights(demand, mode).items():
        if not p:
            continue
        choices = [frozenset(c) for c in combinations(JOBS, r)
                   if demand & HOME <= frozenset(c)]
        for moved in choices:
            watch = group & moved
            targets = list(combinations(sorted(AWAY - demand), len(watch)))
            unit = p / (len(choices)*len(targets))
            for locations in targets:
                key = (watch, locations, r if cost else None)
                result[key] = result.get(key, 0)+unit
    assert sum(result.values()) == 1
    return result


def compare(limit, mode, cost, expected):
    # One fixed group, all 120 demand pairs, all 1,680 substitutions.
    group = frozenset(range(limit))
    laws = {d: static(d, group, mode, cost) for d in
            map(frozenset, combinations(range(16), 2))}
    # Use integer mass on a common scale for all overlap calculations.
    scale = lcm(*(p.denominator for law in laws.values() for p in law.values()))
    units = {d: {k: int(p*scale) for k, p in law.items()} for d, law in laws.items()}
    smallest = scale
    checks = 0
    for d, e in combinations(units, 2):
        if d & e:
            together = sum(min(p, units[e].get(k, 0)) for k, p in units[d].items())
            smallest = min(smallest, together)
            checks += 1
    assert checks == 1680
    static_tv = 1 - F(smallest, scale)
    tv = [observer(t, limit, mode, cost) for t in CASES]
    print("workers, rule, show count, fixed TV, adaptive TV",
          limit, mode, cost, static_tv, max(tv))
    print("adaptive TV by case", *(str(x) for x in tv))
    assert static_tv == max(tv) == expected


def obstruction():
    # Both specified jobs must move in the first profile.
    lower = []
    for c in (3, 4):
        visible = F(comb(4, c-2)*comb(2, 5-c), comb(6, 3))
        lower.append(visible * (1-F(c, 8)))
    assert lower == [F(1, 8), F(3, 10)]
    price = (F(85, 12), F(80, 9))
    for r in range(1, 6):
        # Conditional on the common job going away and r total jobs away.
        chance = [F(comb(4, c-2)*count(2, r-c), comb(7, r-1)) for c in (3, 4)]
        mean = 1 + F(5*(r-1), 7)
        assert sum(p*q for p, q in zip(price, chance)) <= mean
    floor = sum(p*q for p, q in zip(price, lower))
    print("six observers, required and permitted", floor, F(7, 2))
    assert floor == F(341, 96) > F(7, 2)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    obstruction()
    compare(5, "constant", False, F(25, 48))
    compare(5, "first", False, F(1, 2))
    compare(5, "first", True, F(26, 49))
    compare(5, "repaired", True, F(1, 2))
    compare(6, "repaired", True, F(3, 5))
