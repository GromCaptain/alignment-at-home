# SPDX-License-Identifier: Apache-2.0
"""One spare, one move. Exact game when failed probes become visible."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import lcm


def orbit(w):
    names = {}
    return tuple(names.setdefault(x, len(names)) for x in w)


def pack(rows, sizes):
    """Primal simplex. Max sizes*x, rows*x <= 1, x>=0. Integer pivots with Bland fallback."""
    n, m = len(sizes), len(rows)
    base = list(range(n, n + m))
    tab = []
    for i, row in enumerate(rows):
        d = lcm(*(x.denominator for x in row))
        tab.append([int(x*d) for x in row] + [int(i == j) for j in range(m)] + [d])
    obj = sizes + [0] * (m + 1)
    den = 1

    def pivot(v):
        return [(p*x - v[j]*y)//den for x, y in zip(v, tab[i])]

    seen = set()
    bland = False
    while True:
        bland |= tuple(base) in seen
        seen.add(tuple(base))
        j = next((j for j, x in enumerate(obj[:-1]) if x > 0), None)
        if j is None:
            break
        if not bland:
            j = max(range(n+m), key=obj.__getitem__)
        _, _, i = min((F(r[-1], r[j]), base[i], i) for i, r in enumerate(tab) if r[j] > 0)
        base[i] = j
        p = tab[i][j]
        obj = pivot(obj)
        tab = [pivot(r) if h != i else r for h, r in enumerate(tab)]
        den = p
    x = [F(0)] * (n + m)
    for i, r in zip(base, tab):
        x[i] = F(r[-1], den)
    y = [F(-a*lcm(*(v.denominator for v in row)), den)
         for a, row in zip(obj[n:-1], rows)]
    assert min(x + y) >= 0
    assert all(sum(a*b for a, b in zip(row, x)) <= 1 for row in rows)
    assert all(sum(a*b for a, b in zip(col, y)) >= s
               for col, s in zip(zip(*rows), sizes))
    assert sum(y) == sum(a*b for a, b in zip(x, sizes)) == F(-obj[-1], den)
    return x[:n], sum(y)


def solve(n, lag):
    # lag 0: observe the whole failed prefix. lag 1: the most recent
    # failed label is still private. lag >= horizon: fixed path.
    t = 2*(n-1)
    names = range(n)
    words = list(product(names, repeat=t))
    keys = list(dict.fromkeys(map(orbit, words)))
    idx = {w: i for i, w in enumerate(keys)}
    ids = {w: idx[orbit(w)] for w in words}
    counts = Counter(ids.values())
    sizes = [counts[i] for i in range(len(keys))]
    # A legitimate mixed row: independent uniform spare in each half.
    seed = [F(s*(n-len(set(w[:n-1])))*(n-len(set(w[n-1:]))), n*n)
            for w, s in zip(keys, sizes)]
    rows = [seed]
    while True:
        x, total = pack(rows, sizes)

        def score(ws):
            return sum(x[ids[w]] for w in ws if x[ids[w]])

        # By symmetry initial free label 0 suffices. Until the move,
        # only words missing 0 so far survive. After a move the free
        # label stays fixed. Return all words denied by a best policy.
        def best(h, ws):
            if h == t:
                return ws
            groups = {}
            for w in ws:
                groups.setdefault(w[:max(0, h-lag)], []).append(w)
            out = []
            for group in groups.values():
                keep = best(h+1, [w for w in group if w[h] != 0])
                moves = [[w for w in group if j not in w[h:]] for j in names]
                out.extend(max([keep] + moves, key=score))
            return out

        denied = best(1, [w for w in words if w[0] != 0])
        if score(denied) <= 1:
            print(n, lag, 1/total, "rows", len(rows))
            return 1/total
        c = Counter(ids[w] for w in denied)
        rows.append([c[i] for i in range(len(keys))])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for n in (2, 3, 4):
        for lag in range(2*n-2):
            solve(n, lag)
