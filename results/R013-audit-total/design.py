# SPDX-License-Identifier: Apache-2.0
"""Optional reconstruction of plans.txt by exact column generation."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product
from math import comb, lcm, prod
from pathlib import Path

START = ((0, 0),) * 4  # (ones, zeros)
TOTALS = (7, 8, 9)


def flip(p):
    return tuple(4-k for k in reversed(p))


@cache
def masses(x):
    out = Counter()
    for c in product(*(range(a, 5-b) for a, b in x)):
        if sum(c) in TOTALS:
            out[tuple(sorted(c))] += prod(comb(4-a-b, n-a) for (a, b), n in zip(x, c))
    return out


# Equalities on symmetrized request probabilities. The reference profile
# for seven is C, for eight D. Complement symmetry covers total nine.
C, D = (1, 2, 2, 2), (1, 2, 2, 3)
low = [p for p in sorted(masses(START)) if sum(p) == 7 and p != C]
mid = [p for p in sorted(masses(START)) if sum(p) == 8 and p <= flip(p) and p != D]
constraints = ([(p, k, C) for p in low for k in (7, 8)]
               + [(p, 8, D) for p in mid]
               + [(p, 7, D) for p in mid if p != flip(p)])
N = len(constraints) + 1


def terminal(x, q):
    def probability(p, k):
        num = (q == k)*masses(x)[p] + (q == 16-k)*masses(x)[flip(p)]
        return Fraction(num, 2*masses(START)[p])
    return [probability(p, k)-probability(ref, k) for p, k, ref in constraints] + [0]


@cache
def children(x):
    return [tuple(tuple(sorted(x[:i]+x[i+1:]+((a+b, z+1-b),))) for b in (0, 1))
            for i, (a, z) in enumerate(x)
            if a+z < 4 and (i == 0 or x[i-1] != x[i])]


@cache
def options(x):
    depth = sum(map(sum, x))
    if depth == 13:
        def valid(q):
            return all(len({sum(abs(a-2) for a in p) > 2
                            for p in masses(x) if (sum(p) == q) == reply}) <= 1
                       for reply in (False, True))
        return [(q, terminal(x, q)) for q in TOTALS if valid(q)]
    if not masses(x):
        return [(7, [0]*N)]
    # For this construction only, start by completing a whole row.
    return [(i, pair) for i, pair in enumerate(children(x))
            if (depth >= 4 or max(map(sum, pair[0])) == depth+1)
            and all(options(y) for y in pair)]


def dot(a, b):
    return sum(u*v for u, v in zip(a, b))


def best_column(weights):
    @cache
    def best(x):
        return max((sum(best(y)[0] for y in data) if i < 7 else dot(data, weights), i)
                   for i, data in options(x))

    plan = {}

    @cache
    def vector(x):
        i = plan[x] = best(x)[1]
        if i >= 7:
            return terminal(x, i)
        a, b = children(x)[i]
        return [v+w for v, w in zip(vector(a), vector(b))]

    col = vector(START)
    col[-1] = 1  # Normalization is charged once per plan.
    best.cache_clear()
    vector.cache_clear()
    return col, plan


def mixture():
    # Start with identity columns as placeholders. Exchange them for plans
    # until all positive mass is on plans. Only a successful witness is used.
    inv = [[Fraction(i == j) for j in range(N)] for i in range(N)]
    basis = [None]*N
    for step in range(300):
        artificial = [i for i in range(N) if basis[i] is None]
        w = [sum(inv[i][j] for i in artificial) for j in range(N)]
        if w[-1] == 0:
            print("exchanges", step)
            return [(row[-1], p) for row, p in zip(inv, basis) if row[-1]]
        col, plan = best_column(w)
        assert dot(col, w) > 0
        d = [dot(row, col) for row in inv]
        # Lexicographic ratio test.
        leave = min((row[-1]/d[i], tuple(a/d[i] for a in row), i)
                    for i, row in enumerate(inv) if d[i] > 0)[-1]
        inv[leave] = [a/d[leave] for a in inv[leave]]
        for j in range(N):
            if j != leave and d[j]:
                inv[j] = [a-d[j]*b for a, b in zip(inv[j], inv[leave])]
        basis[leave] = plan
    raise RuntimeError("Exchange limit reached")


def encode(plan):
    seen = set()

    def visit(x):
        if x in seen:
            return ""
        seen.add(x)
        i = plan[x]
        return str(i) + ("".join(visit(y) for y in children(x)[i]) if i < 7 else "")

    return visit(START)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    mix = mixture()
    scale = lcm(*(w.denominator for w, _ in mix))
    lines = [f"{int(w*scale)} {encode(plan)}" for w, plan in mix]
    assert lines == Path(__file__).with_name("plans.txt").read_text(encoding="ascii").splitlines()
    print(len(lines), "plans match")
