# SPDX-License-Identifier: Apache-2.0
"""R013 r1. Minimum charge for a question with a hard read cap."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product
from math import comb, prod

START = ((0, 0),) * 4  # (read, ones)
TARGET = {7: (0, 2, 2, 3), 8: (1, 1, 2, 3), 9: (1, 2, 2, 2)}
TOTALS = frozenset(TARGET)


@cache
def census(x):
    counts, decisions = Counter(), set()
    for c in product(*(range(k, k + 5 - r) for r, k in x)):
        if sum(c) in TOTALS:
            counts[tuple(sorted(c))] += prod(comb(4-r, a-k) for (r, k), a in zip(x, c))
            decisions.add((sum(c), sum(max(a, 4-a) for a in c) > 10))
    return counts, decisions


@cache
def next_reads(x):
    return [tuple(tuple(sorted(x[:i]+((r+1, k+b),)+x[i+1:])) for b in (0, 1))
            for i, (r, k) in enumerate(x) if r < 4]


@cache
def can_finish(x, totals, left):
    if len({v for t, v in census(x)[1] if t in totals}) <= 1:
        return True
    return left > 0 and any(all(can_finish(y, totals, left-1) for y in pair)
                            for pair in next_reads(x))


@cache
def minimum(x, left):
    # Unnormalized subtree charge. Divide by the initial population in
    # each profile, never by the number remaining at the node.
    costs = []
    for q, p in TARGET.items():
        if all(can_finish(x, s, left) for s in (frozenset([q]), TOTALS - {q})):
            costs.append(Fraction(census(x)[0][p], census(START)[0][p]))
    if left:
        for a, b in next_reads(x):
            u, v = minimum(a, left-1), minimum(b, left-1)
            if u is not None and v is not None:
                costs.append(u + v)
    return min(costs, default=None)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print("profile sizes", [census(START)[0][p] for p in TARGET.values()])
    for cap, expect in [(11, None), (12, Fraction(755, 576)), (13, Fraction(2147, 3456))]:
        value = minimum(START, cap)
        print("reads, minimum", cap, value)
        assert value == expect
