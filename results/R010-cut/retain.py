"""R010 r1 A. Checks for retain.md on fictional labels. Apache-2.0."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product


def parse(word):
    return frozenset(map(int, word))


def parts(s, k):
    return [frozenset(t) for t in combinations(sorted(s), k)]


def plane(t):
    x, y, z = t
    return t | {x ^ y ^ z}


IDS = frozenset(range(8))
T = parts(IDS, 3)
PLANES = {plane(t) for t in T}
C = [c for c in parts(IDS, 4) if c not in PLANES]
FULL = (1 << 56) - 1
ADJ = [sum(1 << j for j, u in enumerate(T)
           if len(t & u) == 2 and plane(t) != plane(u)) for t in T]


def large(pool, k=11, used=0):
    # Every independent eleven has a unique extension in the full graph.
    if not k:
        ext = FULL ^ used
        for i in range(56):
            if (used >> i) & 1:
                ext &= ~ADJ[i]
        assert ext.bit_count() == 1
        yield used | ext
        return
    while pool.bit_count() >= k:
        bit = pool & -pool
        pool ^= bit
        yield from large(pool & ~ADJ[bit.bit_length() - 1], k - 1, used | bit)


def bipartite(left):
    side = [0] * 56
    while left:
        root = (left & -left).bit_length() - 1
        side[root] = 1
        stack = [root]
        while stack:
            i = stack.pop()
            left &= ~(1 << i)
            todo = ADJ[i] & left
            while todo:
                bit = todo & -todo
                todo ^= bit
                j = bit.bit_length() - 1
                if side[j] == side[i]:
                    return False
                if not side[j]:
                    side[j] = -side[i]
                    stack.append(j)
    return True


def one_hole():
    family = Counter(large(FULL))
    assert len(family) == 168 and set(family.values()) == {12}
    hole = 1 << T.index(parse("123"))
    tested = 0
    for x, y, z in combinations(family, 3):
        left = FULL & ~(x | y | z | hole)
        if left.bit_count() <= 24:
            tested += 1
            assert not bipartite(left)
    assert tested == 251324
    print("large sets, remainders tested", len(family), tested)


ROWS = """
012 013 046 057 147 156 234 235 245 267 345 367
014 023 045 067 126 135 137 157 247 256 346 357
017 024 035 036 056 125 134 146 237 356 457
015 026 037 047 127 136 246 347 567
016 025 027 034 124 236 257 456 467
""".strip().splitlines()


def colors():
    result = {}
    for value, row in enumerate(ROWS):
        for word in row.split():
            t = parse(word)
            assert t not in result
            result[t] = value
    assert len(ROWS) == 5
    assert set(T) - set(result) == set(map(parse, ("123", "145", "167")))
    return result


def forced(holes):
    marks = {}
    for h in holes:
        for c in C:
            if len(plane(h) & c) == 3:
                d, = c - h if h <= c else plane(h) - h
                assert d in c and marks.setdefault(c, d) == d
    return marks


def symmetries():
    # Linear permutations fixing 1. Choose the images of 2 and 4.
    for b, c in product(range(2, 8), repeat=2):
        if c in {b, b ^ 1}:
            continue
        yield [(x & 1) ^ (b if x & 2 else 0) ^ (c if x & 4 else 0)
               for x in range(8)]


# One entry per orbit of (nonplane, intersection, input) outside the
# 36 forced nonplanes. An entry gives a formula and its value in eighths.
TABLE = """
0247 024 02 1   8
0247 024 24 a   4
0247 247 24 2-a 12
1246 124 12 1   8
1246 124 24 b   8
1246 246 24 2-b 8
2346 234 23 1   8
2346 234 24 2-d 15
2346 234 34 2-f 9
2346 246 24 d   1
2346 246 46 c   2
2346 346 34 f   7
2346 346 46 2-c 14
"""


def weights():
    marks = forced(set(T) - set(colors()))
    assert len(marks) == 36
    orbits = {}
    counts = Counter()
    for line in TABLE.strip().splitlines():
        col, triple, pair, formula, amount = line.split()
        columns = set()
        for p in symmetries():
            key = tuple(frozenset(p[x] for x in parse(s)) for s in (col, triple, pair))
            columns.add(key[0])
            assert orbits.setdefault(key, (line, formula, int(amount)))[0] == line
        counts[col] = len(columns)
    assert counts == {"0247": 4, "1246": 4, "2346": 12}
    assert set(orbits) == {(s, t, e) for s in C if s not in marks
                           for t in parts(s, 3) for e in parts(t, 2)}

    def lookup(s, t, e):
        if s in marks:
            d = marks[s]
            value = 0 if d not in t else 1 if d in e else 2
            return str(value), 8 * value
        return orbits[s, t, e][1:]

    e = parse("24")
    for word, expected in [("0246", "2 2 2 a 2-b d d c"),
                           ("2345", "0 0 1 1 2-d 2-f 2-d 2-f")]:
        b = parse(word)
        terms = [lookup(s, s & b, e)[0] for s in C if e <= s and len(s & b) == 3]
        assert Counter(terms) == Counter(expected.split())
    print("unforced column orbits, entries", sorted(counts.values()), len(orbits))
    return lookup


def construction():
    palette = colors()
    lookup = weights()
    logs = {}
    for e in parts(IDS, 2):
        first, second = Counter(), Counter()
        decode = {}
        for s in C:
            if not e <= s:
                continue
            for x in s - e:
                t = e | {x}
                w = lookup(s, t, e)[1]
                if not w:
                    continue
                m, b = palette[t], plane(t)
                assert decode.setdefault(m, b) == b and b & s == t
                first[b] += w
                second[s] += w
                by_input = logs.setdefault((b, s, m), {})
                assert e not in by_input
                by_input[e] = w
        assert len(first) == 3 and set(first.values()) == {64}
        assert len(second) == 12 and set(second.values()) == {16}
    assert len(logs) == len({(b, s) for b, s, m in logs}) == 188
    for (b, s, m), w in logs.items():
        assert set(w) == set(parts(b & s, 2))
        assert 0 < min(w.values()) and max(w.values()) <= 2 * min(w.values())
    guess = Fraction(sum(max(w.values()) for w in logs.values()), 28 * 192)
    assert guess == Fraction(319, 672)
    print("active triples, links, guessing probability", len(palette), len(logs), guess)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    construction()
    one_hole()
