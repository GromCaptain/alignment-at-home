# SPDX-License-Identifier: Apache-2.0
"""Finite steps for pairs.md. Codex via GromCaptain. No external inputs."""
from fractions import Fraction as Q
from itertools import combinations, product

ids = frozenset(range(8))
E, X, Y = (frozenset(s) for s in ((0, 1), (2, 3, 4, 5), (6, 7)))


def subsets(s, k):
    return [frozenset(c) for c in combinations(sorted(s), k)]


def check_identities():
    """Reduce linear identities modulo the 28 pair equations, including constants."""
    blocks = subsets(ids, 4)
    basis = {}

    def reduce_row(row):
        for p, line in basis.items():
            if row[p]:
                row = [a - row[p] * b for a, b in zip(row, line)]
        return row

    for pair in subsets(ids, 2):
        row = reduce_row([Q(pair <= b) for b in blocks] + [Q(-1)])
        pivot = next(i for i, v in enumerate(row[:-1]) if v)
        basis[pivot] = [v / row[pivot] for v in row]
    assert len(basis) == 28

    def residuals(b, g):
        # Entries linear in one block weight, then the constant column.
        if b is None:
            return (Q(-5, 3), Q(-2, 3), Q(-5, 3), Q(-2, 3), Q(-2, 3))
        m, z = sorted(X - g)
        a = int(E <= b and not b & Y)
        d = int(Y <= b and not b & E)
        h, w = int(b == E | Y), int(b == X)
        u = int(len(b & X) == 3 and bool(b & E))
        s = int(len(b & X) == 3 and bool(b & Y))
        smz = int(s and g <= b)
        cmz = int(E <= b and len(b & Y) == 1 and bool(b & {m, z}))
        dg = int(b == Y | g)
        dmz = int(b == Y | {m, z})
        return (u + 2*a + d - h, a + d - h - w, s + a + 2*d - h,
                int(E | {m} <= b) + int(not b & (E | {m})),
                w + smz + dg + cmz - dmz + h
                + int(b == E | {m, z}) - int(b == E | g))

    count = 0
    for g in subsets(X, 2):
        for row in zip(*(residuals(b, g) for b in blocks + [None])):
            assert not any(reduce_row(list(map(Q, row)))), (g, count)
            count += 1
    print("pair rank, identities:", len(basis), count)


def check_edges():
    edges = subsets(X | Y, 2)

    def families(pool):
        for k in range(2, len(pool) + 1):
            for family in combinations(pool, k):
                if not set.intersection(*map(set, family)):
                    yield family

    count = 0
    for left in families(edges):
        legal = [e for e in edges if all(len(e & f) == 1 for f in left)]
        for right in families(legal):
            span = frozenset.union(*left)
            assert span == frozenset.union(*right) and len(span) == 4
            for side in (left, right):
                assert any(not a & b for a, b in combinations(side, 2))
                # Partition into at most two classes of pairwise disjoint edges.
                assert len({frozenset((e, span - e)) for e in side}) <= 2
            count += 1
    print("ordered rectangles without a common endpoint on either side:", count)


def check_last_step():
    # m=2, i=3, j=4, k=5. Each mask is first only, second only, or both.
    m, i, j, k = sorted(X)
    u = (X - {i}) | {0}

    def possible(pair, rows, cols, required, allow_split):
        blocks = rows + cols
        assert all(pair <= b for b in blocks)
        for mask in product((1, 2, 3), repeat=len(blocks)):
            if not allow_split and mask[0] == 3:
                continue
            links = {(a, b) for a in range(len(rows))
                     for b in range(len(cols)) if mask[a] & mask[len(rows)+b]}
            if required <= links and all(len(rows[a] & cols[b]) == 3
                                         for a, b in links):
                return True
        return False

    counts = [0, 0, 0]
    for colors in product(sorted(Y), repeat=5):
        ai, aj, ak, bj, bk = [(X - {x}) | {y}
                              for x, y in zip((i, j, k, j, k), colors)]
        # A row, B column with the same four-set stay distinct.
        if not possible({i, m}, [X, aj, ak], [E | {i, m}, bj, bk],
                        {(0, 1), (0, 2)}, True):
            continue
        counts[0] += 1
        for split in (False, True):
            if all(possible(X - {i, x}, [X, ai, ax], [u, bx],
                            {(0, 0), (1, 0), (0, 1), (2, 1)}, split)
                   for x, ax, bx in ((j, aj, bj), (k, ak, bk))):
                counts[1 + int(split)] += 1
    print("Y assignments at im, after both further inputs, relaxing X:", counts)
    assert counts[1] == 0 < counts[2]


if __name__ == "__main__":
    check_identities()
    check_edges()
    check_last_step()
