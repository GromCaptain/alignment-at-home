# SPDX-License-Identifier: Apache-2.0
"""A shared intermediate node represents missing crosswalk pairs with known margins."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native import ARMS, HALF, KEEP, TABLE, flow, levels, margins, portfolio


def partial_rank(cap, seen, miss_rows, miss_cols, keep):
    rows, cols = margins(seen)
    if not (len(rows) == len(miss_rows) == len(cap) and len(cols) == len(miss_cols) == len(keep)
            and all(type(n) is int and n >= 0 for n in (*miss_rows, *miss_cols))
            and sum(miss_rows) == sum(miss_cols)
            and all(0 <= n <= r+m for n, r, m in zip(cap, rows, miss_rows))
            and all(0 <= n <= c+m for n, c, m in zip(keep, cols, miss_cols))):
        raise ValueError("Incompatible incomplete frame")
    offset = len(rows)
    source, sink, missing = -1, -2, -3
    edges = [(source, u, a) for u, a in enumerate(cap)]
    edges += [(u, offset+v, n) for u, row in enumerate(seen) for v, n in enumerate(row)]
    edges += [(u, missing, n) for u, n in enumerate(miss_rows)]
    edges += [(missing, offset+v, n) for v, n in enumerate(miss_cols)]
    edges += [(offset+v, sink, b) for v, b in enumerate(keep)]
    return flow(edges, source, sink)[0]


def partial(arms, weights, seen, miss_rows, miss_cols, keep):
    return sum(d*partial_rank(a, seen, miss_rows, miss_cols, keep)
               for d, a in levels(arms, weights))


def conceal(table, entries):
    seen = [list(row) for row in table]
    for (u, v), count in entries.items():
        seen[u][v] -= count
    rows, cols = margins(table)
    left, right = margins(seen)
    return (seen, tuple(n-m for n, m in zip(rows, left)), tuple(n-m for n, m in zip(cols, right)))


def completions(seen, rows, cols):
    """Direct enumeration for two rows and columns only."""
    for k in range(max(0, cols[0]-rows[1]), min(rows[0], cols[0])+1):
        missing = ((k, rows[0]-k), (cols[0]-k, rows[1]-cols[0]+k))
        yield tuple(tuple(x+y for x, y in zip(l, r)) for l, r in zip(seen, missing))


def verify():
    cases = 0
    weights = (Fraction(1, 3), Fraction(2, 3))
    for cells in product(range(2), repeat=4):
        seen = (cells[:2], cells[2:])
        for rows in product(range(3), repeat=2):
            for c in range(sum(rows)+1):
                cols = (c, sum(rows)-c)
                tables = list(completions(seen, rows, cols))
                (r, s), (v, w) = margins(tables[0])
                arms = ((r, 0), (r//2, s))
                for b in product(range(v+1), range(w+1)):
                    predicted = partial(arms, weights, seen, rows, cols, b)
                    assert predicted == max(portfolio(arms, weights, m, b) for m in tables)
                    cases += 1
    print("incomplete-frame comparisons against every completion", cases)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    verify()
    for d in (0, 7, 12, 14, 15, 25, 50, 100, 200):
        hidden = conceal(TABLE, {(0, 0): d, (3, 2): d})
        h = partial(ARMS, (HALF, HALF), *hidden, KEEP)
        print("missing", 2*d, "equal-assignment harm", h)
    empty = tuple((0, 0, 0) for _ in TABLE)
    print("all pairs unavailable", partial(ARMS, (HALF, HALF), empty, *margins(TABLE), KEEP))
