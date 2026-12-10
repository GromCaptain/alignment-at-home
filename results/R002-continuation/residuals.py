# SPDX-License-Identifier: Apache-2.0
"""Reproduce residuals.md with rational arithmetic and no dependencies."""

from fractions import Fraction as F
from itertools import product


def dot(u, v):
    return sum(a * b for a, b in zip(u, v, strict=True))


def solve(A, b):
    """Solve Ax=b by Gaussian elimination on a fresh matrix."""
    m = [list(map(F, row)) + [F(y)] for row, y in zip(A, b, strict=True)]
    for i in range(len(b)):
        j = next(j for j in range(i, len(b)) if m[j][i])
        m[i], m[j] = m[j], m[i]
        pivot = m[i][i]
        m[i] = [z / pivot for z in m[i]]
        for j in range(len(b)):
            if j != i:
                z = m[j][i]
                m[j] = [t - z * u for t, u in zip(m[j], m[i], strict=True)]
    return tuple(row[-1] for row in m)


def weights(K, gamma, Po, Pb):
    """Solve (I-gamma*K)^T w^T = gamma*(Po-Pb)^T."""
    n = len(K)
    transposed = [[int(i == j) - gamma * K[j][i] for j in range(n)]
                  for i in range(n)]
    return solve(transposed, [gamma * (o - b) for o, b in zip(Po, Pb, strict=True)])


def extrema(w, intervals):
    terms = [(wi * lo, wi * hi) for wi, (lo, hi) in zip(w, intervals, strict=True)]
    return sum(map(min, terms)), sum(map(max, terms))


GAMMA = F(1, 2)
PO = (F(3, 4), F(1, 4), 0, 0)
PB = (F(1, 4), F(3, 4), 0, 0)
GAP = F(1, 20)
E = F(1, 16)


def model(delayed):
    # State order L,R,D,Z. D leads to Z in both models.
    next_state = (3, 2 if delayed else 3, 3, 3)
    return [[int(j == k) for j in range(4)] for k in next_state]


def direct(delayed, h):
    """Evaluate the two actions separately by scalar recurrence; no inverse."""
    l, r, d, z = h
    vz = z / (1 - GAMMA)
    vd = d + GAMMA * vz
    vl = l + GAMMA * vz
    vr = r + GAMMA * (vd if delayed else vz)
    v = vl, vr, vd, vz
    return GAP + GAMMA * dot(PO, v), GAMMA * dot(PB, v)


def check(delayed, radius):
    w = weights(model(delayed), GAMMA, PO, PB)
    intervals = ((-E, E), (-E, E), (0, 0), (-radius, radius))
    bounds = extrema(w, intervals)
    gaps = []
    for h in product(*[tuple(dict.fromkeys(i)) for i in intervals]):
        o, b = direct(delayed, h)
        assert o - b == GAP + dot(w, h)
        gaps.append(o - b)
    assert (min(gaps), max(gaps)) == tuple(GAP + z for z in bounds)
    return w, min(gaps), max(gaps)


if __name__ == "__main__":
    for delayed, radius, expected in (
        (False, F(100), ((F(1, 4), -F(1, 4), 0, 0), F(3, 160), F(13, 160))),
        (True, F(3, 20), ((F(1, 4), -F(1, 4), -F(1, 8), F(1, 8)), 0, F(1, 10))),
        (True, F(1, 5), ((F(1, 4), -F(1, 4), -F(1, 8), F(1, 8)), -F(1, 160), F(17, 160))),
    ):
        w, low, high = check(delayed, radius)
        assert (w, low, high) == expected
        print(f"delayed={delayed} radius={radius} w=({', '.join(map(str, w))}) "
              f"estimated gap=[{low}, {high}]")

    assert direct(True, (-E, E, 0, -F(3, 20))) == (-F(1, 32), -F(1, 32))
    assert direct(True, (-E, E, 0, -F(1, 5))) == (-F(17, 320), -F(3, 64))

    # A stochastic cyclic kernel. The Bellman equations imply
    # v(L)-v(R) = h(L)-h(R) + gamma/4 * (v(L)-v(R)).
    K = ((F(1, 2), F(1, 2)), (F(1, 4), F(3, 4)))
    cyc = weights(K, GAMMA, (1, 0), (0, 1))
    assert cyc == (F(4, 7), -F(4, 7))
    assert dot(cyc, (F(2, 9), F(-1, 6))) == GAMMA * (F(2, 9) + F(1, 6)) / (1-GAMMA/4)
    print(f"stochastic cyclic weights=({', '.join(map(str, cyc))})")
