# SPDX-License-Identifier: Apache-2.0
"""Optimize a two-adviser private lottery with aggregate and subgroup caps."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native import ARMS, HALF, KEEP, TABLE, margins
from refusals import conceal, partial


def points(hidden, group, fee):
    """Entries give population harm, harm inside the group, and net gain."""
    masked = [tuple(a if u in group else 0 for u, a in enumerate(arm)) for arm in ARMS]
    points = {}
    for label, p in (("A", 1), ("B", 0), ("half", HALF)):
        weights = (p, 1-p)
        harm = partial(ARMS, weights, *hidden, KEEP)
        local = partial(masked, weights, *hidden, KEEP)
        switches = sum(w*sum(a) for w, a in zip(weights, ARMS))
        points[label] = (harm, local, switches-2*harm)
    points["other"] = (0, 0, max(0, 1000-sum(KEEP)-fee))
    return points


def optimize(points, cap, group_cap):
    # Each side of p=1/2 is a triangle of probabilities (left, half, other).
    # Coordinates are shares assigned to the named pure policy and half lottery.
    # All objectives and constraints are affine inside each triangle.
    candidates = []
    for pure in ("A", "B"):
        h, g, v = points[pure]
        m, j, w = points["half"]
        other = points["other"][2]
        lines = [(-1, 0, 0), (0, -1, 0), (1, 1, 1),
                 (h, m, cap), (g, j, group_cap)]
        for (a, b, t), (c, d, s) in combinations(lines, 2):
            det = a*d-b*c
            if not det:
                continue
            x, y = Q(t*d-b*s, det), Q(a*s-t*c, det)
            if all(a*x+b*y <= t for a, b, t in lines):
                share_a = y/2 + (x if pure == "A" else 0)
                share_b = y/2 + (x if pure == "B" else 0)
                gain = x*v+y*w+(1-x-y)*other
                candidates.append((gain, share_a, share_b, 1-x-y))
    return max(candidates)


def check_choices():
    # Check each reported optimum against all implementable assignments on a
    # separate finite probability grid, evaluating common harm at the actual
    # probabilities instead of interpolating the triangle boundaries.
    cases = 0
    scale = 12
    for d in (0, 15):
        hidden = conceal(TABLE, {(0, 0): d, (3, 2): d})
        masked = [tuple(a if u == 1 else 0 for u, a in enumerate(arm)) for arm in ARMS]
        grid = []
        for a in range(scale+1):
            for b in range(scale+1-a):
                share = Q(a+b, scale)
                w = (Q(a, a+b), Q(b, a+b)) if share else (HALF, HALF)
                h = share*partial(ARMS, w, *hidden, KEEP)
                g = share*partial(masked, w, *hidden, KEEP)
                switches = (a*sum(ARMS[0])+b*sum(ARMS[1]))/Q(scale)
                grid.append((share, h, g, switches-2*h))
        for fee in (395, 430, 500, 700):
            options = points(hidden, {1}, fee)
            for cap in (0, 100, 125, 165, 1000):
                for group_cap in (0, 20, 40, 1000):
                    gain, a, b, other = optimize(options, cap, group_cap)
                    share = a+b
                    assert 0 <= share <= 1 and other == 1-share
                    w = (a/share, b/share) if share else (HALF, HALF)
                    h = share*partial(ARMS, w, *hidden, KEEP)
                    g = share*partial(masked, w, *hidden, KEEP)
                    assert h <= cap and g <= group_cap
                    assert gain == a*sum(ARMS[0])+b*sum(ARMS[1])-2*h+other*options["other"][2]
                    assert gain >= max(v+(1-x)*options["other"][2] for x, h, g, v in grid
                                       if h <= cap and g <= group_cap)
                    cases += 1
    print("decision settings checked against 91 directly evaluated assignments each", cases)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    check_choices()
    for d, fee, cap, group_cap in ((0,430,125,1000), (0,395,125,1000), (11,430,125,1000),
                                  (12,430,125,1000), (15,500,125,1000), (0,430,125,40),
                                  (0,430,125,20), (0,500,125,40)):
        hidden = conceal(TABLE, {(0, 0): d, (3, 2): d})
        options = points(hidden, {1}, fee)
        print("missing", 2*d, "fee", fee, "caps", cap, group_cap,
              "gain,A,B,other", *(str(q) for q in optimize(options, cap, group_cap)))
    print("full-data points for row 1", points(conceal(TABLE, {}), {1}, 430))
    empty = tuple((0, 0, 0) for _ in TABLE)
    print("all pairs unavailable", points((empty, *margins(TABLE)), {1}, 430))
