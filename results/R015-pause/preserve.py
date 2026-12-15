# SPDX-License-Identifier: Apache-2.0
"""R015 r1. Synthetic counts only. Rates are in units of one branch out of 80."""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb

G = frozenset(range(10))
first_old = frozenset({10})


def subsets(n):
    return [frozenset(s) for s in combinations(G, n)]


def deterministic():
    # Hard instances for preserving all ten good profiles.
    pairs = list(product(subsets(8), repeat=2))
    assert len(set(pairs)) == 2025
    # In a 10 by 10 array with 36 blank entries, even the most balanced
    # distribution repeats a pair of columns. DP over possible row sizes.
    best = {0: 0}
    for _ in range(10):
        nxt = {}
        for total, score in best.items():
            for n in range(11):
                nxt[total+n] = min(nxt.get(total+n, 1000), score+comb(n, 2))
        best = nxt
    assert best[36] == 48 > comb(10, 2)
    for k in (8, 9):
        basic = subsets(k)
        assert all(any(c <= offer for offer in basic) for c in subsets(8))
        triples = [frozenset(range(i, i+3)) for i in (0, 3, 6)]
        extra = [((G-a) | first_old, (G-b) | first_old) for a, b in product(triples, repeat=2)]
        assert all(len(s) <= k for plan in extra for s in plan)
        assert all(any(c <= e and d <= l for e, l in extra)
                   for c, d in product(subsets(2), repeat=2))
        size = len(basic)**2+len(extra)
        print(k, "plans", size, "bits", (size-1).bit_length())
    # k=10. Default if fewer than twelve old misses, three possible swaps otherwise.
    swaps = [((G-{i}) | first_old, G) for i in (0, 1, 2)]
    assert all(any(c <= e and d <= l and 10 in e for e, l in swaps)
               for c, d in product(subsets(2), repeat=2))
    print(10, "plans", 1+len(swaps), "bits", 2)


def safe(omit, threatened):
    # Chance that a uniformly chosen omitted set avoids a fixed threatened set.
    return F(comb(10-threatened, omit), comb(10, omit))


def one_bit():
    # Keep both totals and membership classes fixed, swap two B dates.
    old = set(range(10, 16))
    joint = old | {0, 1, 2, 3}
    before = old | {2, 3}
    after = old | {0, 3}
    offer = (G-{0, 1}) | {10, 11}
    assert before <= joint and after <= joint and len(before) == len(after) == 8
    assert (before & G) <= offer and (after & G)-offer == {0}
    # Check every omission size up to six, using uniform pairs of threats.
    for s in range(7):
        assert safe(s, 2) == F(sum(not (set(range(s)) & pair) for pair in subsets(2)), 45)
    bound, e, l = max(((a+b)*safe(a, 2)*safe(b, 2), a, b)
                      for a, b in product(range(7), repeat=2))
    assert (bound, e, l) == (F(3136, 2025), 2, 2)
    # Allow all four counts subject just to the per-arm caps.
    # This includes a superset of the feasible calendars.
    arms = [(f, g) for f in range(7) for g in range(9-f)]
    guarantees = []
    for (f, g), (h, j) in product(arms, repeat=2):
        restored = max(0, f-4)+max(0, h-4)
        gain = 12-f-h + restored*safe(2, g)*safe(2, j)
        guarantees.append(gain)
    assert min(guarantees) == bound
    print(len(guarantees), "count tuples, optimal guaranteed reduction per 80", bound)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks execute.")
    deterministic()
    one_bit()
