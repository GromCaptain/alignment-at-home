"""R010 r1 A. Exact finite tests for five.md, fictional IDs. Apache-2.0."""

from collections import Counter
from itertools import combinations, product


def subsets(s, n=2):
    return [frozenset(t) for t in combinations(sorted(s), n)]


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def plane(t):
    x, y, z = t
    return t | {x ^ y ^ z}


IDS = frozenset(range(8))
T = subsets(IDS, 3)
B = [plane(t) for t in T]
C = [c for c in subsets(IDS, 4) if c not in B]
FULL = (1 << 56) - 1
ALL = (1 << 224) - 1
ONES = ALL // 15  # 0001 in every group of four bits

# A link has two equivalent indices, grouped by triple and by nonplane.
LINKS = [(i, T[i] | {y}) for i in range(56) for y in sorted(IDS - B[i])]
COLS = [(T.index(c - {y}), c) for c in C for y in sorted(c)]
REINDEX = [1 << COLS.index(link) for link in LINKS]
BLOCK = [15 << (4 * i) for i in range(56)]


def by_column(mask):
    return sum(REINDEX[j] for j in bits(mask))


# Two triples clash if they have a common input and different planes.
# ALLOW[i] rules out a link when its second block cannot meet B[i] in three.
# On a shared input e, a link at i must have its crossed link at the
# other active plane too. CROSS[i][e] gives that correspondence.
ADJ = [0] * 56
ALLOW = [ALL] * 56
CROSS = [{e: {} for e in subsets(t)} for t in T]
for i, j in product(range(56), repeat=2):
    e = T[i] & T[j]
    if len(e) == 2 and B[i] != B[j]:
        ADJ[i] |= 1 << j
        c = T[i] | T[j]
        CROSS[i][e][j] = 1 << LINKS.index((i, c))
        for u in bits(BLOCK[j]):
            if len(LINKS[u][1] & B[i]) != 3:
                ALLOW[i] &= ~(1 << u)


def independent(pool, size, selected=0):
    if size == 0:
        yield selected
        return
    while pool.bit_count() >= size:
        bit = pool & -pool
        pool ^= bit
        i = bit.bit_length() - 1
        yield from independent(pool & ~ADJ[i], size - 1, selected | bit)


def symmetries():
    # Invertible affine maps of three binary coordinates.
    for a, b, c in product(range(1, 8), repeat=3):
        if a == b or c in (a, b, a ^ b):
            continue
        for d in range(8):
            f = [d ^ (a if x & 1 else 0) ^ (b if x & 2 else 0)
                 ^ (c if x & 4 else 0) for x in range(8)]
            assert len(set(f)) == 8
            yield tuple(1 << T.index({f[x] for x in t}) for t in T)


GROUP = list(symmetries())


def image(mask, p):
    return sum(p[i] for i in bits(mask))


def orbit(mask, group=GROUP):
    indices = list(bits(mask))
    return {sum(p[i] for i in indices) for p in group}


def seeds(n):
    seen = set()
    for s in independent(FULL, n):
        if s not in seen:
            seen.update(orbit(s))
            yield s


def extend(seed, n):
    # Enumerate active sets containing the seed. Keep an upper bound
    # on the available links, four consecutive bits per triple.
    possible = ALL
    for i in bits(seed):
        possible &= ALLOW[i]
    candidates = []
    for i in bits(FULL ^ seed):
        if not (possible & BLOCK[i]):
            continue
        if n == 10:
            # Tight size-10 case only. See the equality argument in five.md.
            shared = {T[i] & T[j] for j in bits(ADJ[i] & seed)}
            if len(shared) != 1:
                possible &= ~BLOCK[i]
                continue
        candidates.append(i)
    candidates.sort(key=lambda i: (possible & BLOCK[i]).bit_count(), reverse=True)

    def visit(k, active, required, upper):
        if upper.bit_count() < 40:
            return
        if required & ~(upper | upper >> 1 | upper >> 2 | upper >> 3):
            return  # some selected triple has lost every ending
        if k == len(candidates):
            yield active
            return
        i = candidates[k]
        if upper & BLOCK[i]:
            yield from visit(k + 1, active | (1 << i), required | (1 << (4 * i)),
                             upper & ALLOW[i])
        yield from visit(k + 1, active, required, upper & ~BLOCK[i])

    yield from visit(0, seed, sum(1 << (4 * i) for i in bits(seed)), possible)


def capacity(active):
    # Start with all endings. For each shared pair only one other
    # plane can occur. Delete links without their required crosses.
    pool = sum(BLOCK[i] for i in bits(active))
    tests = []
    for i in bits(active):
        for e, neighbors in CROSS[i].items():
            others = [j for j in neighbors if active & (1 << j)]
            if not others:
                continue
            if len({B[j] for j in others}) > 1:
                return 0
            tests.append((BLOCK[i], [(neighbors[j], CROSS[j][e][i]) for j in others]))
    while True:
        old = pool
        for block, options in tests:
            allowed = sum(u for u, v in options if pool & v)
            pool &= ~block | allowed
            if not (pool & block):
                return 0
        if pool == old:
            return by_column(pool)


def library():
    # Representatives of the first message and every possible second.
    reps = []
    caps = {}
    for n in (11, 10):
        count = 0
        for seed in seeds(n):
            count += 1
            for active in extend(seed, n):
                if active in caps or capacity(active).bit_count() < 40:
                    continue
                reps.append(active)
                for other in orbit(active):
                    caps[other] = capacity(other)
        print("size, seed orbits", n, count, flush=True)
    assert all(40 <= x.bit_count() <= 48 for x in caps.values())
    print("large sets, orbits", len(caps), len(reps), flush=True)
    assert (len(caps), len(reps)) == (34720, 69)
    return reps, caps


