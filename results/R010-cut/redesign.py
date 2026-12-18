# SPDX-License-Identifier: Apache-2.0
"""R010 r1. Finite checks for the two redesign arguments."""
from collections import Counter, defaultdict
from itertools import combinations, product


def subsets(items, size):
    return [frozenset(c) for c in combinations(sorted(items), size)]


def plane(block):
    a, b, c, d = sorted(block)
    return a ^ b ^ c ^ d == 0


IDS = frozenset(range(8))
PAIRS = subsets(IDS, 2)
TRIPLES = subsets(IDS, 3)
BLOCKS = subsets(IDS, 4)
PLANES = [b for b in BLOCKS if plane(b)]
OTHERS = [b for b in BLOCKS if not plane(b)]


def counts():
    checked = 0
    for d, c in product(TRIPLES + BLOCKS, BLOCKS):
        i = len(d & c)
        coefficient = 1 - i + i * (i - 1) // 2
        if len(d) == 3:
            assert coefficient == (i == 0) + (i == 3)
        else:
            assert coefficient == (i == 0) + (i == 3) + 3 * (i == 4)
            assert sum(t <= c for t in subsets(d, 3)) == (
                coefficient + (c == d) - (c == IDS - d))
        checked += 1
    print("triple and four-set coefficients", checked)


def perturb(change):
    # Units of 1/48. Keep indexed lists in the order used in the example.
    r = [frozenset([0, 1, 2, 3]), frozenset([0, 1, 4, 5])]
    s = [frozenset([0, 1, 2, 4]), frozenset([0, 1, 2, 5])]
    first, second, logs = Counter(), Counter(), defaultdict(Counter)
    for b, c in product(PLANES, OTHERS):
        if len(b & c) != 3:
            continue
        for e in subsets(b & c, 2):
            weight = 2
            if change and e == {0, 1} and b in r and c in s:
                weight += 1 if r.index(b) == s.index(c) else -1
            first[e, b] += weight
            second[e, c] += weight
            logs[b, c][e] += weight
    assert len(first) == 28 * 3 and set(first.values()) == {16}
    assert len(second) == 28 * 12 and set(second.values()) == {4}
    assert all(set(w) == set(subsets(b & c, 2)) for (b, c), w in logs.items())
    print("logs, unequal likelihood", len(logs),
          sum(len(set(w.values())) > 1 for w in logs.values()))
    return first, second, set(logs)


def messages():
    # For each of three first choices, mark the bit values it can send.
    possible = 0
    for masks in product(({0}, {1}, {0, 1}), repeat=3):
        groups = [{i for i in range(3) if bit in masks[i]} for bit in (0, 1)]
        if any(len(g) == 3 for g in groups):
            continue  # no allowed missed duo at that message
        possible += 1
        assert all(groups)
        if all(any(i not in g for g in groups) for i in range(3)):
            assert sorted(map(len, groups)) == [1, 2]
        for j, g in enumerate(groups):
            if len(g) == 1:
                assert groups[1 - j] == set(range(3)) - g
    print("possible support masks", possible)


def complement_counts():
    checked = 0
    for d in PLANES:
        assert IDS - d in PLANES
        for e in subsets(d, 2):
            f = d - e
            for c in OTHERS:
                # Coefficients in the two missed-duo probabilities.
                both = int(c & d in (e, f))
                assert both == (e <= c) + (f <= c) - int(len(c & d) == 3)
                checked += 1
    print("opposite pairs, coefficient checks", checked)


def triangles():
    tried = survived = 0
    for x in IDS:
        triples = [c - {x} for c in OTHERS if x in c]
        edges = [e for e in PAIRS if x not in e]
        # For a marked edge e, any active triple with its mate must hit e.
        allows = {}
        for e in edges:
            d, = [b for b in PLANES if e | {x} <= b]
            mate, = d - e - {x}
            allows[e] = {t for t in triples if mate not in t or e & t}
        for v in IDS - {x}:
            # Even without the nonplane condition no triple avoiding v
            # can be a union of mates about v.
            for t in subsets(IDS - {x, v}, 3):
                assert any((x ^ v ^ a) not in t for a in t)
        for a in triples:
            marks = subsets(a, 2)
            for t in triples:
                if all(t in allows[e] and not e <= t for e in marks):
                    assert len(t & a) == 1
        for a, b in combinations(triples, 2):
            tried += 1
            marks = subsets(a, 2) + subsets(b, 2)
            permitted = set.intersection(*(allows[e] for e in marks))
            if a not in permitted or b not in permitted:
                continue
            unmarked = [t for t in permitted if all(not e <= t for e in marks)]
            if set().union(*unmarked) == IDS - {x}:
                survived += 1
    print("triangle pairs, surviving", tried, survived)
    assert tried == 3024 and not survived


if __name__ == "__main__":
    counts()
    assert perturb(False) == perturb(True)
    messages()
    complement_counts()
    triangles()
