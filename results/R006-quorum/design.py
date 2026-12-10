"""Sharp late counts for monotone votes. Python 3.10+ standard library.
SPDX-License-Identifier: Apache-2.0
"""
from itertools import combinations, combinations_with_replacement
from math import comb


def masks(n, size):
    return [sum(1 << x for x in s) for s in combinations(range(n), size)]


def subs(mask):
    s = mask
    while True:
        yield s
        if not s:
            return
        s = (s-1) & mask


def monotone(n):
    # Concatenate two monotone tables ordered pointwise.
    if n == 0:
        yield (False,)
        yield (True,)
    else:
        smaller = list(monotone(n-1))
        for lo in smaller:
            for hi in smaller:
                if all(not x or y for x, y in zip(lo, hi)):
                    yield lo + hi


def check_rules(n):
    full = (1 << n)-1
    rules = cuts = reductions = 0
    for win in monotone(n):
        if win[0] or not win[-1]:
            continue
        rules += 1
        support = sum(b for b in masks(n, 1)
                      if any(not win[x] and win[x | b] for x in range(full+1)))
        # Compute risk by enumerating actual prehistories and late additions,
        # without calling the support criterion.
        risk = {}
        for hidden in subs(full):
            possible = False
            for visible in subs(full ^ hidden):
                late = any(not win[visible | old] and win[visible | old | new]
                           for old in subs(hidden) for new in subs(hidden))
                assert late == (not win[visible] and win[visible | hidden])
                possible |= late
                cuts += 1
            risk[hidden] = possible
            assert possible == bool(support & hidden)

        winners = [x for x in subs(full) if win[x]]
        intersect = all(x & y for x in winners for y in winners)
        for t in range(1, min(x.bit_count() for x in winners)+1):
            for g in range(n):
                if not all(win[full ^ z] for z in masks(n, g)):
                    continue
                for require_overlap in (False, True):
                    if require_overlap and not intersect:
                        continue
                    threshold = max(t, g+1) if require_overlap else t
                    size = threshold + g
                    assert support.bit_count() >= size
                    for team in masks(n, size):
                        if team & ~support:
                            continue
                        new_wins = [x for x in subs(full)
                                    if (x & team).bit_count() >= threshold]
                        assert min(x.bit_count() for x in new_wins) >= t
                        assert all(full ^ z in new_wins for z in masks(n, g))
                        assert not require_overlap or all(x & y for x in new_wins for y in new_wins)
                        assert all(not (team & h) or risk[h] for h in subs(full))
                        reductions += 1
    return rules, cuts, reductions


def exposure(teams, n, f):
    return [sum(bool(h & s) for s in teams) for h in masks(n, f)]


def average_floor(n, r, f, m):
    total = comb(n, f)
    return (m*(total-comb(n-r, f))+total-1)//total


def cyclic(n, offsets):
    return [sum(1 << ((i+j) % n) for j in offsets) for i in range(n)]


def design7(m):
    # Cover each hidden pair at least lambda times by complements of triples.
    fano = cyclic(7, (0, 1, 3))
    lam = 0 if m == 4 else 2*m//7
    if lam % 2 == 0:
        blocks = fano * (lam//2)
    elif lam == 1:
        blocks = [15 ^ (1 << i) for i in range(4)] + [112]
    else:
        # A,B = 0,1. X = 2,3,4. Y,Z = 5,6.
        blocks = ([3 | (1 << i) for i in (2, 3, 4)] + [97, 98]
                  + [(x << 2) | y for x in masks(3, 2) for y in (32, 64)]
                  + fano * ((lam-3)//2))
    assert len(blocks) <= m
    return blocks + fano[:m-len(blocks)]


def check_designs():
    for m in range(201):
        teams = design7(m)
        assert len(teams) == m and all(s.bit_count() == 3 and s < 128 for s in teams)
        worst = max(exposure(teams, 7, 2))
        assert worst == (4 if m == 4 else average_floor(7, 3, 2, m))
        if m <= 14:
            print("seven voters: batch", m, "minimum worst late", worst)
    # Independent exclusion of four triples with worst count <=3.
    # By relabelling fix the first triple to {0,1,2}.
    trials = 0
    for tail in combinations_with_replacement(masks(7, 3), 3):
        assert max(exposure((7,)+tail, 7, 2)) == 4
        trials += 1
    print("normalized four-ID trials", trials)
    for n, team, f in [(7, (0, 1, 3), 2), (11, (1, 3, 4, 5, 9), 2)]:
        teams = cyclic(n, team)
        assert set(exposure(teams, n, f)) == {average_floor(n, len(team), f, n)}
        print("cyclic", n, "worst", max(exposure(teams, n, f)))


def observed_costs(t, visible, hidden):
    # One ID. Count independent potential hidden yes votes.
    if visible >= t or visible + hidden < t:
        return None  # no exposure
    return t-visible


def check_drain():
    # Three IDs, four voters. Compare sorted costs to every subset of
    # ambiguous IDs that could be completed by adding responsive yes votes.
    from itertools import product
    count = 0
    for h in range(5):
        cases = list(product(range(1, 5), range(5-h)))
        for triple in combinations_with_replacement(cases, 3):
            active = [c for t, a in triple if (c := observed_costs(t, a, h)) is not None]
            prices = sorted(t-a for t, a in triple if a < t <= a+h and t <= 4-h)
            for budget in range(3*(4-h)+1):
                forced = max(i for i in range(len(prices)+1) if sum(prices[:i]) <= budget)
                actual = min(sum(a+x < t <= a+x+h for (t, a), x in zip(triple, extra))
                             for extra in product(*(range(5-h-a) for t, a in triple))
                             if sum(extra) <= budget)
                assert actual == len(active)-forced
                count += 1
    print("drain cases", count)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    for n in range(1, 5):
        print("voters, rules, visible cuts, replacements", n, *check_rules(n))
    check_designs()
    check_drain()
