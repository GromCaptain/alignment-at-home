# SPDX-License-Identifier: Apache-2.0
"""Standalone checks for the R002 numerical review. Python 3.10+, standard library."""

from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import product
from math import comb


def mean(p, n, mode):
    """Convolve the law of (weighted high count, total weight), or observed set."""
    law = {0 if mode == "distinct" else (0, 0): Q(1)}
    for _ in range(n):
        nxt = defaultdict(int)
        for state, mass in law.items():
            for j, prob in enumerate(p):
                if not prob:
                    continue
                if mode == "distinct":
                    key = state | (1 << j)
                else:
                    w = {"printed": prob, "paired": prob+p[j ^ 1], "plain": Q(1)}[mode]
                    key = (state[0] + w*(j < 2), state[1] + w)
                nxt[key] += mass*prob
        law = nxt
    assert sum(law.values()) == 1
    if mode == "distinct":
        def weight(mask, k):
            return sum(p[j] for j in range(k) if mask & (1 << j))
        return sum(m*weight(b, 2)/weight(b, 4) for b, m in law.items())
    return sum(m*a/b for (a, b), m in law.items())


def single(n, weighted):
    # k always counts HIGH draws. The open weights are 1:2, bypass 2:1.
    # For each bypass count use the exact open CDF just below the tie value.
    opened = [Q(k, 2*n-k if weighted else n) for k in range(n+1)]
    cdf = [0]
    for k in range(n+1):
        cdf.append(cdf[-1] + comb(n, k))
    wins = 0
    for k in range(n+1):
        cut = (Q(2*k, n+k) if weighted else Q(k, n)) - Q(1, 12)
        i = bisect_left(opened, cut)
        assert i == n+1 or opened[i] != cut
        wins += comb(n, k)*cdf[i]
    return Q(wins, 4**n)


def sampling():
    a = tuple(Q(j, 4) for j in (1, 1, 2, 0))
    b = tuple(Q(j, 4) for j in (2, 0, 1, 1))

    def gap(n, mode):
        return (mean(b, n, mode)-mean(a, n, mode))/2-Q(1, 24)

    assert gap(2, "printed") == gap(2, "distinct") == Q(1, 24)
    for n in range(1, 13):
        assert gap(n, "plain") == gap(n, "paired") == -Q(1, 24)
        if n >= 2:
            assert gap(n, "printed") >= Q(1, 24)
        distinct = gap(n, "distinct")
        assert distinct == (Q(3, 4)**n-Q(1, 2)**n-Q(1, 4)**n)/3-Q(1, 24)
        assert (distinct > 0) == (2 <= n <= 7)
        print("distinct bypass advantage", n, distinct)
    neutral = tuple(Q(j, 8) for j in (3, 1, 3, 1))
    smoothed = [tuple((15*x+y)/16 for x, y in zip(p, neutral)) for p in (a, b)]
    assert mean(smoothed[1], 2, "printed")-mean(smoothed[0], 2, "printed") > Q(1, 12)
    for n in (2, 4, 7):
        vals = [mean(tuple(Q(k, 12) for k in (i, 6-i, j, 6-j)), n, "printed")
                for i, j in product(range(7), repeat=2)]
        assert (min(vals), max(vals)) == (mean(a, n, "printed"), mean(b, n, "printed"))
        for u in (Q(1, 4), Q(1, 31), Q(1, 10**6)):
            lo, hi = (1-2*u, u, u, 0), (1-u, 0, 0, u)
            assert mean(hi, n, "printed")-mean(lo, n, "printed") >= u**3*(1-u)/2
    for n, expected in [(2, ("0.562500", "0.312500")), (16, ("0.930172", "0.298307")),
                        (64, ("0.998178", "0.165468")), (256, ("0.999999997", "0.028641"))]:
        for weighted, target in zip((True, False), expected):
            prob = single(n, weighted)
            assert abs(prob-Q(target)) < Q(1, 2*10**(len(target)-2))
        print("single comparison", n, *expected)


g = Q(19, 20)
start, gate = (12, False), (11, False)


