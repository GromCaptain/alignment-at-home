"""Information needed to decide membership in an upward hazard region.
Python 3.10+ standard library. SPDX-License-Identifier: Apache-2.0
"""
from functools import cache
from itertools import combinations, product
from pathlib import Path
import runpy

back = runpy.run_path(str(Path(__file__).with_name("backward.py")))
le, minimum = back["le"], back["minimum"]


def levels(hazards, n):
    if not isinstance(hazards, (list, tuple)):
        raise ValueError("use a reusable list or tuple of hazards")
    return [sorted({0} | {x[i] for x in hazards}) for i in range(n)]


def residual(hazards, local, values, n):
    """Canonical minimal requirements on all remaining sites."""
    other = [i for i in range(n) if i not in local]
    return tuple(minimum(tuple(x[i] for i in other) for x in hazards
                         if le([x[i] for i in local], values)))


def messages(hazards, local, n):
    grid = levels(hazards, n)
    return {residual(hazards, local, xs, n) for xs in product(*(grid[i] for i in local))}


def adaptive(hazards, n):
    """Return exact unit worst query count and a nested optimal threshold tree."""
    grid = levels(hazards, n)
    def bad(indices):
        v = tuple(axis[j] for axis, j in zip(grid, indices))
        return any(le(x, v) for x in hazards)

    @cache
    def visit(lo, hi):
        if bad(lo):
            return 0, True
        if not bad(hi):
            return 0, False
        best = None
        for i in range(n):
            for j in range(lo[i]+1, hi[i]+1):
                a, left = visit(lo, hi[:i]+(j-1,)+hi[i+1:])
                b, right = visit(lo[:i]+(j,)+lo[i+1:], hi)
                cost = 1+max(a,b)
                if best is None or cost < best[0]:
                    best = cost, (i, grid[i][j], left, right)
        return best
    return visit((0,)*n, tuple(len(x)-1 for x in grid))


def classify(tree, values):
    while type(tree) is not bool:
        i, k, left, right = tree
        tree = right if values[i] >= k else left
    return tree


def staircase(hazards):
    """Exact unit worst threshold count and tree for two independent counters."""
    corners = sorted(minimum(hazards))
    if not corners:
        return 0, False
    pts = []
    for i, (x, y) in enumerate(corners):
        if x:
            pts.append((corners[i-1][0] if i else 0, y, False))
        pts.append((x, y, True))
    if corners[-1][1]:
        pts.append((corners[-1][0], 0, False))

    def build(start, end):
        if end == start+1:
            return pts[start][2]
        mid = (start+end)//2
        a, b = pts[mid-1], pts[mid]
        left, right = build(start, mid), build(mid,end)
        if a[0] != b[0]:
            return (0,b[0],left,right)
        return (1,a[1],right,left)
    return (len(pts)-1).bit_length(), build(0,len(pts))


def tests():
    for t in range(1,65):
        hazards = [(i,t-i) for i in range(t+1)]
        assert len(messages(hazards, [0], 2)) == t+1
        cost2, tree = staircase(hazards)
        assert cost2 == (2*t).bit_length()
        for x,y in product(range(t+2), repeat=2):
            assert classify(tree,(x,y)) == (x+y >= t)
        if t <= 12:
            cost, generic = adaptive(hazards,2)
            assert cost == (2*t).bit_length()
            assert all(classify(generic,v)==classify(tree,v)
                       for v in product(range(t+2),repeat=2))
    print("staircases 1..64, exact search 1..12")
    count = 0
    for size in range(6):
        for xs, ys in product(combinations(range(5),size), repeat=2):
            corners = list(zip(xs,reversed(ys)))
            cost, tree = staircase(corners)
            assert adaptive(corners,2)[0] == cost
            for v in product(range(6),repeat=2):
                assert classify(tree,v) == any(le(c,v) for c in corners)
            count += 1
    print("two-axis frontiers", count)
    # All upward predicates on the Boolean cube, directly from truth tables.
    cube = list(product(range(2),repeat=3))
    count = 0
    for bits in product(range(2),repeat=8):
        if any(a>b and le(x,y) for x,a in zip(cube,bits) for y,b in zip(cube,bits)):
            continue
        hazards = minimum([x for x,b in zip(cube,bits) if b])
        _, tree = adaptive(hazards,3)
        assert [classify(tree,v) for v in cube] == list(bits)
        rows = {bits[i:i+2] for i in range(0,8,2)}
        assert len(messages(hazards,[0,1],3)) == len(rows)
        count += 1
    assert count == 20
    print("all monotone three-bit predicates", count)
    # Derive a hazard from real transition semantics. Join x and y, or use z.
    rules = [((1,1,0,0),(0,0,0,1)), ((0,0,1,0),(0,0,0,1))]
    full = back["basis"](rules,(0,0,0,1))
    hazards = minimum(x[:3] for x in full if x[-1]==0)
    assert set(hazards)=={(1,1,0),(0,0,1)}
    assert len(messages(hazards,[0,1],3))==2
    assert adaptive(hazards,3)[0]==3
    # Buying g blocks both ways to the joint route. With the other route,
    # compare the price of blocking the join itself.
    rules = [((1,0,0,0),(0,1,1,0)), ((1,0,0,0),(0,2,1,0)),
             ((0,1,1,0),(0,0,0,1)), ((1,0,0,0),(0,0,0,1))]
    family = back["supports"](rules,(0,0,0,1),(1,0,0,0),[0,0,1,2])
    assert set(family)=={(0,1),(2,)}
    assert back["cheapest"](family,[4,3,2])==(5,(1,2))
    print("join summaries and shared purchases passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    tests()
