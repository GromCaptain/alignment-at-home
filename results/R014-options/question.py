# SPDX-License-Identifier: Apache-2.0
"""R014 r1. Exact check of the two move-unrestricted comparison values."""
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb

NONE = -1


def replies(seen, prefix=()):
    # All four responses to two yes/no questions, up to renaming new slots.
    if len(prefix) == 4:
        yield prefix
        return
    for v in range(NONE, seen+1):
        yield from replies(max(seen, v+1), prefix+(v,))


def weight(t, hit, r):
    # Three moves with probability mean minus two, otherwise two.
    mean = (10 if hit else 9)*t
    assert 2 <= mean <= 3
    return mean-2 if r == 3 else 3-mean


@cache
def conditional(t, n, left, right, same):
    # n slots after the first claim. The first layout uses five of them.
    # Each second request is inside (+1), outside (0) or absent (-1).
    if same:
        return F(0)
    shared = F(0)
    for r in (2, 3):
        def density(status):
            count = comb(5-(status == 1), 5-r)*comb(n-5-(status == 0), r)
            return weight(t, status == 1, r) / count
        survive = comb(5-(left == 1)-(right == 1), 5-r)
        new = comb(n-5-(left == 0)-(right == 0), r)
        shared += survive*new*min(density(left), density(right))
    return 1-shared


def second(t, n, different):
    # The first question targets slot 0. The other targets 0 or 1.
    # A query of the first person's claimed slot gives a constant response,
    # already included by setting the two answers equal.
    count = 0
    worst = F(0)
    for reply in replies(1+different):
        k = max(1+different, 1+max(reply))
        distance = F(0)
        for bits in product(range(2), repeat=k):
            if sum(bits) > 5:
                continue
            p = F(comb(n-k, 5-sum(bits)), comb(n, 5))
            b, d = reply[bits[0]], reply[2+bits[different]]
            state = lambda j: NONE if j == NONE else bits[j]
            distance += p*conditional(t, n, state(b), state(d), b == d)
        count += 1
        worst = max(worst, distance)
    print("available, distinct questions, strategy pairs, worst", n, different, count, worst)
    return worst


def counts():
    # Symmetric lower bounds. Enumerate hit types for two strategies on
    # a uniformly random five-set. The remaining labels are interchangeable.
    for distinct, expected in [(0, (46,155,72)), (1, (27,50,14))]:
        freq = [0]*3
        k = 4 if distinct else 3
        for bits in product(range(2), repeat=k):
            if distinct:
                hits = max(bits[0:2]) + max(bits[2:4])
            else:
                # On a hit of 0, compare 0 with 1. On a miss, compare 1 with 2.
                hits = (1+bits[1]) if bits[0] else (bits[1]+bits[2])
            freq[2-hits] += comb(15-k, 5-sum(bits))
        assert [F(c, comb(15,5)) for c in freq] == [F(c,sum(expected)) for c in expected]
    assert F(10,91) <= F(270,574) <= F(55,91)
    assert (F(425)-23*6)/546 == F(41,78) > F(1,2)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Enable assertions")
    counts()
    for private, t, target in [(0,F(27,112),F(83,168)), (1,F(641,2450),F(622,1225))]:
        assert (1+2*t)/3 == target
        bound = (335-574*t)/364 if private else (425-23*28*t)/546
        assert bound == target
        assert max(second(t, n, d) for d in range(private+1) for n in (15,16)) == target
        print("private question, optimum", private, target)
