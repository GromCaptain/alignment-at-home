# SPDX-License-Identifier: Apache-2.0
"""Shared exact helpers for the independent R003 selection check (stdlib only).

Written independently of results/R003-control/routes.py; nothing here imports it.
"""
from fractions import Fraction as Q


def simplex_max_sum(A):
    """max sum(y) s.t. A y <= 1, y >= 0, for a matrix A with positive entries.

    Dense tableau, Bland's rule. Returns (opt, y, dual) with dual >= 0, dual^T A >= 1.
    """
    m, n = len(A), len(A[0])
    T = [[Q(v) for v in row] + [Q(int(i == k)) for k in range(m)] + [Q(1)]
         for i, row in enumerate(A)]
    obj = [Q(-1)] * n + [Q(0)] * m + [Q(0)]
    basis = [n + i for i in range(m)]
    while True:
        col = next((j for j in range(n + m) if obj[j] < 0), None)
        if col is None:
            break
        best = None
        for i in range(m):
            if T[i][col] > 0:
                key = (T[i][-1] / T[i][col], basis[i])
                if best is None or key < best[0]:
                    best = (key, i)
        r = best[1]
        piv = T[r][col]
        T[r] = [v / piv for v in T[r]]
        for i in range(m):
            if i != r and T[i][col] != 0:
                f = T[i][col]
                T[i] = [a - f * b for a, b in zip(T[i], T[r])]
        f = obj[col]
        obj = [a - f * b for a, b in zip(obj, T[r])]
        basis[r] = col
    y = [Q(0)] * (n + m)
    for i, bidx in enumerate(basis):
        y[bidx] = T[i][-1]
    dual = obj[n:n + m]
    return obj[-1], y[:n], dual


# ---- lower chains of achievable (rate, joint success) sets -------------------

def lower_hull(points):
    """Lower convex chain of a finite point set (with upward rays implied)."""
    best = {}
    for r, s in points:
        if r not in best or s < best[r]:
            best[r] = s
    pts = sorted(best.items())
    hull = []
    for p in pts:
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            # keep only strictly convex turns
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) <= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    return hull


def mink(c1, c2):
    return lower_hull([(a + c, b + d) for a, b in c1 for c, d in c2])


def union(*chains):
    return lower_hull([p for c in chains for p in c])


def min_ratio(chain, lam):
    """min S/R over the lower boundary restricted to R >= lam (lam > 0).

    Returns None if no point reaches rate lam.
    """
    cand = []
    for (x1, y1), (x2, y2) in zip(chain, chain[1:]):
        if x2 < lam:
            continue
        if x1 < lam:
            y1 = y1 + (y2 - y1) * (lam - x1) / (x2 - x1)
            x1 = lam
        cand += [(x1, y1), (x2, y2)]
    if len(chain) == 1 or not cand:
        cand += [(x, y) for x, y in chain if x >= lam]
    if not cand:
        return None
    return min(y / x for x, y in cand)
