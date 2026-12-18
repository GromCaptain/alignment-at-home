# SPDX-License-Identifier: Apache-2.0
"""R014 r1. Exact layout laws for 16 slots and at most two protected choices."""

from fractions import Fraction as F
from itertools import combinations
from math import comb, lcm

N = 16
FIVE = ({2: 355, 3: 5540, 5: 1798},
        {2: 142, 3: 4155, 5: 4495},
        {2: 5, 3: 1662, 5: 6026})


def design(m, weights):
    """Condition a weighted layout on avoiding any pair of requests."""
    for size in range(4):
        for old in range(size+1):
            score = sum(w * F(comb(m-old, m-r) * comb(N-m-size+old, r),
                              comb(m, r) * comb(N-m, r))
                        for r, w in weights.items())
            assert score == sum(weights.values()) * F(comb(N-m, size), comb(N, size))
    # Integer masses after conditioning. The common normalizer cancels.
    result = []
    for u in range(3):
        mass = {r: w * F(comb(m-u, m-r)*comb(N-m-2+u, r),
                         comb(m, r)*comb(N-m, r)) for r, w in weights.items()}
        scale = lcm(*(p.denominator for p in mass.values()))
        result.append({r: int(p*scale) for r, p in mass.items() if p})
    return result


def layouts(m, budget, table, expected):
    """Enumerate actual final layouts. Compare probability masses using integers."""
    original = (1 << m) - 1
    cells = [sum(1 << x for x in group) for group in combinations(range(N), m)]
    moves = [(mask & ~original).bit_count() for mask in cells]
    assert len(cells) == comb(N, m)
    # Each input pair is represented by its bit mask. Count layouts without a cut
    # formula. A law gives equal mass to all valid layouts at each chosen distance.
    laws = {}
    for pair in combinations(range(N), 2):
        denied = sum(1 << i for i in pair)
        weights = table[(denied & original).bit_count()]
        assert max(weights) <= budget and min(weights.values()) > 0
        counts = {r: 0 for r in weights}
        for mask, r in zip(cells, moves):
            if r in weights and not mask & denied:
                counts[r] += 1
        laws[denied] = {r: F(w, counts[r]*sum(weights.values()))
                        for r, w in weights.items()}
    scale = lcm(*(p.denominator for law in laws.values() for p in law.values()))
    units = {d: [int(scale*law.get(j, 0)) for j in range(m+1)]
             for d, law in laws.items()}
    largest = 0
    pair_count = 0
    # Include the 120 pairs, 16 singletons and empty input. Uniformly complete
    # shorter inputs to a pair. Count all neighboring comparisons, not only swaps.
    total = scale * lcm(1, N-1, comb(N, 2))
    masses = {}
    for d, line in units.items():
        values = [0 if d & mask else line[r] * (total//scale)
                  for mask, r in zip(cells, moves)]
        assert sum(values) == total
        masses[d] = values
    for d in [0] + [1 << i for i in range(N)]:
        extensions = [masses[t] for t in laws if d & t == d]
        masses[d] = [sum(col)//len(extensions) for col in zip(*extensions)]
        assert sum(masses[d]) == total
    for left, right in combinations(masses, 2):
        if (left & ~right).bit_count() > 1 or (right & ~left).bit_count() > 1:
            continue
        overlap = sum(x if x < y else y for x, y in zip(masses[left], masses[right]))
        largest = max(largest, total-overlap)
        pair_count += 1
    actual = F(largest, total)
    print("jobs, budget, laws, neighbors, layouts, worst TV",
          m, budget, len(masses), pair_count, len(cells), actual)
    assert (len(masses), pair_count, actual) == (137, 2056, expected)


def upper_overlap():
    """Certificate for five moves. No optimization package needed."""
    alpha = [0, 40, 30, 20, 15, 12]
    beta = [0, 0, 0, 6, 16, 30]
    assert all(0 <= x <= 82 for x in alpha) and all(0 <= y <= 30 for y in beta)
    bounds = [
        max(F(alpha[r]*r, 8) for r in range(6)),
        max(F((82-alpha[r])*(7-r)+beta[r]*(r-1), 7) for r in range(1, 6)),
        max(F((30-beta[r])*(8-r), 8)+F(45*(r-2), 6) for r in range(2, 6))
    ]
    assert bounds == [F(15, 2), F(260, 7), F(45, 2)]
    distance = 1 - sum(bounds)/(82+30+45)
    print("five-move lower bound", distance, "gap", distance-F(4, 7))
    assert distance == F(629, 1099)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    upper_overlap()
    for b in (2, 3, 4):
        layouts(8, b, [{b: 1}]*3, F(8-b, 6))
    layouts(8, 5, FIVE, F(629, 1099))
    layouts(8, 6, design(8, {2: 2, 4: 11, 6: 2}), F(4, 7))
    layouts(7, 5, design(7, {0: 1, 3: 210, 5: 189}), F(1, 2))
    for m, b in ((1, 1), (2, 2), (4, 3), (6, 4)):
        layouts(m, b, [{b: 1}]*3, max(F(m-b, m-2) if m > 2 else F(0),
                                       F(b, N-m-2)))
