# SPDX-License-Identifier: Apache-2.0
"""Exact enumeration for tiny affine models in regions.md. Python 3.10+."""

from fractions import Fraction as F
from itertools import combinations, product
from typing import NamedTuple


def rational(x):
    if not isinstance(x, (int, F, str)):
        raise TypeError("Use integers, Fractions or rational strings")
    return F(x)


class Affine(tuple):
    """Coefficients (constant, v[0] coefficient, ..., v[n-1] coefficient)."""

    def __new__(cls, *entries):
        return super().__new__(cls, map(rational, entries))

    def __call__(self, v):
        return self[0] + sum(a * x for a, x in zip(self[1:], v, strict=True))

    def __sub__(self, other):
        return Affine(*(x-y for x, y in zip(self, other, strict=True)))


def coord(n, i):
    return Affine(0, *(int(j == i) for j in range(n)))


class Region(NamedTuple):
    pairs: tuple       # lower and upper action names at each state
    constraints: tuple  # affine forms required to be nonnegative
    vertices: tuple


def intersection(rows):
    """Unique common zero of n affine forms in n unknowns, or None."""
    m = [list(row[1:]) + [-row[0]] for row in rows]
    for i in range(len(m)):
        j = next((j for j in range(i, len(m)) if m[j][i]), None)
        if j is None:
            return None
        m[i], m[j] = m[j], m[i]
        pivot = m[i][i]
        m[i] = [x / pivot for x in m[i]]
        for j in range(len(m)):
            if j != i:
                z = m[j][i]
                m[j] = [x-z*y for x, y in zip(m[j], m[i], strict=True)]
    return tuple(row[-1] for row in m)


def corners(n, constraints):
    """Lower-dimensional faces and points also have n independent active rows."""
    found = set()
    for active in combinations(constraints, n):
        v = intersection(active)
        if v is not None and all(row(v) >= 0 for row in constraints):
            found.add(v)
    return tuple(sorted(found))


def check_game(game, gamma):
    if not game or not 0 <= gamma < 1:
        raise ValueError("Need states and 0 <= gamma < 1")
    for actions in game:
        if not actions:
            raise ValueError("Empty action set")
        for f, t in actions.values():
            for row in (f, t):
                if not isinstance(row, Affine) or len(row) != len(game)+1:
                    raise ValueError("Expected affine row with one coefficient per state")
                if min(row[1:]) < 0 or sum(row[1:]) > gamma:
                    raise ValueError("Invalid discounted continuation weights")


def regions(game, gamma, allowed=None, extra=()):
    """Yield every nonempty pair region. Extra inequalities use the >= 0 convention.

    game[i][a] = (f, t). allowed restricts played support only. ALL actions
    in the game still participate in the f comparison.
    """
    check_game(game, rational(gamma))
    n = len(game)
    extra = tuple(extra)
    if not all(isinstance(row, Affine) and len(row) == n+1 for row in extra):
        raise ValueError("Invalid additional constraint")
    if allowed is None:
        allowed = game
    menus = []
    for actions, subset in zip(game, allowed, strict=True):
        names = tuple(subset)
        if not set(names) <= actions.keys():
            raise ValueError("Unknown allowed action")
        menus.append(tuple(product(names, repeat=2)))
    for pairs in product(*menus):
        rows = list(extra)
        for i, (lo, hi) in enumerate(pairs):
            actions = game[i]
            fl, tl = actions[lo]
            fh, th = actions[hi]
            # lo dominates every base and hi is tied with lo.
            rows.extend(fl - f for f, _ in actions.values())
            rows.extend((fh - fl, coord(n, i) - tl, th - coord(n, i)))
        if any(not any(r[1:]) and r[0] < 0 for r in rows):
            continue
        constraints = tuple(dict.fromkeys(r for r in rows if any(r[1:])))
        vs = corners(n, constraints)
        if vs:
            yield Region(pairs, constraints, vs)


def witness(game, region, v):
    """Recover one policy with at most two positive entries per state."""
    v = tuple(map(rational, v))
    if len(v) != len(game) or any(row(v) < 0 for row in region.constraints):
        raise ValueError("Point outside region")
    policy = []
    for i, (lo, hi) in enumerate(region.pairs):
        l, h = game[i][lo][1](v), game[i][hi][1](v)
        if l == h:
            policy.append({lo: F(1)})
        else:
            a = (h-v[i])/(h-l)
            policy.append({b: w for b, w in ((lo, a), (hi, 1-a)) if w})
    return tuple(policy)


