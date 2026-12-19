"""Finite checks for double.md and three.md. Eight fictional IDs. Apache-2.0."""

from collections import Counter, defaultdict
from functools import reduce
from itertools import combinations, product
from operator import xor


def subsets(s, n=2):
    return {frozenset(t) for t in combinations(s, n)}


def families(s, least=1):
    return set().union(*(subsets(s, n) for n in range(least, len(s) + 1)))


def crosses(edge, others):
    return all(len(edge.intersection(t)) == 1 for t in others)


def upper():
    # One unit here means probability 1/24 conditional on this input.
    ids = set(range(8))
    links = defaultdict(set)
    counts = [defaultdict(Counter) for _ in range(2)]
    for e in subsets(ids):
        mask = reduce(xor, e)
        duos = {frozenset((i, i ^ mask)) for i in ids - e}
        assert len(duos) == 3 and set().union(*duos) == ids - e
        for sent in duos:
            for missed in duos - {sent}:
                for pick in product(*(duos - {missed})):
                    a, b = e | sent, e | frozenset(pick)
                    assert len(a & b) == 3
                    assert reduce(xor, a) == 0 and reduce(xor, b) != 0
                    assert e not in links[a, b]
                    links[a, b].add(e)
                    counts[0][a][e] += 1
                    counts[1][b][e] += 1
    for side, weight in zip(counts, (8, 2)):
        for block, by_pair in side.items():
            assert set(by_pair) == subsets(block)
            assert set(by_pair.values()) == {weight}
        assert all(sum(c[e] for c in side.values()) == 24 for e in subsets(ids))
    assert all(es == subsets(a & b) for (a, b), es in links.items())
    print("upper bound: inputs, links, marginal supports",
          len(subsets(ids)), len(links), *(len(c) for c in counts))


def at_az():
    # Full nonempty choices of the two groups besides bt.
    edges = subsets("bxtcdf")
    seen = set()
    for left, right in product(families(("bd", "bf")), families(("xc", "xd"))):
        allowed = {e for e in edges if crosses(e, left | right | {"bt"})}
        if "bf" not in left and "xc" not in right:
            # Without the split test there really is a fourth possibility.
            assert frozenset("dt") in allowed
            continue
        assert {frozenset("bx")} <= allowed <= subsets("bxc") | subsets("bxd")
        assert all("b" in e for e in allowed)
        seen |= allowed
    assert seen == {frozenset(s) for s in ("bx", "bc", "bd")}
    assert set("azd").isdisjoint("bxcf")
    assert set("azc") & set("abdf") == {"a"}  # corrected intersection
    print("az: possible columns before the two-completion exclusion",
          sorted("".join(sorted(s)) for s in seen))


def two_rows():
    # At bz a column meeting Q and R must add ax or an edge through t.
    edges = subsets("axtcdf")
    assert {e for e in edges if crosses(e, ("at", "xt"))} == (
        {frozenset("ax")} | {e for e in edges if "t" in e and e.isdisjoint("ax")})
    tested = 0
    for w, u in (("z", "t"), ("t", "z")):
        for v in "cdf":
            # Row through bwv meeting both bztv and T+w.
            base = set("b" + w + v)
            candidates = [base | {r} for r in set("abxcdfzt") - base]
            rows = [s for s in candidates if all(len(s & set(c)) == 3
                    for c in ("bzt" + v, "abx" + w))]
            assert len(rows) == 2
            assert all(len(s & set("abx" + u)) == 2 for s in rows)
            tested += len(rows)
    # When each of the two messages at ax has one outside row,
    # check transfer of the additional partner of Q through azt.
    triples = [(v, u, r) for v, u, r in product("cdf", "cdf", "bxcdf")
               if r != "b" and all(len(set("azt" + r) & set(row)) == 3
                                    for row in ("axz" + v, "axt" + u))
               and r != "x"]  # axzt has zero column weight
    assert triples == [(v, v, v) for v in "cdf"]
    print("two rows: failed transfers, equal endings", tested, len(triples))


def universal():
    # At ai D adds bj. The two column families add bV and jS.
    ends = set("kcdf")
    edges = subsets(ends | set("bj"))
    trials = alone = 0
    for v, s in product(families(ends, 2), families(ends)):
        if len(v) == 2 and v & s:
            continue  # two unit completions of T
        all_cols = ["b" + z for z in v] + ["j" + z for z in s]
        assert all("b" in e for e in edges if crosses(e, all_cols))
        trials += 1
        for g, h in product(families(v, 2), families(s)):
            # A row with b may not complete T with a V label.
            split = ["b" + z for z in g] + ["j" + z for z in h]
            second = {e for e in edges if crosses(e, split)
                      and e != set("bj") and ("b" not in e or e.isdisjoint(v))}
            assert len(second) <= 1
            alone += 1
    # In the last subcase H and C split. The two outside alternatives
    # are precisely the two ways to cross bk and jc without b.
    assert {e for e in edges if "b" not in e and crosses(e, ("bk", "jc"))} == {
        frozenset("jk"), frozenset("kc")}
    print("universal: completion families, split subsets", trials, alone)


def messages():
    # Bits 1 and 2 encode message use, 3 means both. Linked pairs in
    # the 2 by 2 table D,I versus H,P must transfer across ab, ai, bi.
    def tables():
        for d, i, h, p in product((1, 2, 3), repeat=4):
            if 3 in (d, i) and 3 in (h, p):
                continue
            if (d & h) and (d & p) and (i & h):
                yield (d, i, h, p)

    t = list(tables())
    paths = missing = 0
    for ab, ai, bi in product(t, repeat=3):
        if ab[0] != 3 or ai[2] != 3 or bi[0] == 3 or bi[2] == 3:
            continue
        if len({bool(i & p) for _, i, _, p in (ab, ai, bi)}) != 1:
            continue
        assert bi[1] & bi[3]
        paths += 1
    # If D also splits at bi, a missing link can survive this test.
    for ab, ai, bi in product(t, repeat=3):
        if (ab[0], ai[2], bi[0]) != (3, 3, 3):
            continue
        if any(i & p for _, i, _, p in (ab, ai, bi)):
            continue
        assert ai[0] != ai[1] and ab[2] != ab[3] and bi[2] != bi[3]
        missing += 1
    assert paths and missing
    print("transferred tables: single third pair, missing link with repeat",
          paths, missing)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    upper()
    at_az()
    two_rows()
    universal()
    messages()
