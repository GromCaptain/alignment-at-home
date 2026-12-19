# SPDX-License-Identifier: Apache-2.0
"""Projections in maximum.md. Codex via GromCaptain. Standard library only."""
from itertools import combinations, product

E, X, Y = (frozenset(s) for s in ((0, 1), (2, 3, 4, 5), (6, 7)))
i, m, j, k = sorted(X)
im, jk = {i, m}, {j, k}
mk, ij, mj, ik = {m, k}, {i, j}, {m, j}, {i, k}
first, second = (mk, ij), (mj, ik)
pairs = [frozenset(p) for p in combinations(sorted(X), 2)]


def block(x, y):
    return (X - {x}) | {y}


def fits(rows, cols):
    # Columns with three from X here are all declared partners of X.
    # At im and jk the major column forces every selected X_x y row
    # present to have the same links there as X. Transfer those links.
    required = set()
    for g in (im, jk):
        for a in rows:
            if g <= a and a & Y:
                for b in cols:
                    if g <= b and len(b & X) == 3:
                        if len(a & b) != 3:
                            return False
                        required.add((a, b))

    def local(g):
        active = [b for b in cols if g <= b]
        # X uses only message 1 here. A partner can also use message 2.
        choices = [(1, 3) if len(b & X) == 3 else (2,) for b in active]
        for masks in product(*choices):
            for a in rows:
                if not g <= a or a == X:
                    continue
                allowed = 3
                for b, mask in zip(active, masks):
                    if len(a & b) != 3:
                        allowed &= ~mask
                if not allowed or any((a, b) in required and not (mask & allowed)
                                      for b, mask in zip(active, masks)):
                    break
            else:
                return True
        return False

    return all(local(g) for g in pairs)


def projections():
    # Keep one representative for each nonempty s and each listed partner
    # type. This is a relaxation, with other blocks and links omitted.
    count = [0] * 5
    endings = (None, 0, 1, 6, 7)
    rare = (None, 6, 7)
    for a, b, c in product(Y, rare, rare):
        if b is None and c is None:
            continue
        selected = [block(x, y) for x, y in ((i, a), (j, b), (k, c))
                    if y is not None]
        for match in (first, second):
            rows = [X, *selected, *(E | g for g in match)]
            for u, v, t, z in product(endings, endings, rare, rare):
                if u is None and v is None or t is None and z is None:
                    continue
                if sum(x is None for x in (u, v, z)) > 1:
                    continue
                cols = [E | im, E | jk, block(i, 0)]
                cols += [block(x, y) for x, y in ((j, u), (k, v), (i, t), (m, z))
                         if y is not None]
                count[0] += 1
                if not fits(rows, cols):
                    continue
                count[1] += 1
                assert (u is None) != (v is None)
                assert {u, v} - {None} <= Y
                # Normalize the surviving partner at im to omit j.
                if u is None:
                    continue
                count[2] += 1
                assert z == a
                if b is not None:
                    assert u == a and match == second
                    assert not fits(rows, cols + [E | mk])
                else:
                    assert u == c
                    if a == c:  # excluded by the positive weight for each ending
                        count[3] += 1
                        continue
                if match == first:
                    assert b is None and t is None
                if t is not None:
                    assert t != a
                count[4] += 1
    print("tried, supported, normalized, same ending discarded, left:", count)
    assert count[-1]


def membership():
    # Direct coefficient checks for the per-ending identity and triple cap.
    n = 0
    for digits in combinations(range(8), 4):
        d = frozenset(digits)
        for y in Y:
            inside = int(y in d and len(d & X) == 3)
            cross = int(E <= d and y in d and len(d & Y) == 1)
            h = int(d == E | Y)
            both = int(Y <= d and len(d & X) == 2)
            # Sum the right side with the weights to get 7/3 - 2.
            assert inside - cross - h + both == (
                int(y in d) * (1 - len(E & d)))
            n += 1
        for x in X:
            if X - {x} <= d:
                assert d == X or len(E & d) == 1 or len(Y & d) == 1
            if len(d & X) == 3 and not d & E and x not in d:
                assert not d & (E | {x})
    print("per-ending coefficients:", n)


if __name__ == "__main__":
    membership()
    projections()
