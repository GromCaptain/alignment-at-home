# SPDX-License-Identifier: Apache-2.0
"""Four readers. Exhaust the small search without importing the SQLite fixture."""

from functools import cache
from itertools import combinations, permutations, product


READERS = "1234"
SETS = tuple(frozenset(s) for k in range(3) for s in combinations(READERS, k))
BIT = {s: 1 << i for i, s in enumerate(SETS)}


@cache
def possible(family, remaining, turns):
    """Can any binary reply tree visit every present reader?"""
    if not any(family):
        return True
    if not turns:
        return False
    for r in remaining:
        rest = remaining - {r}
        hit = frozenset(s - {r} for s in family if r in s)
        miss = frozenset(s for s in family if r not in s)
        if possible(hit, rest, turns - 1) and possible(miss, rest, turns - 1):
            return True
    return False


def decoders():
    fixed, adaptive = set(), set()
    for mask in range(1 << len(SETS)):
        family = frozenset(s for s in SETS if BIT[s] & mask)
        if len(frozenset().union(*family)) <= 3:
            fixed.add(mask)
        if possible(family, frozenset(READERS), 3):
            adaptive.add(mask)
    return fixed, adaptive


def search(n, fixed, adaptive):
    """All n-state tables, initial state 0. Restrict words for lower bounds."""
    pairs = [(i, j, BIT[frozenset((READERS[i], READERS[j]))])
             for i, j in permutations(range(4), 2)]
    count = exact = repeated = static = 0
    for flat in product(range(n), repeat=4*n):
        table = [flat[k:k+4] for k in range(0, len(flat), 4)]
        count += 1
        # A bucket is the set of possible registration sets for one state.
        buckets = [0]*n
        buckets[0] = BIT[frozenset()]
        for i, r in enumerate(READERS):
            buckets[table[0][i]] |= BIT[frozenset(r)]
        for i, j, bit in pairs:
            buckets[table[table[0][i]][j]] |= bit
        static += all(x in fixed for x in buckets)
        if not all(x in adaptive for x in buckets):
            continue
        exact += 1
        # Adding just iji and ijj suffices to rule out all remaining tables.
        for i, j, bit in pairs:
            mid = table[table[0][i]][j]
            buckets[table[mid][i]] |= bit
            buckets[table[mid][j]] |= bit
        repeated += all(x in adaptive for x in buckets)
    print("states, tables, fixed, adaptive, adaptive with repeats",
          n, count, static, exact, repeated)
    assert not static and not repeated and exact == (6876 if n == 3 else 0)


def visit(tree, replies):
    root, yes, no = tree
    return frozenset(root + (yes if root in replies else no))


def witnesses(fixed, adaptive):
    full = (1 << len(SETS)) - 1
    assert full not in adaptive and not any((full ^ m) in fixed for m in fixed)
    plans = [("1", "23", "24"), ("3", "24", "14")]
    for s in SETS:
        assert any(s <= visit(p, s) for p in plans)
        assert any(s <= set(t) for t in ("123", "124", "134"))

    update = ((0, 0, 1, 2), (0, 1, 0, 0), (1, 2, 0, 0))
    plans3 = [("3", "14", "12"), ("1", "34", "23"), ("1", "24", "24")]
    for s in SETS:
        for word in permutations(s):
            state = 0
            for r in word:
                state = update[state][int(r)-1]
            assert s <= visit(plans3[state], s)
    # Check every legal one-letter extension of the two sticky bits.
    def flags(s):
        return int("3" in s) + 2*int("4" in s)

    for s in SETS:
        assert s <= set(("123", "123", "124", "34")[flags(s)])
        for r in READERS:
            if len(s | {r}) <= 2:
                assert flags(s | {r}) == (flags(s) | flags({r}))
    print("upper bounds checked on", len(SETS), "sets")


def copied():
    # Reader 1 has delivered. A local copy survives at reader 3.
    registered = frozenset("13")
    queued = frozenset("3")
    for label, replies in [("ever", registered), ("pending", queued)]:
        contacted = visit(("1", "23", "24"), replies)
        # Each contact withdraws its local copy. Release, then drain the rest.
        late = queued - contacted
        print(label, "".join(sorted(contacted)), "late", len(late))
        assert late == (queued if label == "pending" else frozenset())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    fixed, adaptive = decoders()
    for n in (2, 3):
        search(n, fixed, adaptive)
    witnesses(fixed, adaptive)
    copied()
