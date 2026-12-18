# SPDX-License-Identifier: Apache-2.0
"""R014 r1. Two binding bookings with an adaptive second request. No user data."""

from fractions import Fraction as F
from itertools import combinations as choose
from math import comb

HOME, OUT = set(range(4)), set(range(4, 16))
NONE = 16  # no request


def first(x, a):
    s = len(x & OUT)
    if s not in (2, 3) or a in x:
        return F(0)
    return F(1, 2 * comb(len(HOME-{a}), 4-s) * comb(len(OUT-{a}), s))


def second(x, a, b, hold):
    """Unconditional joint mass of (x,y) with this x, indexed by y."""
    s = len(x & OUT)
    r = 5-s
    pause = hold if s == 2 and b not in x else F(0)
    choices = [frozenset(kept + new)
               for kept in choose(x-{b}, 4-r)
               for new in choose(OUT-x-{a, b}, r)]
    p = first(x, a)
    result = {y: p*(1-pause)/len(choices) for y in choices}
    if pause:
        result[x] = p*pause
    assert sum(result.values()) == p
    assert all(len(y) == 4 and not y & {a, b} and s+len(y-x) <= 5 for y in result)
    return result


def overlap(left, right):
    return sum(min(p, right.get(y, 0)) for y, p in left.items())


def worst_at(x, a, c, hold):
    allowed = ((HOME | OUT) - {a, c}) | {NONE}
    if a == c:  # change only the second person's strategy
        laws = [second(x, a, b, hold) for b in allowed]
        return min(overlap(l, r) for l, r in choose(laws, 2))
    # Same second strategy at every common first observation.
    return min(overlap(second(x, a, b, hold), second(x, c, b, hold))
               for b in allowed)


def tv(a, c, hold):
    left = right = common = F(0)
    by_moves = {}
    for row in choose(range(16), 4):
        x = frozenset(row)
        p, q = first(x, a), first(x, c)
        left += p
        right += q
        if p and q:
            s = len(x & OUT)
            # Common x at fixed s differ by permutations fixing a and c.
            if s not in by_moves:
                by_moves[s] = worst_at(x, a, c, hold)
            common += by_moves[s]
    assert left == right == 1
    return 1-common


def run(hold):
    pairs = [(0, 1), (0, 4), (0, NONE), (4, 5), (4, NONE)]
    one = [tv(a, c, hold) for a, c in pairs]
    two = [tv(a, a, hold) for a in (0, 4, NONE)]
    print("hold", hold, "first", *one, "second", *two)
    assert max(one) == F(1, 2)
    assert max(two) == (F(1, 2) if hold else F(25, 48))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    run(F(0))
    run(F(1, 9))
