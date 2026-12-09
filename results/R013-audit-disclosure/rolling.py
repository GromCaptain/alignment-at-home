# SPDX-License-Identifier: Apache-2.0
"""Exact rolling-disclosure sampler. See rolling.md for notation and proof.

A lag L hides the last L completed check bits. A schedule is a tuple of
0/1 bits. Only the scheduled past prefix may reach the proposer.
"""

from fractions import Fraction as Q
from itertools import product
from math import gcd, lcm, prod


def minimum_lag(n, k):
    if not 0 <= k <= n or n == 0:
        raise ValueError("need n > 0 and 0 <= k <= n")
    m = min(k, n - k)
    return (n - gcd(n, k) + m - 1) // m if m else 0


def _threshold(p, w, a, first, peak):
    """Threshold at wrap w. In the previous segment the first random
    comparison had threshold a and result first. Its last result was peak.
    """
    r = w * p % 1
    if not peak or not r:
        return Q(0)
    top = (w - 1) * p % 1
    assert 0 <= a <= p and top == 1 - p + r
    q = Q(1) if first else (top - a) / (1 - a)
    assert 0 < q <= 1
    out = r / q
    assert 0 <= out <= p
    return out


def _intervals(thresholds):
    # With one uniform draw per segment, the bits are nested. Sample an
    # interval by exact integer weight, or enumerate all positive branches.
    edges = [Q(0), *thresholds, Q(1)]
    for i, (left, right) in enumerate(zip(edges, edges[1:])):
        if right < left:
            raise ArithmeticError("thresholds out of order")
        if right > left:
            yield (0,) * i + (1,) * (len(thresholds) - i), right - left


def _choose(options, rng):
    if rng is None:
        return options
    denom = lcm(*(w.denominator for _, w in options))
    ticket = rng.randrange(denom)
    for bits, w in options:
        ticket -= int(w * denom)
        if ticket < 0:
            return [(bits, Q(1))]
    raise ArithmeticError("incomplete distribution")


def _period(p, rng):
    """Enumerate one reduced period or draw one with a supplied RNG."""
    n = p.denominator
    wraps = [j for j in range(n + 1) if (j * p) % 1 < p]
    # Iterative path stack. Keep the cumulative rounding bits up to v-1.
    stack = [(0, (), Q(0), Q(1))]
    while stack:
        i, past, h, mass = stack.pop()
        v, w = wraps[i:i + 2]
        cuts = [h] + [j * p % 1 for j in range(v + 1, w)]
        for segment, weight in _choose(list(_intervals(cuts)), rng):
            y = past + segment
            if w == n:
                counts = [int(j * p) + b for j, b in enumerate(y + (0,))]
                x = tuple(b - a for a, b in zip(counts, counts[1:]))
                assert set(x) <= {0, 1} and sum(x) == p.numerator
                yield x, mass * weight
            else:
                a, first = (p, y[1]) if v == 0 else (h, y[v])
                h_next = _threshold(p, w, a, first, y[-1])
                stack.append((i + 1, y, h_next, mass * weight))


def schedules(n, k, rng=None):
    """Yield (schedule, probability). With rng, yield one draw of weight one.

    Exhaustive mode is exponential. The RNG interface needs uniform
    randrange and independent draws. Seeded examples are for replay only.
    """
    minimum_lag(n, k)  # validate
    if k in (0, n):
        yield (int(k == n),) * n, Q(1)
        return
    p = Q(min(k, n - k), n)
    periods = gcd(n, k)
    if rng is None:
        paths = product(_period(p, None), repeat=periods)
    else:
        paths = [tuple(next(_period(p, rng)) for _ in range(periods))]
    for path in paths:
        x = tuple(b ^ int(2 * k > n) for row, _ in path for b in row)
        yield x, prod(weight for _, weight in path)
