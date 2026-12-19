"""Finite steps in both.md, using fictional labels only. Apache-2.0."""

from itertools import combinations, permutations, product

ids = frozenset("abcxdfzt")


def subsets(labels, size):
    return {frozenset(s) for s in combinations(labels, size)}


def crosses(labels, edges):
    return {s for s in subsets(labels, 2) if all(len(s & e) == 1 for e in edges)}


# At ey, count alternatives to the row adding fz.
outside = "1234"
families = set().union(*(subsets(outside, n) for n in range(1, 5)))
counts = [0, 0, 0]
for u, f in product(families, repeat=2):
    if len(f) < 2:
        continue
    edges = [set("f" + i) for i in u] + [set("z" + i) for i in f]
    other = crosses("fz" + outside, edges) - {frozenset("fz")}
    if len(u) == 1 and not u & f:
        assert other == {u | {"z"}}
        counts[1] += 1
    elif len(f) == 2 and u <= f:
        assert other == {f}
        counts[2] += 1
    else:
        assert not other
        counts[0] += 1
assert counts == [131, 16, 18]
print("No alternative, case 1, case 2:", *counts)

# With an extra split at ab, test the two sums at aw and xw.
patterns = {p for p in permutations((2, 1, 1, 0))
            if p[0] == 1 and {p[0] + p[2], p[0] + p[3]} == {1, 3}}
assert patterns == {(1, 1, 0, 2), (1, 1, 2, 0)}
print("Partner patterns:", len(patterns))

# Each of P, R, S already has two unit entries in distinct rows and columns.
# Its margins force the third. Compute H by the linear relation.
T, L = "abx", "dfc"


def forced(first, second):
    options = [{i + j for i, j in zip(T, v)} for v in permutations(L)]
    result, = [o for o in options if {first, second} <= o]
    return result


P = forced("xc", "ad")
R = forced("ac", "xd")
S = forced("ad", "xc")
H = {k: (k in P) + (k in R) - (k in S) for k in P | R | S}
assert all(h in (0, 1) for h in H.values())
columns = {frozenset(T + w) for w in "zt"}
columns.update(frozenset(T + L) - set(k) for k in P)
columns.update(frozenset(k + "zt") for k in R)
for w, matrix in (("z", S), ("t", {k for k in H if H[k]})):
    columns.update(frozenset(i + w + L) - {j} for i, j in matrix)
assert len(columns) == 14 and all(len(c) == 4 for c in columns)
assert all(sum(p <= c for c in columns) == 3 for p in subsets(ids, 2))
for pair, extras in [("az", "bx cf ct"), ("cz", "af at bd"), ("zt", "ac bf dx")]:
    p = set(pair)
    assert {c - p for c in columns if p <= c} == set(map(frozenset, extras.split()))
rows = crosses(ids - set("zt"), [set("ac"), set("xd")])
assert len(rows) == 4
assert all(len((r | set("zt")) & set("azcf")) == 2 for r in rows)
print("Forced columns, failed crosses:", len(columns), len(rows))

# With only D and Q, test the choices on ax including transfer to cx.
tests = 0
for z, d, positive in product("zt", "df", ["d", "f", "df"]):
    possible = crosses(ids - set("ax"), [set("b" + z), set("c" + d)])
    assert len(possible) == 4
    possible = {r for r in possible if "b" not in r or r == set("bc")}
    assert len(possible) == 3
    possible = {r for r in possible if "c" not in r or
                all(len((r | set("ax")) & set("bcx" + v)) == 3 for v in positive)}
    assert possible == {frozenset("bc"), frozenset(z + d)}
    tests += 1
# Try every fourth ID for a common column through azt before excluding axzt.
candidates = {i for i in ids - set("azt")
              if all(len(set("azt" + i) & set(row)) == 3 for row in ("abzt", "axzd", "axtf"))}
assert candidates == {"x"}
print("Cases on ax, sole fourth ID before the zero-column test:", tests, *candidates)
