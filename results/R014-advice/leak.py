# SPDX-License-Identifier: Apache-2.0
"""Pair-score exposure checks, independent of the score optimizer."""

from fractions import Fraction as F
from itertools import product


if not __debug__:
    raise SystemExit("Run without -O so the checks execute.")

PAIRS = tuple(product((0, 1), repeat=2))
CELLS = tuple(product((0, 1), repeat=3))


def gain(x, s, y):
    defer, fee = F(1, 4), F(1, 20)
    if not x:
        return (defer - fee - (s != y)) / 2
    return -fee if s else defer - fee - y


G = {(x, s, y): 40 * gain(x, s, y) for x, s, y in CELLS}
assert tuple(G.values()) == (4, -16, -16, 4, 8, -32, -2, -2)


def index(j, x, s, y):
    return (2*x+s, 2*x+y, 2*s+y)[j]


def verify(t, probs, rows):
    """Entries are t * probability * score. Intercept is 32/t."""
    assert min(probs) > 0 and sum(probs) == 1
    for p, row in zip(probs, rows):
        assert min(row) >= 0 and max(row) <= t * p
    for z in CELLS:
        assert sum(row[index(j, *z)] for j, row in enumerate(rows)) == 32 + G[z]

    def bias(y, choices):
        total = -32
        for j, (x, s) in enumerate(choices):
            total += rows[j][index(j, x, s, y)] - probs[j] * G[x, s, y]
        return total / 40

    opt = [max(bias(y, seq) for seq in product(PAIRS, repeat=3)) for y in (0, 1)]
    assert opt[0] == bias(0, ((1, 1), (1, 1), (0, 0)))
    assert opt[1] == bias(1, ((0, 0), (0, 0), (1, 1)))
    assert opt[0] <= opt[1]
    return opt


def fixed(b_units):
    k_units = 40 - b_units
    probs = (F(5, 45), F(b_units, 45), F(k_units, 45))
    rows = ((5, 0, 0, 5), (b_units-9, 11, b_units, 0),
            (k_units, 0, 25-b_units, 25))
    opt = verify(45, probs, rows)
    k = probs[2]
    assert opt == [(15 - 6*k)/40, (25 - 14*k)/40]
    return opt[1]


def curve(t):
    # Keep probability-weighted entries fixed past the floor.
    r = min(F(t), F(220, 3))
    length = min(r - 30, 16*r/(r-4))
    k = 1 - max(16, length)/r
    d = min(F(6), r-40)
    e = 12 - 2*d
    a, b = (length-10)/r, (16-d)/r
    w = 36-d-e
    rows = ((d, d+length-20, 0, length-10), (e, 16-d, 16-d, 0),
            (w, 0, w-length, 40-length))
    low, high = verify(t, (a, b, k), rows)
    assert low == (length - 6*k)/40
    assert high == (40 - length - 14*k)/40
    assert high >= 16*k/40 and high >= F(4, 13)
    assert (high == F(4, 13)) == (t >= F(220, 3))
    return high


if __name__ == "__main__":
    assert fixed(11) == F(719, 1800) and fixed(15) == F(31, 72)
    assert F(15, 1000) / fixed(11) == F(27, 719)
    for i in range(41):
        fixed(11 + F(i, 10))
    # The crossing t - 30 = 16t/(t-4) lies between 47.47 and 47.48.
    grid = sorted({F(45) + F(i, 4) for i in range(145)}
                  | {F("47.47"), F("47.48"), F(220, 3), F(1000)})
    values = [curve(t) for t in grid]
    assert values == sorted(values, reverse=True)
    for t in (F(45), F(46), F(50), F(220, 3), F(80)):
        print("scale", 40/t, "minimum worst exposure bias", curve(t))
