"""Finite steps of separate.md on eight fictional labels. Apache-2.0."""

from itertools import combinations, permutations, product


def subsets(s, n):
    return {frozenset(c) for c in combinations(s, n)}


def meet(x, y):
    return len(set(x) & set(y)) == 3


def key(s):
    return "".join(sorted(s))


ids = set("abijkcdf")
blocks = subsets(ids, 4)
T = set("abi")


def candidates(pair, others):
    return {key(b) for b in blocks if set(pair) <= b
            and all(meet(b, t) for t in others)}


# At a pair of T with D,H single, all completions share the message.
# Can partners outside T on BOTH sides be in it too?
count = 0
for assignment in product(range(3), repeat=5):
    u, v = [{x for x, val in zip(sorted(ids - T), assignment) if val == side}
            for side in (1, 2)]
    if min(len(u), len(v)) < 2:
        continue
    count += 1
    rows = candidates("ai", [T | {i} for i in v]) - {key(T | {i}) for i in ids-T}
    cols = candidates("ai", [T | {i} for i in u]) - {key(T | {i}) for i in ids-T}
    assert not any(meet(r, c) for r in rows for c in cols)
print("disjoint completion families:", count)

# Below 2. Try all fourth IDs and both messages, even jk on both sides.
# At ab the common message of I and P is 1. D and H split.
I, P = "abic", "abid"
poss = set()
for col_jk, row_jk in product(range(4), repeat=2):
    if (col_jk & 1 and not meet("abjk", I)) or (row_jk & 1 and not meet("abjk", P)):
        continue
    if row_jk & col_jk:
        continue
    poss.add((bool(col_jk), bool(row_jk)))
assert len(poss) == 3 and (True, True) not in poss
cols = [s for s in candidates("ab", ["abij"]) if not set("abc") <= set(s)
        and s != key("abjk")]
# A row at ab outside T needs a partner besides H. Through k it can
# share k only with H, so it must also hit a column through j.
other = [s for s in cols if "j" in s]
through_k = {s for s in candidates("abk", ["abik"]) if "d" not in s
             and any(meet(s, c) for c in other)}
assert through_k == {key("abkj"), key("abkf")}
assert candidates("aik", [I]) == {key("aikc"), key("abik")}
print("row endings through abk:", sorted(through_k))

# Three V labels. Relabel d,e and try each label outside the five fixed IDs.
for d, e, c in permutations("cdf"):
    k = "k"
    rows = ("ab"+k+e, "ai"+k+d, "bi"+d+e)
    extra = []
    for left, right in combinations(rows, 2):
        pair = set(left) & set(right)
        assert len(pair) == 2
        expected = key(T | (pair - T))
        options = candidates(pair, [left, right])
        assert len(options) == 4 and expected in options
        extra.extend(options - {expected})
    assert len(set(extra)) == len(extra) == 9
    first = [s for s in extra if {k, d, e} <= set(s)]
    assert len(first) == 3
    assert all(len(set(s) & T) == 2 and "j" not in s for s in extra if s not in first)
print("three columns: 6 labelings, 9 distinct additional blocks each")

# Just q = 2. Try all rows through abk and aid separately. The column
# through akd must meet aikd, and also both non-kd rows.
solutions = []
for r in candidates("abk", ["abik", "abjf"]):
    for s in candidates("aid", ["abid", "aicf"]):
        if "d" in r or "k" in s:
            continue
        for col in candidates("akd", [r, s, "aikd"]):
            solutions.append((r, s, col))
assert solutions == [(key("abkf"), key("aidf"), key("akdf"))]
r, s, col = solutions[0]
assert not meet(r, "aicf") and not meet(s, "abjf")
print("last column at akd:", col)

# Single row through T. At bk the two further row endings are distinct.
for x, z in combinations("jcf", 2):
    assert candidates("bk", ["abkd", "bikd", "abk"+x, "abk"+z]) == {key("abik")}
    assert len(candidates("bk", ["abkd", "bikd", "abk"+x])) == 2
print("sole column at bk: 3 pairs of endings, 3 controls with a row removed")

# One completion on each side. At ai filter by the occupied messages
# at ik and ij. If we forget those tests, the matching-label rule fails.
raw = [(u, v) for u, v in product("kcdf", "jcdf") if meet("aij"+u, "aik"+v)]
kept = [(u, v) for u, v in raw if u != "k" and v != "j"]
assert len(raw) == 9 and all(u == v for u, v in kept) and len(kept) == 3
# At aj another row through ajk must meet H at ak. The column abjk
# rules out one ending. The unit row aikf at aik rules out the other.
assert candidates("ajk", ["abik", "abjk"]) == {key("aijk")}
print("paired endings at ai:", len(raw), "before transfers,", len(kept), "after")
