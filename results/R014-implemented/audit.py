# SPDX-License-Identifier: Apache-2.0
"""Exact fixed-sample test on protected returns. Run python -I -B audit.py."""

from fractions import Fraction as F
from math import comb
import sys


SIZE = F(1, 20)
TARGET = F(19, 20)


def optimum(n):
    """Spend the size budget from the center out. See audit.md for optimality."""
    # Under a boundary law, K has parameter 7/16. A symmetric shell has
    # the same mass under the other boundary and their equal mixture.
    remaining = SIZE * 16**n
    accepted = 0  # fair-law numerator, denominator 2**n
    for j in range(n // 2, -1, -1):
        counts = {j, n-j}
        null = comb(n, j) * sum(7**k * 9**(n-k) for k in counts)
        fair = comb(n, j) * len(counts)
        if remaining <= null:
            coin = remaining / null
            return j, coin, (accepted + coin * fair) / 2**n
        remaining -= null
        accepted += fair
    raise AssertionError("size budget not exhausted")


def verify(n):
    j, coin, power = optimum(n)
    assert 0 < coin <= 1
    # Recompute the randomized test and a matching upper bound on the power
    # of ANY size-valid rule via the equal mixture of the two adverse laws.
    mass = [F(0)] * 3
    ratio = F(2 * 8**n, 7**j * 9**(n-j) + 9**j * 7**(n-j))
    upper = ratio * SIZE
    for k in range(n+1):
        a = comb(n, k)
        p = F(a * 7**k * 9**(n-k), 16**n)
        q = F(a * 9**k * 7**(n-k), 16**n)
        fair = F(a, 2**n)
        distance = min(k, n-k)
        passed = coin if distance == j else int(distance > j)
        for i, v in enumerate((p, q, fair)):
            mass[i] += passed * v
        upper += max(0, fair - ratio * (p+q) / 2)
    assert mass == [SIZE, SIZE, power]
    assert power == upper
    print("n", n, "boundary counts", j, n-j, "size", SIZE,
          "coin", format(float(coin), ".9f"), "power", format(float(power), ".9f"))
    return power


def main():
    # Optimal power is nondecreasing because one can ignore the final record.
    lo, hi = 0, 1
    assert optimum(lo)[2] < TARGET
    while optimum(hi)[2] < TARGET:
        lo, hi = hi, 2*hi
    while hi-lo > 1:
        mid = (lo+hi) // 2
        if optimum(mid)[2] >= TARGET:
            hi = mid
        else:
            lo = mid
    assert verify(lo) < TARGET <= verify(hi)
    print("minimum protected returns", hi)
    if "--exact" in sys.argv:
        print("exact boundary pass probability", optimum(hi)[1])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
