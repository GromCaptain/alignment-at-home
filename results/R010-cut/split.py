"""Support and arithmetic checks for split.md. Apache-2.0."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations as choose, product

e, f, x, j, k, l, y, v = range(8)
E = {e, f}
X = {x, j, k, l}
Y = {y, v}
blocks = [set(d) for d in choose(range(8), 4)]


def forced_columns():
    # Project onto the three specified rows. More rows only restrict the result.
    count = Counter()
    for a, b in product(Y, repeat=2):
        rows = [X, {x, j, k, a}, {x, j, l, b}]
        cols = [d for d in blocks if {x, j} <= d and
                all(len(d & r) == 3 for r in rows)]
        count[len(cols)] += 1
        if a == b:
            assert not cols
        else:
            assert len(cols) == 2
            assert {x, j, l, a} in cols and {x, j, k, b} in cols
    return dict(count)


def tables(rows, cols):
    # All local supports on this projection. 3 means the block uses both bits.
    for u in product((1, 2, 3), repeat=len(rows)+len(cols)):
        a, b = u[:len(rows)], u[len(rows):]
        if all(not (a[i] & b[h]) or len(r & c) == 3
               for i, r in enumerate(rows) for h, c in enumerate(cols)):
            yield {(i, h) for i in range(len(rows)) for h in range(len(cols))
                   if a[i] & b[h]}


def transfer(extra):
    # The message names at jk and jl need not correspond. Only the link
    # between X and the candidate column must agree at the two inputs.
    candidate = {j, k, l, extra}
    left = tables([X, {x, j, k, y}], [{x, j, k, v}, candidate, E | {j, k}])
    right = tables([X, {x, j, l, v}, E | {j, l}], [{x, j, l, y}, candidate])
    required = {(0, 0), (1, 0)}
    a, b = [{(0, 1) in t for t in group if required <= t}
            for group in (left, right)]
    assert True not in a & b
    if extra in Y:
        assert not a & b
    return a, b


def estimates():
    # Affine bounds on the closure. The existence estimate for the row
    # through xjk needs strict positivity, so delta = 40 is excluded.
    for delta in (Q(0), Q(40)):
        r = 300 - delta
        assert r - 240 > 0
        assert 2*(240 - (r - 120)) < 240
        assert 240 - 160 - 2*delta >= 0
        assert 120 + 2*delta < 240
    assert 240 - 160 - 2*40 == 0
    # Indicator check for disjoint blocks in the argument at Ex.
    for d in blocks:
        if d.isdisjoint(E | {x}):
            assert (d == {j, k, l, y} or d == {j, k, l, v} or
                    (Y <= d and len(d & X) == 2))


if __name__ == "__main__":
    print("column counts", forced_columns())
    for name, z in zip("efyv", (e, f, y, v)):
        a, b = transfer(z)
        print(name, "jk", sorted(a), "jl", sorted(b), "both", sorted(a & b))
    estimates()
    print("endpoint estimates passed")
