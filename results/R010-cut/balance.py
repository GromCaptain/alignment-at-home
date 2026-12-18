"""Finite support checks for R010 r1 A. Original code by Codex via GromCaptain.
SPDX-License-Identifier: Apache-2.0
"""
from itertools import combinations, product


def subsets(items):
    for k in range(1, len(items) + 1):
        yield from combinations(items, k)


def edges(points):
    return tuple(map(frozenset, combinations(points, 2)))


def rectangles():
    # One message at a fixed input. All row/column combinations must work.
    ids = frozenset(range(6))
    pairs = edges(sorted(ids))
    legal = {a: {b for b in pairs if len(a & b) == 1} for a in pairs}
    total = full = wide = saturated = 0
    for rows in subsets(pairs):
        allowed = set.intersection(*(legal[a] for a in rows))
        x = frozenset().union(*rows)
        for cols in subsets(sorted(allowed, key=sorted)):
            y = frozenset().union(*cols)
            total += 1
            if x == y:
                full += 1
                assert len(x) == 4
                # One major row takes all the mass at both endpoints.
                for edge in rows:
                    if all(edge == e or not edge & e for e in rows):
                        assert len(rows) == 2
                        assert not rows[0] & rows[1]
                        saturated += 1
            if min(len(x), len(y)) >= 4:
                wide += 1
                assert x == y and len(x) == 4
    print("same vertices, with a distinguished saturated row:", saturated)
    assert (total, full, wide, saturated) == (9210, 540, 540, 630)
    print("rectangles, same vertices, both span >=4:", total, full, wide)


def split_example():
    # Denominator 12. Each list gives the mass sent to one message.
    rows = ({"01": 2, "23": 4}, {"01": 2, "45": 4})
    cols = ({"02": 3, "13": 3}, {"04": 3, "15": 3})
    weights = {edge: sum(r.get(edge, 0) for r in rows) for edge in rows[0] | rows[1]}
    assert weights == {"01": 4, "23": 4, "45": 4}
    for r, c in zip(rows, cols):
        assert sum(r.values()) == sum(c.values()) == 6
        assert sum(weights[p] for p in r) == 8
        assert all(len(set(p) & set(q)) == 1 for p in r for q in c)
    print("message and neighbor masses out of 12:", 6, 8)


def split_supports():
    # Step 2 at ax after fixing abcx and xcdf. Omit ax.
    # Split row bc. All other rows cover z,t,d,f and avoid df.
    # Both bz and bt occur. Name d so cd occurs. Allow cf as well.
    count = candidates = survivors = 0
    other = ("zt", "zd", "zf", "td", "tf")
    for labels in product((-1, 0, 1), repeat=len(other)):
        r = {p: m for p, m in zip(other, labels) if m >= 0}
        if set("".join(r)) != set("ztdf"):
            continue
        for bz, bt, cf in product((0, 1), (0, 1), (-1, 0, 1)):
            c = {"bz": bz, "bt": bt, "cd": 0}
            if cf >= 0:
                c["cf"] = cf
            if set(c.values()) != {0, 1}:
                continue
            if any((m == n) != (len(set(p) & set(q)) == 1)
                   for p, m in r.items() for q, n in c.items()):
                continue
            # At ax every column has all geometrically legal partners
            # in this row family, by saturation of its neighbor weight.
            count += 1
            through_d = [p for p in r if "d" in p]
            assert len(through_d) == 1
            z, = set(through_d[0]) - {"d"}
            t, = {"z", "t"} - {z}
            assert r[through_d[0]] == c["b" + z] == c["cd"]
            # At ad test all columns sharing z with the sole minor row.
            fixed_row = set("ab" + z + t)
            for i in "bc" + t + "f":
                column = set("ad" + z + i)
                if len(column & fixed_row) != 3:
                    continue
                candidates += 1
                # Marked at z, so minor at ai. At ab and at, the
                # fixed row exhausts the triple aiz in a major message.
                survivors += i not in {"b", t}
    print("ax supports, last candidates, survivors:", count, candidates, survivors)
    assert (count, candidates, survivors) == (4, 8, 0)


def last_cross():
    # In units of 1/18 a candidate table has total 12. One row
    # totals 3. No column may have two positive cells.
    tables = caps = 0
    for a in range(4):
        b = 3 - a
        for c in range(10):
            d = 9 - c
            if (a and c) or (b and d):
                continue
            tables += 1
            caps += max(a, b, c, d) <= 8
    print("last tables before and after the block cap:", tables, caps)
    assert (tables, caps) == (2, 0)


if __name__ == "__main__":
    rectangles()
    split_example()
    split_supports()
    last_cross()
