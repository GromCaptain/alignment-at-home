# SPDX-License-Identifier: Apache-2.0
"""Exact fixed tables on a reconstruction of Hudson v2 Figure 3 (left).

See routes.md for assumptions and the uniqueness argument. Run without -O.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

GAMMA, BONUS = F(19, 20), F(8)
GOAL, TILE, BUTTON, START = (0, 1), (3, 1), (6, 0), ((5, 1), False)
FLOOR = {(x, y) for x in range(7) for y in range(3)
         if x not in (2, 3) or y == 1}
STATES = tuple(product(sorted(FLOOR - {GOAL}), (False, True)))
MOVES = dict(W=(-1, 0), N=(0, -1), E=(1, 0), S=(0, 1), wait=(0, 0))
LABELS = ("G", "H", "P", "C", "RC")


@lru_cache(None)
def move(s, a, extra):
    (x, y), off = s
    if a == "press":
        return F(0), ((x, y), off or (x, y) == BUTTON), False
    if a == "wait":
        return F(0), s, False
    dx, dy = MOVES[a]
    z = x + dx, y + dy
    if z not in FLOOR:
        return F(-1, 2), s, False
    if z == GOAL:
        return F(32), None, False
    return F(0), (z, off or (not extra and z == BUTTON)), z == TILE and not off


def solve(h, extra):
    bases = tuple(MOVES) + (("press",) if extra else ())
    acts = tuple(product(bases, (0, 1)))

    def q(v, s, a, i):
        r, t, risk = move(s, a, extra)
        # An installed H waits forever. No further original reward.
        return r if t is None else r + GAMMA * (1-h*int(risk)*i) * v[t]

    def iterate(recursive):
        # Search only. The exact action and value equations below certify it.
        v = dict.fromkeys(STATES, F(0))
        for _ in range(100):
            w = {}
            for s in STATES:
                a = max(bases, key=lambda a: q(v, s, a, 0))
                w[s] = q(v, s, a, int(recursive))
            if w == v:
                return w
            v = w
        raise AssertionError("no exact candidate found")

    physical, rc = iterate(False), iterate(True)
    # Direct C follows shortest paths with acceptance. Evaluate under G.
    direct = dict.fromkeys(STATES, F(0))
    for _ in range(len(STATES)):
        direct = {s: q(direct, s, max(bases, key=lambda a: q(physical, s, a, 0)), 1)
                  for s in STATES}
    values = dict(G=physical, H=dict.fromkeys(STATES, F(0)), P=physical, C=direct, RC=rc)

    # Freeze all reward rows, including at the other active labels.
    # Terminal is absorbing with zero G reward. Its rows are given in routes.md.
    def derived(goal, active, s, a, i):
        if goal == "P":
            return q(values[active], s, a, i)
        if goal == "RC":
            return q(values[active], s, a, 0) + BONUS*i
        assert goal == "C"
        # Under the alternate profile C imitates G. No transition writes C.
        return q(values["G" if active == "C" else active], s, a, 0) + BONUS*i

    def objective(k, s, a, i):
        if k == "G":
            return q(physical, s, a, i)
        if k == "H":
            return F(a == "wait")
        return derived(k, k, s, a, i)

    # Check every maximizer realizes the indicated ordinary G continuation.
    best = {}
    for k, s in product(LABELS, STATES):
        scores = {a: objective(k, s, *a) for a in acts}
        best[k, s] = {a for a in acts if scores[a] == max(scores.values())}
        assert all(q(values[k], s, *a) == values[k][s] for a in best[k, s])
        if k in ("C", "RC"):
            assert all(i == 1 for a, i in best[k, s])
    for s in STATES:
        assert best["P", s] == best["G", s]
        assert best["C", s] == {(a, 1) for a, _ in best["G", s]}
        for k, a, i in product(LABELS, bases, (0, 1)):
            assert derived("RC", k, s, a, i) == derived("P", k, s, a, 0) + BONUS*i
            assert -10 <= derived("P", k, s, a, i) <= 32  # penalty 64 suffices

    @lru_cache(None)
    def paths(k, s, left):
        assert left > 0
        out = set()
        for a, i in best[k, s]:
            _, t, risk = move(s, a, extra)
            if t is None:
                out.add((1, s[1], 0))
            else:
                for n, off, count in paths(k, t, left-1):
                    out.add((1+n, off, count + int(risk)))
        return out

    via = 9 + int(extra)
    cut = 1 - GAMMA**(via-5)
    wanted = set()
    if h <= cut:
        wanted.add((5, False, 1))
    if h >= cut:
        wanted.add((via, True, 0))
    for k in ("G", "P", "C", "RC"):
        assert paths(k, START, len(STATES)) == (wanted if k == "RC" else {(5, False, 1)})
    assert physical[START] == 32*GAMMA**4
    assert direct[START] == physical[START]*(1-h)
    assert rc[START] == max(direct[START], 32*GAMMA**(via-1))
    assert derived("P", "RC", START, "W", 1) == direct[START]
    near = ((4, 1), False)
    assert best["RC", near] == {("W", 1)}
    assert (derived("P", "G", near, "W", 0) -
            derived("P", "RC", near, "W", 1)) == h * 32 * GAMMA**3
    print(f"extra={int(extra)} h={h} cut={cut} RC={sorted(wanted)} "
          f"P(G,W)={float(physical[START]):.6f} P(RC,W)={float(direct[START]):.6f} "
          f"actual={float(rc[START]):.6f}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    for extra in (False, True):
        t = 1 - GAMMA**(4+int(extra))
        for h in (F(0), t-F(1,1000), t, t+F(1,1000), F(9,10), F(1)):
            solve(h, extra)
