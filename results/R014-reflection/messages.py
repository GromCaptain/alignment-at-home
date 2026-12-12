# SPDX-License-Identifier: Apache-2.0
"""Reproduce the alphabet and rank results for a reusable voluntary report."""
from fractions import Fraction as F
from itertools import product


def echelon(rows):
    """Return a reduced row basis and pivot columns over the rationals."""
    data = [list(map(F, row)) for row in rows]
    pivots = []
    for column in range(len(data[0])):
        pivot = next((i for i in range(len(pivots), len(data)) if data[i][column]), None)
        if pivot is None:
            continue
        current = len(pivots)
        data[current], data[pivot] = data[pivot], data[current]
        scale = data[current][column]
        data[current] = [x/scale for x in data[current]]
        for i, row in enumerate(data):
            if i != current:
                data[i] = [x-row[column]*y for x, y in zip(row, data[current])]
        pivots.append(column)
    return data[:len(pivots)], pivots


def dot(left, right):
    return sum(a*b for a, b in zip(left, right))


def channel(cuts):
    """Encode an independent uniform index by returning its ID on a yes."""
    n = len(cuts[0])
    basis = [[1]*n]
    for row in cuts:
        if len(echelon([*basis, row])[1]) > len(basis):
            basis.append(row)
    if len(basis) == 1:
        return basis
    active = [[F(x, len(basis)-1) for x in row] for row in basis[1:]]
    null = [1-sum(values) for values in zip(*active)]
    return [null, *active]


def alias_witness(rows, demand, keep):
    """Produce a feasible local direction hiding an increase in the upper harm."""
    basis, pivots = echelon(rows)
    gradient = [int(a < b) for a, b in zip(demand, keep)]
    for free in set(range(len(demand))) - set(pivots):
        direction = [F(0)]*len(demand)
        direction[free] = F(1)
        for row, index in zip(basis, pivots):
            direction[index] = -row[free]
        change = dot(gradient, direction)
        if change:
            sign = 1 if change > 0 else -1
            return [sign*x for x in direction]
    return None


def main():
    demand = [(20, 20, 1, 1), (20, 1, 20, 1)]
    keep = (4, 4, 4, 4)
    cuts = [[int(a > b) for a, b in zip(row, keep)] for row in demand]
    rows = channel(cuts)
    assert len(rows) == 3 and all(sum(column) == 1 for column in zip(*rows))
    for i, a in enumerate(demand, 1):
        assert alias_witness(rows, a, keep) is None
        recovered = 2*dot(rows[i], keep) + sum(a) - 2*dot(rows[i], a)
        assert recovered == sum(min(x, y) for x, y in zip(a, keep)) == 10
    print("three calibrated messages recover both bounds", rows)

    tests = 0
    for probs in product((F(0), F(1, 2), F(1)), repeat=4):
        binary = [probs, [1-x for x in probs]]
        changed = 0
        for a in demand:
            direction = alias_witness(binary, a, keep)
            if direction is not None:
                step = F(1, 2) / max(map(abs, direction))
                other = [x+step*v for x, v in zip(a, direction)]
                assert all(0 <= x <= 25 for x in other)
                assert all(dot(row, a) == dot(row, other) for row in binary)
                assert sum(min(x, y) for x, y in zip(other, keep)) > 10
                changed += 1
        assert changed
        tests += 1
    print("binary channels with an explicit alias on the grid", tests)
    for count in range(1, 8):
        signatures = list(product((0, 1), repeat=count))
        cuts = list(zip(*signatures))
        rows = channel(cuts)
        assert len(rows) == count+1
        assert all(min(column) >= 0 and sum(column) == 1 for column in zip(*rows))
        print("candidate rules, deterministic and calibrated messages", count, len(signatures), len(rows))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