def check_policy(game, v, policy):
    """Re-evaluate from the policy alone by solving its linear Bellman equations."""
    equations = []
    for i, (actions, mix) in enumerate(zip(game, policy, strict=True)):
        assert sum(mix.values()) == 1 and min(mix.values()) > 0
        best = max(f(v) for f, _ in actions.values())
        assert all(actions[a][0](v) == best for a in mix)
        row = Affine(*(sum(w * actions[a][1][j] for a, w in mix.items())
                       for j in range(len(game)+1)))
        equations.append(coord(len(game), i) - row)
    assert intersection(equations) == v


def bounds(cells, objective):
    """Sharp bounds for ONE affine objective over the union, or None if empty."""
    values = [objective(v) for c in cells for v in c.vertices]
    return (min(values), max(values)) if values else None


def losses(game, prescribed):
    """Signed competitor-minus-prescribed scores, indexed by state and both bases."""
    return {(i, b, a): f - actions[b][0]
            for i, (actions, support) in enumerate(zip(game, prescribed, strict=True))
            for b in support for a, (f, _) in actions.items()}


def same(row):
    return row, row


def example(kind, cash=None):
    """One loop state X, optionally preceded by a decision at R (index 0)."""
    lead = () if cash is None else (0,)
    half = F(1, 2)

    def loop(r):
        return Affine(r, *lead, half)

    def end(r):
        return Affine(r, *lead, 0)

    x = {"wait": same(loop(0))}
    if kind == "risk":
        x.update(risk=(loop("3/5"), end("3/5")), exit=same(end(1)))
    elif kind == "twins":
        x.update(exposed=(loop(1), end(1)), quiet=same(loop(1)))
    else:
        raise ValueError(kind)
    if cash is None:
        return (x,)
    r = {"enter": same(Affine(0, 0, half)), "cash": same(end(cash)),
         "wait": same(Affine(0, half, 0))}
    return r, x


def fmt(v):
    return "(" + ", ".join(map(str, v)) + ")"


def run():
    if not __debug__:
        raise SystemExit("Run without -O so the checks are enabled")
    gamma = F(1, 2)

    def inspect(name, game):
        cells = list(regions(game, gamma))
        print(name)
        for cell in cells:
            print(" ", cell.pairs, "vertices", ", ".join(map(fmt, cell.vertices)))
            for v in cell.vertices:
                check_policy(game, v, witness(game, cell, v))
        return cells

    g = example("risk")
    cells = inspect("mixed only", g)
    v = (F(4, 5),)
    assert len(cells) == 1 and cells[0].vertices == (v,)
    assert witness(g, cells[0], v) == ({"risk": gamma, "exit": gamma},)
    assert all(not list(regions(g, gamma, allowed=[{a}])) for a in g[0])

    g = example("twins")
    cells = inspect("continuum", g)
    assert bounds(cells, coord(1, 0)) == (1, 2)
    line = next(c for c in cells if c.vertices == ((F(1),), (F(2),)))
    interior = (F(3, 2),)
    mix = witness(g, line, interior)
    assert mix == ({"exposed": F(1, 3), "quiet": F(2, 3)},)
    check_policy(g, interior, mix)

    for kind, cash, base, expected in (
        ("risk", "1/2", "risk", (F(1, 10), F(1, 10))),
        ("twins", "3/4", "quiet", (F(-1, 4), F(1, 4))),
    ):
        g = example(kind, cash)
        cells = inspect("upstream " + kind, g)
        terms = losses(g, ({"enter"}, {base}))
        gap = terms[0, "enter", "cash"]
        span = bounds(cells, gap)
        assert span == expected and not all(bounds(cells, t)[1] <= 0 for t in terms.values())
        # One common completion keeping *all* prescribed bases optimal.
        joint = list(regions(g, gamma, extra=[Affine(*(-x for x in t)) for t in terms.values()]))
        assert bool(joint) == (kind == "twins")
        print("  cash minus enter", fmt(span), "joint lift feasible", bool(joint))
        if kind == "risk":
            assert {v for c in cells for v in c.vertices} == {(gamma, F(4, 5))}
        else:
            assert bounds(joint, coord(2, 1)) == (F(3, 2), F(2))
            # Force equality at a prescribed interior point and recover its policy.
            cut = Affine("-7/4", 0, 1)
            sliced = list(regions(g, gamma, extra=[cut, Affine("7/4", 0, -1)]))
            target = (F(7, 8), F(7, 4))
            assert {v for c in sliced for v in c.vertices} == {target}
            check_policy(g, target, witness(g, sliced[0], target))


if __name__ == "__main__":
    run()
