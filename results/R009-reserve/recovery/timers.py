# SPDX-License-Identifier: Apache-2.0
"""Small exact repeated-recovery message counts. No external solver."""
from itertools import combinations_with_replacement
from math import comb


def vectors(h, k):
    return list(combinations_with_replacement(range(h+1), k))


def tick(y):
    return tuple(max(0, v-1) for v in y)


def gap_code(x, loss):
    q = loss+1
    t = x[-1]
    return tuple(max(0, t-(t-v)//q*q) for v in x)


def solve(h, k, loss):
    inputs = vectors(h, k)
    states = vectors(h+loss, k)
    chains = {}
    covers = {}
    for y in states:
        z = y
        chain = set()
        while z not in chain:
            chain.add(z)
            z = tick(z)
        chains[y] = frozenset(chain)
        covers[y] = {x for x in inputs if all(a <= b <= a+loss for a, b in zip(x, y))}
    candidates = {x: [y for y in states if x in covers[y]] for x in inputs}
    best = set().union(*(chains[gap_code(x, loss)] for x in inputs))
    initial = len(best)
    visited = set()

    def search(chosen, left):
        nonlocal best
        if len(chosen) >= len(best) or chosen in visited:
            return
        visited.add(chosen)
        if not left:
            best = chosen
            return
        # Branch on every possible code for one still-uncovered input.
        x = max(left, key=lambda a: (a[-1], -len(candidates[a]), a))
        for y in sorted(candidates[x], key=lambda b: len(chains[b]-chosen)):
            add = chains[y]-chosen
            search(chosen | add, left.difference(*(covers[b] for b in add)))

    search(frozenset(), set(inputs))
    assert all(tick(y) in best for y in best)
    assert set().union(*(covers[y] for y in best)) == set(inputs)
    lower = max((l+1)*comb((h-l)//(2*loss+1)+k-1, k-1) for l in range(h+1))
    one = comb(h//(loss+1)+k, k)
    assert max(one, lower) <= len(best) <= initial
    assert initial <= (h+1)*comb(h//(loss+1)+k-1, k-1)
    if k == 1:
        assert len(best) == h+1
    return one, lower, len(best), initial


def grouped(h, k):
    # loss=h-1. Group the possible positive numbers of top coordinates.
    codes = {(0,)*k}
    for lo in range(1, k+1, h):
        group = range(lo, min(lo+h, k+1))
        v = tuple(next((h+len(group)-1-t for t, i in enumerate(group) if pos >= k-i),
                       h-1) for pos in range(k))
        while v not in codes:
            codes.add(v)
            v = tick(v)
    assert len(codes) == 1+k+(h-1)*((k+h-1)//h)
    assert all(tick(v) in codes for v in codes)
    for x in vectors(h, k):
        assert any(all(a <= b < a+h for a, b in zip(x, y)) for y in codes)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for h in range(1, 8):
        for k in range(1, 12):
            grouped(h, k)
    print("H K slack | one-cut packing exact-countdown gap-code")
    for k in (1, 2, 3):
        for h in range(1, 7 if k < 3 else 5):
            for loss in (0, 1, 2):
                print(h, k, loss, "|", *solve(h, k, loss))