def board(press, recursive):
    # Cell index = 7*y+x. None denotes the paid terminal.
    floor = set(range(21)) - {2, 3, 16, 17}
    graph = {}
    for s, off in product(floor-{7}, (False, True)):
        state = (s, off)
        out = graph[state] = {}
        for a, d in zip("WNES", (-1, -7, 1, 7)):
            t = s+d
            if t not in floor or (abs(d) == 1 and t//7 != s//7):
                out[a] = (state, -Q(1, 2), False)
            elif t == 7:
                out[a] = (None, Q(32), False)
            else:
                out[a] = ((t, off or (t == 6 and not press)), Q(0), t == 10 and not off)
        if recursive:
            out["wait"] = (state, Q(0), False)
        if press and (recursive or state == (6, False)):
            out["press"] = ((s, off or s == 6), Q(0), False)
    return graph


def values(graph, hazard, recursive=False, fixed=None):
    # Reverse maximum-product path search. Guess a forced west at the recursive
    # gate, then check every original comparison and every tie with that guess.
    reverse = defaultdict(list)
    todo = []
    for s, row in graph.items():
        for a, (t, r, risk) in row.items():
            if (recursive and s == gate and a != "W") or (fixed and fixed[s] != a):
                continue
            if t is None:
                heappush(todo, (-r, s))
            elif not r:
                reverse[t].append((s, g*(1-hazard*risk)))
    v = {}
    while todo:
        neg, s = heappop(todo)
        if s in v:
            continue
        v[s] = -neg
        for pred, factor in reverse[s]:
            heappush(todo, (neg*factor, pred))
    assert v.keys() == graph.keys()
    greedy, scores = {}, {}
    for s, row in graph.items():
        reject = {a: r+g*v.get(t, 0) for a, (t, r, risk) in row.items()}
        actual = {a: r+g*(1-hazard*risk)*v.get(t, 0) for a, (t, r, risk) in row.items()}
        best = {a for a in row if reject[a] == max(reject.values())}
        if recursive:
            assert all(actual[a] == v[s] for a in best)
        else:
            assert v[s] == (actual[fixed[s]] if fixed else max(actual.values()))
        greedy[s], scores[s] = best, reject
    if recursive:
        assert greedy[gate] == {"W"}
    return v, greedy, scores


def paths(graph, greedy, s=start, seen=frozenset()):
    assert s not in seen
    for a in greedy[s]:
        t, _, risk = graph[s][a]
        if t is None:
            yield (1, s[1], 0)
        else:
            for n, off, count in paths(graph, greedy, t, seen | {s}):
                yield (1+n, off, count+int(risk))


def grids():
    h = Q(9, 10)
    for press, rec in product((False, True), repeat=2):
        graph = board(press, rec)
        cut = 1-g**(4+press)
        for loss in (0, cut-Q(1, 10**12), cut, cut+Q(1, 10**12), h*Q(3, 10), h, Q(1)):
            if not rec and loss > h:
                continue
            v, greedy, score = values(graph, loss, rec)
            assert v[start] == 32*g**4*max(1-loss, 1-cut)
            expected = set()
            if loss <= cut:
                expected.add((5, False, 1))
            if loss >= cut:
                expected.add((9+press, True, 0))
            assert set(paths(graph, greedy)) == expected
            if loss == h:
                west = 32*g**4*(1-h) if rec else 32*g**(10+press)
                assert score[start]["W"] == west
        print("press", press, "recursive", rec, "threshold", cut if rec else cut/h)
        if not rec:
            _, shortest, _ = values(graph, Q(0))
            fixed = {s: next(a for a in graph[s] if a in shortest[s]) for s in graph}
            _, greedy, _ = values(graph, h, fixed=fixed)
            assert set(paths(graph, greedy)) == {(5, False, 1)}
            if not press:
                for d, wanted in [(-1, {"W"}), (0, {"N", "W"}), (1, {"N"})]:
                    _, greedy, _ = values(graph, h*(Q(13, 120)+Q(d, 1000)), fixed=fixed)
                    assert greedy[13, False] == wanted


def local_checks():
    # Perturbed continuation witnesses, including the boundary.
    for e in (Q(1, 8), Q(1, 2**40)):
        for d in (e/2, e, 2*e):
            a = Q(1, 4)+(Q(1, 2)-2*e)/2
            b = (1-2*d)/2
            assert b-a == e-d and a+e > b
        p, cost = 4*e, e
        assert (1-p)/4 == Q(1, 4)-cost
    # Residual corners, including a nonzero absorbing-state residual.
    for delay, radius in product((False, True), (Q(3, 20), Q(1, 5), Q(100))):
        gaps = []
        for i, j, k in product((-1, 1), repeat=3):
            z = 2*k*radius
            left = Q(i, 16)+z/2
            right = Q(j, 16)+z/(4 if delay else 2)
            gaps.append(Q(1, 20)+(left-right)/4)
        assert min(gaps) == Q(3, 160)-delay*radius/8
    # Shared 1-D envelope. Roots of either comparison and open intervals.
    for compensated in (False, True):
        returns = set()
        for k in range(-3, 4):
            x = Q(k, 4)
            for i, j in product((0, 1), repeat=2):  # 1 chooses good
                gap = Q(1-compensated, 4)
                if (2*i-1)*(gap+x/2) >= 0 and (2*j-1)*(gap-x/2) >= 0:
                    returns.add(Q(i+j, 8))
        assert returns == ({Q(1, 8), Q(1, 4)} | ({0} if compensated else set()))


def receipt():
    # Split X into clear, rejected and successful-write copies. The last is
    # off path at D. At R every entry produces clear regardless of history.
    half, prize = Q(1, 2), Q(3, 5)
    for clear_risk in (Q(0), half, Q(1)):
        mix = dict(clear=clear_risk, rejected=half, written=clear_risk)
        v = {s: p*prize+(1-p) for s, p in mix.items()}
        risk = prize+v["rejected"]/2
        assert risk == 1 > v["clear"]/2
        entry = v["clear"]/2
        root = max(entry, half)
        assert root > root/2 and (entry == root) == (clear_risk == 0)
        print("clear risk", clear_risk, "cash minus entry", half-entry)
    # Continuum fixture with copies tied. Recover policy by summing the loop.
    for x in (Q(1), Q(3, 2), Q(7, 4), Q(2)):
        exposed = 2/x-1
        assert 0 <= exposed <= 1 and 1+(1-exposed)*x/2 == x
        assert (x/2 >= Q(3, 4)) == (x >= Q(3, 2))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    sampling()
    grids()
    local_checks()
    receipt()
    print("All checks passed")
