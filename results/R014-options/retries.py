# SPDX-License-Identifier: Apache-2.0
"""R014 r1. Two public proposals for the same private requests."""

from fractions import Fraction as F
from itertools import combinations
from math import comb, lcm


def split(cells, jobs, budget):
    # Home slots have the smallest labels. Keep as many as possible in both.
    shared = set(cells[:jobs-1])
    a = shared | {cells[jobs-1]}
    b = shared | {cells[jobs]}
    assert len(a - b) == len(b - a) == 1
    for candidate in (a, b):
        assert len(candidate) == jobs and candidate <= set(cells)
        assert sum(i >= jobs for i in candidate) <= budget


def verify(jobs, budget, size, weights, expected):
    """Enumerate supersets. Count the mass avoiding every pair and triple."""
    homes = (1 << jobs) - 1
    mass = {h: F(w, comb(jobs, h)*comb(16-jobs, size-h)) for h, w in weights.items()}
    scale = lcm(*(p.denominator for p in mass.values()))
    units = {h: int(p*scale) for h, p in mass.items()}
    pairs, triples = {}, {}
    for cells in combinations(range(16), size):
        mask = sum(1 << x for x in cells)
        w = units.get((mask & homes).bit_count(), 0)
        if w:
            split(cells, jobs, budget)
            vacant = [i for i in range(16) if i not in cells]
            for table, j in ((pairs, 2), (triples, 3)):
                for key in combinations(vacant, j):
                    table[key] = table.get(key, 0) + w
    assert len(pairs) == 120 and len(triples) == 560
    # The unnormalized prior is identical on the intersection. After conditioning
    # the smaller mass uses the larger of the two normalization constants.
    worst = F(0)
    for group, common in triples.items():
        norms = [pairs[p] for p in combinations(group, 2)]
        worst = max(worst, 1 - F(common, max(norms)))
    assert worst == expected
    print("jobs, budget, superset size, worst superset TV", jobs, budget, size, worst)


def obstruction():
    # Uniform seven-set, six fixed homes. Match its cubic moment at equality.
    values = [(h-2)*(h-4)*(h-5) for h in range(7)]
    assert min(values[2:]) >= 0
    mean = sum(v*comb(6, h)*comb(10, 7-h) for h, v in enumerate(values))
    assert F(mean, comb(16, 7)) == -1
    print("required cubic mean", F(mean, comb(16, 7)))
    for m in (4, 5, 7):
        distance = 1 - F(comb(13, m), comb(14, m))**2
        assert (distance <= F(1, 2)) == (m <= 4)
        print("jobs, two independent uniform proposals TV", m, distance)
        # All overlap sizes for two m-sets among the 14 unclaimed slots.
        first = set(range(m))
        for offset in range(m+1):
            second = set(range(offset, offset+m))
            seen = sum(x in first or y in second for x in range(14) for y in range(14))
            assert F(seen, 14**2) == distance
        print("rival sequences detected for every overlap", seen, "of", 14**2)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    obstruction()
    verify(1, 1, 2, {0: 1}, F(2, 13))
    verify(2, 2, 3, {0: 1}, F(3, 12))
    verify(4, 3, 5, {1: 1}, F(1, 2))
    verify(5, 4, 7, {1: 5, 2: 4, 3: 6, 4: 1}, F(1, 2))
    verify(6, 5, 7, {1: 1, 2: 3, 3: 2, 4: 2}, F(1, 2))
    verify(7, 5, 8, {2: 2, 3: 3, 4: 3, 5: 2}, F(4, 7))