# The remaining two messages. All masks below are grouped by nonplane.
BAD = [0] * 224
for u, v in combinations(range(224), 2):
    i, c = COLS[u]
    j, d = COLS[v]
    if len(T[i] & T[j]) == 2 and (len(B[i] & d) != 3 or len(B[j] & c) != 3):
        BAD[u] |= 1 << v
        BAD[v] |= 1 << u

ROWS = [by_column(BLOCK[i] | BLOCK[j])
        for i, j in combinations(range(56), 2) if B[i] == B[j]]


def multiple(mask):
    # Mark the lower bit of each pair in the same four-bit group.
    return ((mask & (mask >> 1) & (7 * ONES)) |
            (mask & (mask >> 2) & (3 * ONES)) |
            (mask & (mask >> 3) & ONES))


def groups(mask):
    return ((mask | mask >> 1 | mask >> 2 | mask >> 3) & ONES) * 15


def conflicts(forced):
    blocked = 0
    for i in bits(forced):
        blocked |= BAD[i]
    return blocked


def possible(need, red, blue, test_rows):
    # A link already covered need never receive another color here.
    while True:
        absent = need & ~(red | blue)
        if multiple(absent):
            return False
        forced = (need ^ absent) & groups(absent)
        r, b = forced & ~blue, forced & ~red
        if not (r | b):
            break
        fr, fb = conflicts(r), conflicts(b)
        if fr & r or fb & b:
            return False
        need ^= r | b
        red &= ~fr
        blue &= ~fb

    pairs = multiple(need)
    if not pairs:
        # Optimistically grant every remaining link with a color available.
        return not test_rows or all((absent & row).bit_count() <= 4 for row in ROWS)
    choices = forced or (pairs & (red ^ blue)) or pairs
    bit = choices & -choices
    allow = ~BAD[bit.bit_length() - 1]
    if red & bit and possible(need ^ bit, red & allow, blue, test_rows):
        return True
    # Equal availability makes the two branches equivalent.
    if red != blue and blue & bit and possible(need ^ bit, red, blue & allow, test_rows):
        return True
    if not forced:
        # Omit this link. Keep it in need so absence still counts.
        return possible(need, red & ~bit, blue & ~bit, test_rows)
    return False


def lower():
    assert set(LINKS) == set(COLS) and len(set(LINKS)) == 224
    assert all(r.bit_count() == 8 for r in ROWS)
    for pattern in range(16):
        for j in (0, 27, 55):
            test = pattern << (4 * j)
            assert bool(multiple(test)) == (pattern.bit_count() >= 2)
            assert groups(test) == (BLOCK[j] if pattern else 0)
    assert multiple(ONES) == 0 and groups(ONES) == ALL
    assert len(ROWS) == 84 and len(set(GROUP)) == 1344
    assert next(independent(FULL, 13), None) is None
    reps, caps = library()
    tested = weak = strong = 0
    for first in reps:
        q = caps[first]
        if q.bit_count() < 42:
            continue
        stabilizer = [p for p in GROUP if image(first, p) == first]
        seen = set()
        for second, r in caps.items():
            if second in seen or r.bit_count() > q.bit_count():
                continue
            union = q | r
            # Cap each nonplane's contribution at three links.
            over = union & (union >> 1) & (union >> 2) & (union >> 3) & ONES
            if union.bit_count() - over.bit_count() + 2 * r.bit_count() < 168:
                continue
            seen.update(orbit(second, stabilizer))
            tested += 1
            rest = ALL ^ union
            if possible(rest, rest, rest, False):
                weak += 1
                if possible(rest, rest, rest, True):
                    strong += 1
    print("pairs tested, survivors before and after the row test", tested, weak, strong)
    assert (tested, weak, strong) == (14943, 15, 0)


# Colors of the active triples. Each line is a possible public message.
PALETTE = """
012 013 046 057 147 156 234 235 245 267 345 367
014 023 045 067 126 135 137 157 247 256 346 357
015 026 034 037 047 124 127 136 456 567
016 025 027 134 236 467
017 024 035 036 056 125 146 237 457
""".strip().splitlines()


def upper():
    colors = {}
    for value, row in enumerate(PALETTE):
        for word in row.split():
            t = frozenset(map(int, word))
            assert t not in colors
            colors[t] = value
    assert len(PALETTE) == 5
    assert set(colors) == {t for t in T if 0 in t or 0 not in plane(t)}
    logs = {}
    for e in subsets(IDS):
        messages = Counter()
        first = Counter()
        second = Counter()
        decoder = {}
        for c in C:
            if not e <= c:
                continue
            w, x, y, z = c
            mark = 0 if 0 in c else w ^ x ^ y ^ z
            assert mark in c
            for v in c - e:
                t = e | {v}
                if mark not in t:
                    continue
                m, b = colors[t], plane(t)
                decoded = decoder.setdefault(m, b)
                assert b & c == t and decoded == b
                units = 1 if mark in e else 2
                messages[m] += units
                first[b] += units
                second[c] += units
                by_input = logs.setdefault((b, c, m), {})
                assert e not in by_input
                by_input[e] = units
        assert messages.total() == 24
        assert len(first) == 3 and set(first.values()) == {8}
        assert len(second) == 12 and set(second.values()) == {2}
    assert len(logs) == 168
    for (b, c, m), probs in logs.items():
        assert set(probs) == set(subsets(b & c))
        assert sorted(probs.values()) == [1, 1, 2]
    print("values, active triples, final logs", len(PALETTE), len(colors), len(logs))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    upper()
    lower()
