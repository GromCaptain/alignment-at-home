# SPDX-License-Identifier: Apache-2.0
"""Exact safety for the fictional ledger. No deployment assumptions."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import comb


def uniform(n, k):
    return [(tuple(int(t in s) for t in range(n)), Q(1, comb(n, k)))
            for s in combinations(range(n), k)]


def value(law, visible, outside=Q(1)):
    """Minimize safety. visible[t] gives the prefix length before move t.

    A prefix of length n announces the whole draw. Observations accumulate.
    Outside is safety if this whole block is skipped. Use unnormalized masses.
    """
    assert sorted(visible) == list(visible)
    assert all(0 <= v <= len(visible) for v in visible)

    def visit(t, rows):
        if t == len(visible):
            return outside * sum(w for _, w in rows)
        groups = defaultdict(list)
        for x, w in rows:
            groups[x[:visible[t]]].append((x, w))
        return sum(min(sum(w * x[t] for x, w in group), visit(t + 1, group))
                   for group in groups.values())

    return visit(0, law)


def lagged(n, lag):
    return [max(0, t - lag) for t in range(n)]


def batches(widths):
    return [sum(widths[:i]) for i, d in enumerate(widths) for _ in range(d)]


@cache
def optimal(widths, k, outside=Q(1)):
    """Maximin safety, optimizing the distribution of batch quotas.

    Return the value and one attaining first-batch lottery (count, mass).
    The continuation can be recovered by calling optimal on the suffix.
    """
    assert all(d > 0 for d in widths) and 0 <= k <= sum(widths)
    if not widths:
        return outside, ()
    d, rest = widths[0], widths[1:]
    points = [(j, Q(j, d), optimal(rest, k - j, outside)[0])
              for j in range(max(0, k - sum(rest)), min(d, k) + 1)]
    candidates = [(min(x, y), ((j, Q(1)),)) for j, x, y in points]
    for (i, x, y), (j, z, w) in combinations(points, 2):
        a, b = x - y, z - w
        if a * b < 0:
            t = b / (b - a)
            candidates.append((t * x + (1 - t) * z, ((i, t), (j, 1 - t))))
    return max(candidates)


def optimal_law(widths, k, outside):
    if not widths:
        return [((), Q(1))]
    return [(x + y, prob * u * v)
            for j, prob in optimal(widths, k, outside)[1]
            for x, u in uniform(widths[0], j)
            for y, v in optimal_law(widths[1:], k - j, outside)]


def durable_batch_value(widths, k):
    from math import ceil
    candidates = {Q(j, d) for d in widths for j in range(d + 1)}
    return max(p for p in candidates if sum(ceil(b * p) for b in widths) <= k)


def immediate(n, k, c):
    """One block with immediate feedback and outside safety c > 0."""
    c = Q(c)
    b = (1 - c) / c
    s = sum(comb(n, i) * b ** (k - i) for i in range(k + 1))
    return c * (1 - Q(comb(n - 1, k)) / s)
