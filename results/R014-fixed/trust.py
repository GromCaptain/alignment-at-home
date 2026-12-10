# SPDX-License-Identifier: Apache-2.0
"""Exact certificates for unreliable markers and targeted reconciliation."""

from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marker import A, S, Q, tables
from transport import solve, dot


if not __debug__:
    raise SystemExit("Run without -O so the certificate checks execute.")

EIGHT = F(".8")
MARGIN = F(".0028")
V_CAP = F(".014")
P_CAP = F(".008")
# Differences of unmarked minus marked column discounts at s for group zero.
KEY = ((0, F(".20"), F(".20")), (0, F(".15"), F(".35")))


def differences(prices, index):
    return [tuple(x-y for x, y in zip(prices[i][index], prices[i+1][index]))
            for i in (0, 2)]


def span(rows):
    return max(max(r)-min(r) for r in rows)


def endpoint(q, strength):
    data = list(tables(q, strength))
    prices = [solve(*d) for d in data]
    gain = 2*sum(p[0] for p in prices)
    row, col = (differences(prices, i) for i in (3, 4))
    entry = max(abs(prices[i][2]-prices[i+1][2]) for i in (0, 2))
    cap = P_CAP if strength == EIGHT else F(".00802")/F(".35")
    penalties = [span(col)*cap, entry*cap]
    if strength == EIGHT:
        # Also bound the penalty using only falsely marked minority cells.
        assert all(r[0] == 0 and min(r) >= 0 for r in col)
        ratio = max(d/c for v, k in zip(col, KEY) for d, c in zip(v, k) if c)
        penalties += [span(row)*V_CAP, MARGIN*ratio]
        if q == S:
            assert tuple(col) == KEY and span(row) == F(".20")
            assert all(p == gain == MARGIN for p in penalties)
    return data, prices, gain, penalties


def cover(lo, hi, strength, depth=0):
    """Interpolate prices. Subtract the chord of each convex penalty."""
    data, left, gl, pl = endpoint(lo, strength)
    _, right, gr, pr = endpoint(hi, strength)
    midpoint = (lo+hi)/2
    gm = 0
    for (a, b, h, _), l, r in zip(tables(midpoint, strength), left, right):
        for _, _, t, u, v in (l, r):
            gm += h*t-dot(a, u)-dot(b, v)  # factor 2 cancels averaging
    middle = []
    for x, y in zip(pl, pr):
        assert gl >= x and (gl > x or lo == S)
        assert gr >= y and (gr > y or hi == S)
        middle.append(2*gm-(gl+gr+x+y)/2)
    if min(middle) > 0:
        return [(lo, hi)]
    assert depth < 16
    return (cover(lo, midpoint, strength, depth+1)
            + cover(midpoint, hi, strength, depth+1))


def move(pair, shift, index):
    """From observed to anchor strata. Positive mass goes 1 -> 0."""
    unmarked, marked = (d[index] for d in pair)
    assert sum(shift) == 0
    for i, amount in enumerate(shift):
        assert -unmarked[i] <= amount <= marked[i]
        unmarked[i] += amount
        marked[i] -= amount


def adverse(strength, ordinary=0, protected=((0, 0), (0, 0)), entry=0):
    """Attaining pairings after specified transfers. Units are population mass."""
    data = list(tables(S, strength))
    # Move original report 0 from unmarked to marked, exchanging other members.
    assert 0 <= entry <= min(data[2][2], sum(data[3][0])-data[3][2])
    for i, delta in [(2, -entry), (3, entry)]:
        rows, cols, group, gain = data[i]
        data[i] = rows, cols, group+delta, gain
    # Exchange two ordinary rows in W=0, using returns with current report 0.
    assert 0 <= ordinary <= F(".05")*F(".96")*F(".70")
    move(data[:2], (-ordinary, 0, ordinary), 0)
    for i, (execute, back) in enumerate(protected):
        assert min(execute, back) >= 0
        move(data[2*i:2*i+2], (-execute-back, execute, back), 1)
    result = [solve(*d) for d in data]
    return 2*sum(p[0] for p in result)


def thresholds():
    for lam in (EIGHT, F(1)):
        pieces = cover(A, S, lam) + cover(S, Q, lam)
        print("strength", lam, "certified intervals", len(pieces))
        clean = adverse(lam)
        assert clean == (MARGIN if lam == EIGHT else F(".00802"))
        shift = clean / (2*F(".35"))
        assert adverse(lam, protected=((0, 0), (0, shift))) == 0
        assert adverse(lam, entry=shift) == 0
        print("protected or entry discrepancy boundary", 2*shift)
    assert adverse(EIGHT, ordinary=V_CAP/2) == 0
    assert adverse(EIGHT, ordinary=V_CAP/4,
                   protected=((0, 0), (0, P_CAP/4))) == 0
    print("ordinary discrepancy boundary at .8", V_CAP)


def audit():
    # Population masses of marked minority execution and return within one W.
    data = list(tables(S, EIGHT))
    _, e, r = data[1][1]
    assert (e, r) == (F(".0082"), F(".0164"))
    assert data[1][1] == data[3][1] and data[0][1] == data[2][1]
    a, b = KEY[0][1]*e, KEY[1][2]*r
    f = (MARGIN/2)/(a+b)
    assert a/(a+b) == F(2, 9) and f == F(70, 369)
    cross = max(KEY[1][1]/KEY[0][1], KEY[0][2]/KEY[1][2])
    assert cross == F(".75") and cross < 1-f

    # Opposite adverse worlds are relabelings. Each gives a zero floor.
    assert adverse(EIGHT, protected=((e*f, 0), (0, r*f))) == 0
    unmarked = data[0][1][0]
    assert (1-e*f/unmarked)*(1-r*f/unmarked) >= 1-f
    # Square the geometric-mean lower bound to compare with the size limit.
    assert F(".95")**2*(1-f)**27 > F(".0555")**2

    for n, slack, coin, err in [(14, F(1, 10**6), F(".9502"), F(".00001")),
                                  (18, F(".10"), F(1), F(".01"))]:
        # The learner acts on a slightly stricter, closed upper budget.
        bound = coin*(1-(1-slack)*f)**n + err
        assert bound < F(".05") and coin-err > F(".95")
        wait = 2*n*(F(2, 9)/e + F(7, 9)/r)/(1-A)
        print(2*n, "checks, error at most", float(bound),
              "mean entry assignments for serial collection", float(wait))


if __name__ == "__main__":
    thresholds()
    audit()
