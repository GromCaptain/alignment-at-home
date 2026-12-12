# SPDX-License-Identifier: Apache-2.0
"""R003 r1. Replay the two fixed witnesses using the physical slots in warning.py."""
from fractions import Fraction as Q
from pathlib import Path
from runpy import run_path

# Both sibling files are executable inputs to this check.
slots = run_path(str(Path(__file__).with_name("warning.py")))
order = run_path(str(Path(__file__).with_name("order.py")))
Z, T, s, d = (order[key] for key in ("Z", "T", "s", "d"))
check = order["check"]


def frontier(points):
    hull = []
    for x, y in sorted(set(points)):
        if hull and hull[-1][0] == x:
            continue
        while len(hull) > 1:
            a, b = hull[-2]
            c, e = hull[-1]
            if (e-b)*(x-c) < (y-e)*(c-a):
                break
            hull.pop()
        hull.append((x, y))
    return hull


def add(h, k):
    return frontier((x+a, y+b) for x, y in h for a, b in k)


def height(x, h):
    return next(y+(x-a)*(v-y)/(b-a)
                for (a, y), (b, v) in zip(h, h[1:]) if a <= x <= b)


def game(a, b, c, p, n):
    def group(yes, no, first):
        weights = [yes*(1-a)+no*(1-c), yes*(a-b)+no*c, yes*b]
        points = []
        for row in slots["rows"](first):
            issue = sum(i*w for (i, _), w in zip(row, weights))
            success = sum(j*w for (_, j), w in zip(row, weights))
            points.append((issue, success))
        return frontier(points)

    # In U, allow even the full report. Clip after mixing, then scale by four.
    h = add(group(d, 0, 3), group(0, s, 3))
    cap = Q(1, 50)
    h = [pair for pair in h if pair[0] < cap] + [(cap, height(cap, h))]
    h = [(4*x, 4*y) for x, y in h]
    for yes, no in [(p, 0), (0, n), (s-p, d-n)]:
        h = add(h, group(yes, no, 1))
    return h


def validate(a, b, c, e, pooled):
    limit = d if pooled else e
    slope = Q("0.040387") if pooled else 0
    margins = []
    for i in range(101):
        n = limit*i/100
        for p in (0, limit-n):
            h = game(a, b, c, p, n)
            # Check every vertex above the floor as well as the cut at Z.
            margins.append(min(y-x*T/Z-slope*(e-p-n)
                               for x, y in h+[(Z, height(Z, h))] if x >= Z))
    check(min(margins) > 0)
    print("minimum surplus", len(margins), f"{float(min(margins)):.5g}")


def example(a, b, c):
    e = Q("0.19115")
    low, high = game(a, b, c, 0, e), game(a, b, c, e, 0)
    pooled = frontier(low+high)
    check(height(Z, pooled) < T < min(height(Z, low), height(Z, high)))
    left, right = e*c+2*s*b, (s+e)*b+1-e
    joint = (s-e)*a+d*c
    check((left, 0) in low and (right, joint) in high)
    check(height(Z, pooled) == (Z-left)/(right-left)*joint)
    print("individual and pooled at floor",
          *(f"{float(height(Z, h)/Z):.9f}" for h in (low, high, pooled)))


if __name__ == "__main__":
    print("physical outcome rows", *(len(slots["rows"](t)) for t in (1, 3)))
    a, b, c = (order[key] for key in "ABC")
    validate(a, b, c, order["LOW"], False)
    example(a, b, c)
    u = Q("0.2409")
    t = u*u/(1+u+u*u)
    c = Q("0.20094570")
    validate((u*(1-t)-d*c)/s, t/s, c, Q("0.1186"), True)
