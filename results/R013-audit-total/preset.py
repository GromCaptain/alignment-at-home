# SPDX-License-Identifier: Apache-2.0
"""Check the 2+1 construction on named 16-bit words."""
from itertools import combinations
from math import lcm
from pathlib import Path

Q = (7, 8, 9)


def choices():
    # Masks of the omitted pair and integer tickets for that pair.
    for i, j in combinations(range(16), 2):
        holes = (1 << i) | (1 << j)
        if i//4 == j//4 and not (holes & 19):
            yield holes, (96, 76, 63, 63)[i//4]


def lookup(read, holes):
    # Records 0,1 and 4 are always read. Complement if they have a majority of ones.
    flip = (read & 19).bit_count() >= 2
    if flip:
        read ^= 65535 ^ holes
    a, b, i, j, k, m = ((read & mask).bit_count() for mask in (3, 16, 12, 224, 3840, 61440))
    row = (holes.bit_length()-1)//4
    if row < 2:
        k, m = max(k, m), min(k, m)
    elif row == 2:
        k, m = m, k
    h = max(0, 2-row)
    return "".join(map(str, (h, a, b, i, j, k, m))), flip


def test():
    table = {}
    for line in Path(__file__).with_name("preset.txt").read_text(encoding="ascii").splitlines():
        key, *weights = line.split()
        w = tuple(map(int, weights))
        assert key not in table and len(w) == 3 and min(w) >= 0 and sum(w) > 0
        table[key] = w
    scale = lcm(*(sum(w) for w in table.values()))
    tickets = list(choices())
    assert len(tickets) == 16 and sum(r for _, r in tickets) == 1080
    target = {7: (32, 38, 20), 8: (21, 48, 21), 9: (20, 38, 32)}
    used = set()
    boards = 0
    extra = {t: set() for t in Q}
    for holes, _ in tickets:
        assert holes.bit_count() == 2 and holes & 19 == 0
    leaves = {}
    for x in range(65536):
        total = x.bit_count()
        if total not in Q:
            continue
        boards += 1
        counts = [((x >> i) & 15).bit_count() for i in range(0, 16, 4)]
        verdict = sum(max(n, 4-n) for n in counts) > 10
        law = [0, 0, 0]
        for holes, r in tickets:
            read = x & ~holes
            key, flip = lookup(read, holes)
            used.add(key)
            w = table[key][::-1] if flip else table[key]
            for i, n in enumerate(w):
                if n:
                    q = Q[i]
                    leaf = holes, read, q, total == q
                    assert leaves.setdefault(leaf, verdict) == verdict
                    law[i] += r*n*(scale//sum(w))
            if holes == 12:
                # Add one ticket to the unique pair omitted in row 0.
                extra[total].add(tuple(n*(scale//sum(w)) for n in w))
        assert law == [12*scale*n for n in target[total]]
    assert used == table.keys() and boards == 35750
    print("boards, pairs, keys, scale", boards, len(tickets), len(used), scale)
    # The original law is constant at each total, so the numbers of
    # distinct laws after perturbation equal the counts of extra vectors.
    print("laws with one extra ticket", [len(extra[t]) for t in Q])
    assert all(len(extra[t]) > 1 for t in Q)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    test()
