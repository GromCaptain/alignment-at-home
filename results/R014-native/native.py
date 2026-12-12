# SPDX-License-Identifier: Apache-2.0
"""Sharp common-population harm from three ordinary-record margins."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "R014-coverage"))
from capacity import flow


def margins(table):
    if (not table or not table[0] or any(len(row) != len(table[0]) for row in table)
            or any(type(n) is not int or n < 0 for row in table for n in row)):
        raise ValueError("Expected a nonempty rectangular table of nonnegative counts")
    return tuple(map(sum, table)), tuple(map(sum, zip(*table)))


def cut(switch, table, keep):
    """Return max harm in counts and a matching (row set, column set) cut."""
    rows, cols = margins(table)
    if not (len(switch) == len(rows) and len(keep) == len(cols)
            and all(type(a) is int and 0 <= a <= r for a, r in zip(switch, rows))
            and all(type(b) is int and 0 <= b <= c for b, c in zip(keep, cols))):
        raise ValueError("Incompatible ordinary-record counts")
    offset = len(rows)
    source, sink = -2, -1
    edges = [(source, u, a) for u, a in enumerate(switch)]
    edges += [(u, offset+v, n) for u, row in enumerate(table) for v, n in enumerate(row)]
    edges += [(offset+v, sink, b) for v, b in enumerate(keep)]
    value, side = flow(edges, source, sink)
    return (value, tuple(u for u in range(len(rows)) if u in side),
            tuple(v for v in range(len(cols)) if offset+v in side))


def levels(arms, weights):
    """Rank capacities at the distinct weights of integer switch slots."""
    if (len(arms) != len(weights) or not arms or any(p < 0 for p in weights)
            or sum(weights) != 1 or len({len(a) for a in arms}) != 1):
        raise ValueError("Expected one probability and a common row frame per arm")
    columns = list(zip(*arms))
    runs = []
    thresholds = set()
    for counts in columns:
        prev = 0
        row = []
        for end in sorted(set(counts) - {0}):
            weight = sum(p for a, p in zip(counts, weights) if a >= end)
            row.append((weight, end-prev))
            thresholds.add(weight)
            prev = end
        runs.append(row)
    previous = 0
    for weight in sorted(thresholds - {0}):
        yield weight-previous, tuple(sum(n for w, n in row if w >= weight) for row in runs)
        previous = weight


def portfolio(arms, weights, table, keep):
    """Worst expected harm in counts for a private lottery on a fixed population."""
    rows, cols = margins(table)
    if (any(len(a) != len(rows) or any(type(n) is not int or not 0 <= n <= r
            for n, r in zip(a, rows)) for a in arms) or len(keep) != len(cols)
            or any(type(b) is not int or not 0 <= b <= c for b, c in zip(keep, cols))):
        raise ValueError("Incompatible ordinary-record counts")
    return sum(width*cut(cap, table, keep)[0] for width, cap in levels(arms, weights))


# Fictitious population. Rows and columns encode different pre-service facts.
TABLE = ((390, 20, 10), (10, 150, 10), (10, 140, 20), (10, 30, 200))
KEEP = (12, 118, 210)
ARMS = ((330, 155, 0, 5), (305, 5, 150, 0))
HALF = Fraction(1, 2)


if __name__ == "__main__":
    for name, a in zip(("A", "B", "low", "high"),
                       (*ARMS, tuple(map(min, zip(*ARMS))), tuple(map(max, zip(*ARMS))))):
        c = cut(a, TABLE, KEEP)
        other = tuple(n-b for n, b in zip(margins(TABLE)[1], KEEP))
        print(name, "switch", sum(a), "harm interval", (sum(a)-cut(a, TABLE, other)[0], c[0]),
              "cut", c[1:])
    for p in (0, Fraction(1, 4), HALF, Fraction(3, 4), 1):
        h = portfolio(ARMS, (p, 1-p), TABLE, KEEP)
        print("P(A)", p, "worst harm", h, "guaranteed gain", p*sum(ARMS[0])+(1-p)*sum(ARMS[1])-2*h)
