"""R010 r1 A. Visible handoff, eight fictional labels. Apache-2.0."""

from collections import Counter, defaultdict
from itertools import combinations as choose, product
from math import comb

IDS = frozenset(range(8))
T = [frozenset(s) for s in choose(range(8), 3)]


def plane(t):
    x, y, z = t
    return t | {x ^ y ^ z}


B = [plane(t) for t in T]
# In lexicographic triple order. Append this ID to make a nonplane.
END = [7, 6, 3, 3, 5, 4, 5, 1, 4, 1, 6, 2, 7, 4,
       2, 3, 1, 2, 2, 1, 3, 4, 5, 0, 3, 5, 7, 2,
       7, 0, 3, 7, 5, 4, 6, 2, 6, 6, 0, 1, 6, 1,
       5, 7, 3, 4, 6, 7, 2, 1, 4, 5, 0, 0, 0, 0]
# One visible value per line.
GROUPS = """
012 013 023 045 067 123 145 167 246 257 347 356
014 015 026 037 127 136 234 235 245 345 467 567
016 025 034 047 124 135 137 157 236 267 357 456
017 024 035 046 125 126 134 156 237 256 367 457
027 036 056 146
057 147 247 346
""".strip().splitlines()


def graph():
    assert len(set(B)) == 14 and len(T) == len(END) == 56
    assert all(y in IDS - b for y, b in zip(END, B))
    c = [s | {y} for s, y in zip(T, END)]
    adj = [0] * len(T)
    for i, j in choose(range(len(T)), 2):
        if len(T[i] & T[j]) != 2 or B[i] == B[j]:
            continue
        # The same message would make both crossed outputs possible.
        assert len(B[i] & c[j]) != 3 or len(B[j] & c[i]) != 3
        adj[i] |= 1 << j
        adj[j] |= 1 << i
    assert all(row.bit_count() == 12 for row in adj)
    print("vertices, edges", len(T), sum(r.bit_count() for r in adj) // 2)
    return adj


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def lower(adj):
    full = (1 << len(T)) - 1

    def eleven(pool, used=0):
        need = 11 - used.bit_count()
        if need == 0:
            yield used
            return
        while pool.bit_count() >= need:
            low = pool & -pool
            pool ^= low
            i = low.bit_length() - 1
            yield from eleven(pool & ~adj[i], used | low)

    large = Counter()
    for mask in eleven(full):
        extra = full ^ mask
        for i in bits(mask):
            extra &= ~adj[i]
        assert extra.bit_count() == 1
        large[mask | extra] += 1
    assert len(large) == 168 and set(large.values()) == {12}
    print("independent sets of sizes 11 and 12", sum(large.values()), len(large))

    def triangle(left):
        for i in bits(left):
            neighbors = adj[i] & left
            if any(adj[j] & neighbors for j in bits(neighbors)):
                return True
        return False

    too_many = triangles = 0
    for a, b, c in choose(large, 3):
        left = full ^ (a | b | c)
        if left.bit_count() > 24:
            too_many += 1
        else:
            assert triangle(left)
            triangles += 1
    assert too_many + triangles == comb(168, 3)
    print("residuals above 24, smaller residuals with triangle", too_many, triangles)


def pairs(block):
    return {frozenset(p) for p in choose(block, 2)}


def upper(adj):
    color = {}
    for m, group in enumerate(GROUPS):
        for word in group.split():
            t = frozenset(map(int, word))
            assert t not in color
            color[t] = m
    assert len(GROUPS) == 6 and set(color) == set(T)
    assert all(color[T[i]] != color[T[j]] for i in range(len(T))
               for j in bits(adj[i]))

    logs = defaultdict(Counter)
    first, second = defaultdict(Counter), defaultdict(Counter)
    for e in pairs(IDS):
        choices = [t for t in T if e <= t]
        assert len(choices) == 6
        # The first steward uses one of six equally likely triples.
        for t in choices:
            m = color[t]
            possible = [s for s in choices if color[s] == m]
            assert {plane(s) for s in possible} == {plane(t)}
        # Aggregate those draws first. For value m the mass in units
        # of 1/24 is four times the number of matching triples.
        for m, draws in Counter(color[t] for t in choices).items():
            options = [(s, y) for s in choices if color[s] == m
                       for y in IDS - plane(s)]
            assert len(options) == 4 * draws
            for s, y in options:
                b, c = plane(s), s | {y}
                assert b & c == s and c not in B
                first[b][e] += 1
                second[c][e] += 1
                logs[b, c, m][e] += 1

    for side, units in ((first, 8), (second, 2)):
        for b, counts in side.items():
            assert counts == Counter({e: units for e in pairs(b)})
    for (b, c, m), counts in logs.items():
        assert counts == Counter({e: 1 for e in pairs(b & c)})
        assert m == color[b & c]
    assert (len(first), len(second), len(logs)) == (14, 56, 224)
    print("visible values, visible outputs, inputs", len(GROUPS), len(logs), len(pairs(IDS)))


def three_values():
    # Project each message to the set of planes it can use.
    # All message masses are 1/3. Two messages cannot both exhaust
    # the same group of second lists. A singleton uses up its plane.
    shapes = [{i} for i in range(3)] + [set(p) for p in choose(range(3), 2)]
    passed = Counter()
    for triple in product(shapes, repeat=3):
        if any(a == b or (a & b and min(len(a), len(b)) == 1)
               for a, b in choose(triple, 2)):
            continue
        passed[tuple(sorted(map(len, triple)))] += 1
    assert passed == {(1, 1, 1): 6, (2, 2, 2): 6}
    for t, b in zip(T, B):
        partitions = set()
        for x, y in choose(t, 2):
            partitions.add(frozenset(frozenset((v, v ^ x ^ y)) for v in IDS - b))
        assert len(partitions) == 3 and all(len(p) == 2 for p in partitions)
    assert all(len(a & b) in (0, 2) for a, b in choose(set(B), 2))
    print("three-value shapes and distinct outside partitions", sum(passed.values()), len(T))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    edges = graph()
    lower(edges)
    upper(edges)
    three_values()
