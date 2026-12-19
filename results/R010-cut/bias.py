"""Local projections and endpoint checks for bias.md. Apache-2.0."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations as choose, product

E, X, Y = set("ef"), set("imjk"), set("ab")
i, m, j, k = "imjk"


def project(rows, cols, required):
    # A missing opposite support in this small projection is allowed.
    counts = Counter()
    for assignment in product((1, 2, 3), repeat=len(rows)+len(cols)):
        r, c = assignment[:len(rows)], assignment[len(rows):]
        if any(not (r[p] & c[q]) for p, q in required):
            continue
        if all(not (r[p] & c[q]) or len(a & b) == 3
               for p, a in enumerate(rows) for q, b in enumerate(cols)):
            counts["split" if r[0] == 3 else "single"] += 1
    return counts


def local():
    # At mk, X_i e and X_j z link to X. The other required entries
    # transfer from jk and im respectively.
    by_case = {name: Counter() for name in ("Y", "E", "omit row")}
    for e, y in product(E, Y):
        base = [X, X - {j} | {y}]
        first = X - {i} | {e}
        links = [(0, 0), (0, 1), (1, 1)]
        for z in Y - {y}:
            cols = [first, X - {j} | {z}]
            by_case["Y"].update(project(base+[E | {m, k}], cols, links))
            by_case["omit row"].update(project(base, cols, links))
        for a, f in product(Y, E):
            rows = base + [X - {i} | {a}]
            cols = [first, X - {j} | {f}]
            by_case["E"].update(project(rows, cols, links+[(2, 0)]))
    assert by_case["Y"] == {"split": 8}
    assert by_case["E"] == {"split": 32}
    assert by_case["omit row"]["single"] > 0
    return {name: dict(ct) for name, ct in by_case.items()}


def endings():
    # Keep X unsplit. At im row X_k b forces columns X_j b, X_k c
    # with c != b. At jk try one more partner besides X_i e.
    ct = Counter()
    for a, b, e in product(Y, Y, E):
        c, = Y - {b}
        ri, rk = X - {i} | {a}, X - {k} | {b}
        ci, cj, ck = X - {i} | {e}, X - {j} | {b}, X - {k} | {c}
        both = [(0, 0), (1, 0), (0, 1), (2, 1)]
        at_mj = project([X, ri, rk], [ci, ck], both)["single"]
        assert bool(at_mj) == (a == c)
        ct["mj"] += bool(at_mj)
        # Each candidate checked here must also meet ri at jk.
        for col in [X - {m} | {a}] + [X - {i} | {z} for z in Y - {a}]:
            assert len(ri & col) == 3
            if m not in col:
                rows, cols, pair = [X, rk, E | {i, j}], [ck, col], "ij"
            else:
                rows, cols, pair = [X, ri, E | {m, k}], [col, cj], "mk"
            passed = project(rows, cols, both[:3])["single"]
            ct[pair] += bool(passed)
            assert not (passed and at_mj)
    return dict(ct)


def split_count():
    # At a hypothetical split, each V column through g is disjoint
    # from one of Ep, Eq. Every a column except Eg covers at least one.
    total = 0
    for g0 in choose(X, 2):
        g = set(g0)
        p, q = X - g
        for b in choose(E | X | Y, 4):
            block = set(b)
            if g <= block and len(X & block) == 3 and len(Y & block) == 1:
                assert sum(block.isdisjoint(E | {s}) for s in (p, q)) == 1
            if E <= block and len(X & block) == 2 and block != E | g:
                assert p in block or q in block
            total += 1
    return total


def arithmetic():
    # Limiting values as r decreases to 20/27 and d increases to its cap.
    r = Q(20, 27)
    d = Q(5, 3) - 2*r
    assert d == Q(5, 27) and r == 4*d
    assert r - Q(1, 9) - d == Q(4, 9)
    assert r - Q(1, 3) - d > d
    assert r - Q(1, 3) + r - Q(4, 9) > Q(2, 3)


if __name__ == "__main__":
    print(local())
    print("label choices surviving each input alone", endings())
    print("split membership tests", split_count())
    arithmetic()
    print("endpoint checks passed")
