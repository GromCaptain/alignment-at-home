# SPDX-License-Identifier: Apache-2.0
"""Compare rank predictions against explicit potential outcomes on named toy people."""
from functools import cache
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native import cut, levels
from fractions import Fraction


def verify_table(table, weights):
    persons = [(u, v) for u, row in enumerate(table) for v, n in enumerate(row) for _ in range(n)]
    masks = range(1 << len(persons))
    def counts(mask, axis):
        return tuple(sum((mask >> j) & 1 for j, uv in enumerate(persons) if uv[axis] == i)
                     for i in range(2))
    rows = [counts(mask, 0) for mask in masks]
    cols = [counts(mask, 1) for mask in masks]
    worlds = {}
    denominator = sum(weights)
    for keep in masks:
        harms = [(keep & switch).bit_count() for switch in masks]
        for switches in product(masks, repeat=len(weights)):
            key = tuple(rows[s] for s in switches), cols[keep]
            value = sum(w*harms[s] for w, s in zip(weights, switches))
            if key not in worlds:
                worlds[key] = [value, value]
            else:
                lo, hi = worlds[key]
                worlds[key] = [min(lo, value), max(hi, value)]
    @cache
    def rank(a, b):
        return cut(a, table, b)[0]
    @cache
    def bands(arms):
        return tuple(levels(arms, [Fraction(w, denominator) for w in weights]))
    size_v = tuple(map(sum, zip(*table)))
    for (arms, keep), (lower, upper) in worlds.items():
        change = tuple(n-b for n, b in zip(size_v, keep))
        total = sum(w*sum(a) for w, a in zip(weights, arms))
        for target, b in ((upper, keep), (total-lower, change)):
            assert denominator*sum(d*rank(a, b) for d, a in bands(arms)) == target
    return len(worlds), len(masks)**(len(weights)+1)


def main():
    for limit, weights in ((4, (1, 1)), (4, (1, 3)), (3, (1, 2, 4))):
        signatures = worlds = tables = 0
        for cells in product(range(limit+1), repeat=4):
            if 0 < sum(cells) <= limit:
                n, k = verify_table((cells[:2], cells[2:]), weights)
                tables += 1
                signatures += n
                worlds += k
        print("weights", weights, "tables", tables, "observable signatures", signatures,
              "labeled outcome assignments", worlds)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
