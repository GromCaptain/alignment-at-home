# SPDX-License-Identifier: Apache-2.0
"""Generate candidate R013 plans in memory. See last.py for the exact check."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product
from math import comb, lcm, prod

T = (7, 8, 9)
EMPTY = ((0, 0),)*4


@cache
def completions(x):
    # The last record occupies its own slot. Count the other three in
    # that row separately. At the root use a specified blank record.
    if len(x) == 4:
        x = ((0, 0),) + x
    out = Counter()
    cells = tuple(zip(x, (1, 3, 4, 4, 4)))
    for c in product(*(range(a, h+1-b) for (a, b), h in cells)):
        if sum(c) in T:
            p = c[:2] + tuple(sorted(c[2:]))
            out[p] += prod(comb(h-a-b, n-a) for n, ((a, b), h) in zip(c, cells))
    return out


def flip(p):
    return (1-p[0], 3-p[1], *(4-n for n in p[:1:-1]))


size = completions(EMPTY)
low = [p for p in sorted(size) if sum(p) == 7]
mid = [p for p in sorted(size) if sum(p) == 8 and p <= flip(p)]
A, B = (0, 1, 2, 2, 2), (0, 2, 2, 2, 2)
differences = ([(p, k, A) for p in low if p != A for k in T]
               + [(p, k, B) for p in mid if p != B for k in T]
               + [(flip(B), 7, B)])
N = len(differences) + 1
scale = lcm(*(2*n for n in size.values()))
index = {pair: j for j, pair in enumerate(product(size, T))}


def terms(p, k):
    return index[p, k], index[flip(p), 16-k], scale//(2*size[p])


coords = [(terms(p, k), terms(r, k)) for p, k, r in differences]


def graph(cap, *, request_from=None, stop_from=0, track_order=False):
    """Compile legal decisions in child-first order. 0 is an empty branch."""
    nodes = [((), ())]
    states = {}
    first = 12 if cap == 13 else 14
    if request_from is not None:
        first = request_from

    def add(opts, ends=()):
        if opts or ends:
            nodes.append((opts, ends))
            return len(nodes)-1
        return None

    @cache
    def read(z, q, f, just_asked):
        # With order tracked, allow separate read choices immediately
        # after asking. Each new read then resets the flag.
        if sum(map(sum, z)) == cap:
            return None
        opts = []
        for i, pair in enumerate(z):
            if sum(pair) == 4 or (i and z[i-1] == pair):
                continue
            rest = z[:i] + z[i+1:]
            a, b = [visit(((y, 1-y), pair)+rest, q, f, False) for y in (0, 1)]
            if a is not None and b is not None:
                opts.append((i, a, b))
        return add(opts)

    @cache
    def visit(x, q, f, just_asked):
        z = x
        if x != EMPTY:
            (a, b), (c, d) = x[:2]
            z = tuple(sorted(((a+c, b+d),)+x[2:]))
        r = read(z, q, f, just_asked)
        # 6 delegates to a read selector that can forget the old address.
        opts = [] if r is None else [(6, r, 0)]
        ends = []
        if not q and sum(map(sum, z)) >= first:
            for k in T:
                a, b = [visit(x, k, answer, track_order) for answer in (0, 1)]
                if a is not None and b is not None:
                    opts.append((k, a, b))
        if q:
            h = {p: n for p, n in completions(x).items() if (sum(p) == q) == f}
            if not h:
                return 0
            verdicts = {abs(p[0]+p[1]-2)+sum(abs(a-2) for a in p[2:]) > 2 for p in h}
            if len(verdicts) == 1 and sum(map(sum, z)) >= stop_from:
                ends = [(index[p, q], n) for p, n in h.items()]
        i = add(opts, ends)
        if i:
            states[i] = (x, q, f, just_asked) if track_order else (x, q, f)
        return i

    top = visit(EMPTY, 0, 0, False)
    seen = {0}

    def walk(i):
        if i not in seen:
            seen.add(i)
            for _, a, b in nodes[i][0]:
                walk(a)
                walk(b)

    walk(top)
    read.cache_clear()
    visit.cache_clear()
    return nodes, states, sorted(seen-{0})


def column(dag, weights):
    # Maximize a linear function of the histogram differences by recursion.
    nodes, states, order = dag
    g = [0]*len(index)
    for ((a, b, d), (c, e, h)), t in zip(coords, weights):
        g[a] += d*t
        g[b] += d*t
        g[c] -= h*t
        g[e] -= h*t
    val, pick = [0]*len(nodes), [None]*len(nodes)
    for i in order:
        opts, ends = nodes[i]
        m = sum(g[k]*n for k, n in ends) if ends else None
        for op, a, b in opts:
            h = val[a]+val[b]
            if m is None or h > m:
                m = h
                pick[i] = (op, a, b)
        val[i] = m

    out, flow = [0]*len(index), [0]*len(nodes)
    flow[order[-1]] = 1
    plan = {}
    for i in reversed(order):
        if not flow[i]:
            continue
        if pick[i] is None:
            op = 4  # stop
            for k, n in nodes[i][1]:
                out[k] += flow[i]*n
        else:
            op, a, b = pick[i]
            flow[a] += flow[i]
            flow[b] += flow[i]
            if op == 6:
                op = pick[a][0]
        if i in states:
            plan[states[i]] = op
    vec = [d*(out[a]+out[b])-h*(out[c]+out[e]) for (a, b, d), (c, e, h) in coords]
    assert sum(a*b for a, b in zip(weights, vec)) == val[order[-1]]
    return vec+[1], plan


def exact(s):
    # Fraction-free elimination. Enforce zero differences and unit total.
    n = len(s)
    N = len(s[0][0])
    a = [list(row)+[int(i == N-1)] for i, row in enumerate(zip(*(v for v, _ in s)))]
    den = 1
    for i in range(n):
        pivot = next((k for k in range(i, N) if a[k][i]), None)
        if pivot is None:
            return None
        a[i], a[pivot] = a[pivot], a[i]
        p = a[i][i]
        for j in range(i+1, N):
            q = a[j][i]
            for k in range(i+1, n+1):
                a[j][k] = (a[j][k]*p-q*a[i][k])//den
        den = p
    u = [Fraction(0)]*n
    for i in reversed(range(n)):
        u[i] = (Fraction(a[i][-1])-sum(u[j]*a[i][j] for j in range(i+1, n)))/a[i][i]
    if min(u) < 0 or sum(u) != 1:
        return None
    factor = lcm(*(x.denominator for x in u))
    mass = [int(x*factor) for x in u]
    if any(sum(k*v[j] for k, (v, _) in zip(mass, s)) for j in range(N-1)):
        return None
    return [(k, p) for k, (_, p) in zip(mass, s) if k]


# Floating point below only suggests sets of plans to try in exact().
def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def reset(v):
    # Inverse Gram matrix for the columns augmented by a final 1.
    a = [[1+dot(x, y) for x in v]+[float(i == j) for j in range(len(v))]
         for i, y in enumerate(v)]
    for i in range(len(v)):
        r = [x/a[i][i] for x in a[i]]
        a = [r if j == i else [x-row[i]*z for x, z in zip(row, r)]
             for j, row in enumerate(a)]
    return [row[len(v):] for row in a]


def extend(inv, v):
    k = [1+dot(x, v[-1]) for x in v[:-1]]
    y = [dot(r, k) for r in inv]
    piv = 1+dot(v[-1], v[-1])-dot(y, k)
    if piv < 1e-12:
        return reset(v)
    y.append(-1.0)
    return [[a+(b/piv)*c for a, c in zip(row+[0.], y)]
            for row, b in zip(inv+[[0.]*len(inv)], y)]


def drop(inv, j):
    k = inv[j]
    return [[a-(row[j]/k[j])*b for a, b in zip(row[:j]+row[j+1:], k[:j]+k[j+1:])]
            for row in inv[:j]+inv[j+1:]]


def generate(cap):
    dag = graph(cap)
    s = [column(dag, [0]*N)]
    a = [1.0]
    for i in range(600):
        v = [[x/scale for x in vec[:-1]] for vec, _ in s]
        if i % 80 == 0:
            inv = reset(v)
        center = [dot(row, a) for row in zip(*v)]
        if len(s) >= (134 if cap == 13 else 117) and dot(center, center) < 1e-15:
            r = exact(s)
            if r:
                return r
        w = [round(-t*10**13) for t in center]
        col, plan = column(dag, w)
        a.append(0.0)
        s.append((col, plan))
        v.append([x/scale for x in col[:-1]])
        inv = extend(inv, v)
        while True:
            # Move towards the closest point of the affine span until
            # feasible, dropping any plan whose weight reaches zero.
            c = [sum(row) for row in inv]
            b = [x/sum(c) for x in c]
            if min(b) >= 0:
                a = b
                break
            step, j = min((x/(x-y), j) for j, (x, y) in enumerate(zip(a, b)) if y < 0)
            a = [(1-step)*x+step*y for x, y in zip(a, b)]
            inv = drop(inv, j)
            del a[j], v[j], s[j]
    raise RuntimeError("Search limit reached")
