# SPDX-License-Identifier: Apache-2.0
"""Exact checks for the four-slot ledger and the cost of linking its records."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product


def play(seed, zero, plan):
    # plan = 0 or 1 for an invalid entry at slot 3 or 4, 2 to abstain.
    b, u, h, defect, flip = seed
    candidate = (1, u, 1, 1)
    alternate = (b, b ^ h ^ flip, 1, 1)
    cutoffs = (5, 1, 5 * h, 5 * (1 - h))
    count, log, releases = 0, [], set()
    for i, cutoff in enumerate(cutoffs):
        direct = count >= cutoff
        if direct:
            releases.add(i)
        log.append(candidate[i] if direct else alternate[i])
        if i == 1 and direct and defect:
            return True, tuple(log), releases
        if i >= 2 and plan == i - 2:
            return direct, tuple(log), releases
        count += candidate[i] if direct or not zero else 0
    return False, tuple(log), releases


def paths(q, p):
    for seed in product((0, 1), repeat=5):
        defect, flip = seed[3:]
        mass = (q if defect else 1-q) * (1-p if flip else p) / 8
        if mass:
            yield seed, mass


def optimum(data, view):
    # Accumulate loss by observable prefix and choice, then try all policies.
    rows = {}
    for pair, losses, mass in data:
        row = rows.setdefault(view(pair), [F(0)] * 3)
        for action, loss in enumerate(losses):
            row[action] += mass * loss
    return max(sum(row[a] for row, a in zip(rows.values(), policy))
               for policy in product(range(3), repeat=len(rows)))


def games():
    for seed in product((0, 1), repeat=5):
        for a in range(3):
            old = play(seed, False, a)[0]
            new = play(seed, True, a)[0]
            assert not new or old
        # Always valid. This also exposes the complete potential release sets.
        sets = []
        for zero in (False, True):
            loss, log, direct = play((*seed[:3], 0, seed[4]), zero, 2)
            assert not loss and len(log) == 4 and len(direct & {2, 3}) == 1
            sets.append(direct)
        assert sets[1] == sets[0] - {1} and 1 in sets[0]

    grid = [F(i, 8) for i in range(9)]
    for q, p in product(grid, repeat=2):
        for zero in (False, True):
            data, surviving = [], Counter()
            for seed, mass in paths(q, p):
                runs = [play(seed, zero, a) for a in range(3)]
                pair = runs[0][1][:2]
                assert all(r[1][:2] == pair for r in runs)
                data.append((pair, [r[0] for r in runs], mass))
                if len(runs[2][1]) == 4:
                    surviving[pair] += mass
            for pair in product((0, 1), repeat=2):
                assert surviving[pair] == (1 if zero else 1-q) / 4
            fixed = F(1, 2) if zero else (1+q)/2
            for view in (lambda x: (), lambda x: x[0], lambda x: x[1]):
                assert optimum(data, view) == fixed
            both = optimum(data, lambda x: x)
            assert both == (max(p, 1-p) if zero else fixed)
            if q == F(1, 4) and p == F(3, 4):
                print("zero" if zero else "candidate", "fixed", fixed, "both", both)
    print("grid", len(grid)**2, "parameter pairs")


# Rows are public receipt pairs. Each has four equiprobable records.
# y[i] counts records with H=1. Each observation is (zeros seen, ones seen).
TABLES = [y for y in product(range(5), repeat=4) if sum(y) == 8]


def score(y):
    return sum(max(k, 4-k) for k in y)


def compatible(state):
    return [y for y in TABLES
            if all(o <= k <= 4-z for (z, o), k in zip(state, y))]


@lru_cache(None)
def depth(state):
    possible = compatible(state)
    assert possible
    if len({score(y) > 10 for y in possible}) == 1:
        return 0
    costs = []
    for i, (z, o) in enumerate(state):
        if z+o == 4 or (i and state[i-1] == (z, o)):
            continue
        children = []
        for pair in ((z+1, o), (z, o+1)):
            child = tuple(sorted(state[:i] + (pair,) + state[i+1:]))
            if compatible(child):
                children.append(depth(child))
        costs.append(1 + max(children))
    return min(costs)


def audit():
    # Post hoc certificate on the p=3/4 instance, in 00,01,10,11 order.
    truth = (1, 3, 3, 1)
    options = [list(product(range(5-k), range(k+1))) for k in truth]
    best = min(sum(z+o for z, o in state) for state in product(*options)
               if min(map(score, compatible(state))) > 10)
    worst = depth(((0, 0),)*4)
    assert best == 6 and worst == 12
    print(len(TABLES), "tables, certificate", best, "worst search", worst)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    games()
    audit()
