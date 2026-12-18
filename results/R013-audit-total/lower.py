# SPDX-License-Identifier: Apache-2.0
"""R013 r1. Work backward from a hard cap, retaining the four named rows."""

from itertools import product

T = frozenset((7, 8, 9))
SETS = [frozenset(t for t, keep in zip(sorted(T), flags) if keep)
        for flags in product((False, True), repeat=3) if any(flags)]
MENUS = [(7, 8, 9), (7, 9)]
INF = 17  # no deadline can work
ROWS = [(r, k) for r in range(5) for k in range(r + 1)]  # reads and ones
EMPTY = ((0, 0),) * 4


def population():
    # Bit j of a mask represents assignment j. Predict one bit per row.
    pred = [sum(b << (4 * i) for i, b in enumerate(p))
            for p in product((0, 15), repeat=4)]
    outcomes = {(t, v): 0 for t in T for v in (False, True)}
    match = {(i, row): 0 for i in range(4) for row in ROWS}
    for j in range(1 << 16):
        t = j.bit_count()
        if t not in T:
            continue
        yes = any((p ^ j).bit_count() < 6 for p in pred)
        bit = 1 << j
        outcomes[t, yes] |= bit
        for i in range(4):
            w = j >> (4 * i)
            for r in range(5):
                k = (w & ((1 << r) - 1)).bit_count()
                match[i, (r, k)] |= bit
    print("assignments (no, yes)", sorted((t, outcomes[t, False].bit_count(),
                                          outcomes[t, True].bit_count()) for t in T))
    assert sum(m.bit_count() for m in outcomes.values()) == 35750
    return match, outcomes


def unresolved(x, match, outcomes):
    # Filter by observed counts in the first r positions of each row.
    # Permuting read positions to match the actual answers preserves both labels.
    pool = match[0, x[0]] & match[1, x[1]] & match[2, x[2]] & match[3, x[3]]
    no = {t for t in T if pool & outcomes[t, False]}
    yes = {t for t in T if pool & outcomes[t, True]}
    return {s for s in SETS if s & no and s & yes}


def rewind(x, following):
    # For every read there must be a reply that keeps the verdict open.
    bad = set(SETS)
    wait = [INF, INF]
    for i, (r, k) in enumerate(x):
        if r == 4:
            continue
        left, right = [following[x[:i] + ((r + 1, k + b),) + x[i + 1:]]
                       for b in (0, 1)]
        bad.intersection_update(left[0] | right[0])
        for h in range(len(MENUS)):
            wait[h] = min(wait[h], max(left[1][h], right[1][h]))
    return bad, wait


def earliest(layers, cap, match, outcomes):
    following = {}
    for d in range(cap, -1, -1):
        layer = {}
        for x in layers[d]:
            if d == cap:
                bad, wait = unresolved(x, match, outcomes), [INF, INF]
            else:
                bad, wait = rewind(x, following)
            for h, menu in enumerate(MENUS):
                if any(frozenset([t]) not in bad and T - {t} not in bad for t in menu):
                    wait[h] = d
            layer[x] = bad, wait
        following = layer
    return following[EMPTY]


def main():
    match, outcomes = population()
    layers = [[] for _ in range(17)]
    for x in product(ROWS, repeat=4):
        layers[sum(r for r, k in x)].append(x)
    for cap, expected in [(11, [INF, INF]), (12, [12, INF]), (13, [12, INF]),
                          (14, [2, 9]), (15, [0, 0]), (16, [0, 0])]:
        bad, times = earliest(layers, cap, match, outcomes)
        print("budget", cap, "earliest", times, "unsolved without question",
              sorted(tuple(sorted(s)) for s in bad))
        assert times == expected
        assert bad == {s for s in SETS if cap < {1: 12, 2: 15, 3: 16}[len(s)]}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
