# SPDX-License-Identifier: Apache-2.0
"""Reproduce the finite-batch results with standard-library exact arithmetic."""

from fractions import Fraction
from itertools import combinations
from math import comb


def choose(n, r):
    return comb(n, r) if 0 <= r <= n else 0


def split_miss(n, reads, targets, bad):
    """Maximum miss over all placements for a frozen target set and random fill."""
    if bad > n - targets:
        return Fraction(0)
    return Fraction(choose(n - reads, bad), choose(n - targets, bad))


def distribution(pairs):
    pairs = list(pairs)
    return [(frozenset(pair), Fraction(1, len(pairs))) for pair in pairs]


def miss(lottery, bad):
    return sum((p for pair, p in lottery if pair.isdisjoint(bad)), Fraction())


def upper(n, reads, targets, alpha=Fraction(1, 20)):
    return max(k for k in range(n + 1) if split_miss(n, reads, targets, k) > alpha)


def verify():
    rows = range(12)
    lotteries = [distribution(combinations(rows, 2)),
                 distribution((0, other) for other in rows[1:]),
                 distribution([(0, 1)])]
    for k in range(13):
        configurations = list(map(frozenset, combinations(rows, k)))
        for targets, lottery in enumerate(lotteries):
            rates = [miss(lottery, bad) for bad in configurations]
            assert max(rates) == split_miss(12, 2, targets, k)
            assert sum(rates) / len(rates) == split_miss(12, 2, 0, k)
    assert [upper(12, 2, t) for t in (0, 1, 2)] == [8, 10, 10]
    assert [upper(12, 2, t, Fraction(1, 10)) for t in (0, 1, 2)] == [7, 9, 10]
    internal = distribution(zip(rows[::2], rows[1::2]))
    cross = distribution(zip(rows[:6], rows[6:]))
    bad = frozenset(rows[:6])
    for lottery in (internal, cross):
        for item in rows:
            assert sum(p for pair, p in lottery if item in pair) == Fraction(1, 6)
    assert [miss(lottery, bad) for lottery in (internal, cross, lotteries[0])] == [
        Fraction(1, 2), Fraction(0), Fraction(5, 22)]
    for targets in (0, 33, 100):
        rates = [split_miss(1000, 167, targets, k) for k in (10, 20)]
        print(targets, *(f"{float(p):.6%}" for p in rates),
              upper(1000, 167, targets))
    assert [upper(1000, 167, t) for t in (0, 33, 100)] == [16, 19, 37]
    assert max(t for t in range(168)
               if split_miss(1000, 167, t, 20) <= Fraction(1, 20)) == 33
    print("All checks passed.")


if __name__ == "__main__":
    verify()
