# SPDX-License-Identifier: Apache-2.0
"""R013. Recover deterministic plans and verify the joint laws for two observation rules."""

from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).parent
builder = run_path(str(HERE / "build_last.py"))
checker = run_path(str(HERE / "last.py"))
flip = builder["flip"]
T = (7, 8, 9)


def recipe(track_order):
    name = "order.txt" if track_order else "count.txt"
    text, numbers = (HERE / name).read_text(encoding="ascii").split("seeds")
    scores = {}
    for line in text.splitlines():
        p, *values = line.split()
        x = tuple(map(int, p))
        assert len(values) == 6
        for flag in (1, 0):
            for q in T:
                v = Decimal(values[3*(1-flag)+q-7]) / 10**9
                scores[x, q, flag] = scores[flip(x), 16-q, flag] = v
    seeds = list(map(int, numbers.split()))
    assert len(scores) == 600 and len(set(seeds)) == len(seeds) == (279 if track_order else 262)
    return scores, seeds


def choices(nodes, states, order, scores, track_order):
    # A compact encoding for the witness. Select one of the feasible actions
    # at each node by a cumulative cutoff on the integers 0,...,2**32-1.
    labels = list(builder["index"])
    count = [0]*len(nodes)
    value = [Decimal(0)]*len(nodes)
    cuts = {}
    for i in order:
        opts, ends = nodes[i]
        items = []
        if ends:
            flag = states[i][3] if track_order else sum(map(sum, states[i][0])) == 13
            n = sum(c for j, c in ends)
            score = sum(c*scores[*labels[j], flag] for j, c in ends)
            items.append((-1, n, score))
        for k, (_, a, b) in enumerate(opts):
            items.append((k, count[a]+count[b], value[a]+value[b]))
        n = count[i] = items[0][1]
        assert all(m == n for _, m, _ in items)
        if not n or len(items) == 1:
            k, _, value[i] = items[-1]
            cuts[i] = [(2**32, k)]
            continue
        high = max(t for _, _, t in items)
        weights = [((t-high)/n).exp() for _, _, t in items]
        total = sum(weights)
        value[i] = high+n*total.ln()
        cuts[i] = []
        cumulative = Decimal(0)
        for (k, _, _), w in zip(items, weights):
            cumulative += w
            threshold = int((cumulative/total*2**32).to_integral_value(rounding="ROUND_CEILING"))
            cuts[i].append((threshold, k))
        assert cuts[i][-1][0] == 2**32
    return cuts


def number(i, seed):
    # Fixed 32-bit mixer for decoding only. The policy uses private tickets.
    a = (i+65537*seed+0x9e3779b9) & 0xffffffff
    a = ((a ^ (a >> 16))*0x7feb352d) & 0xffffffff
    a = ((a ^ (a >> 15))*0x846ca68b) & 0xffffffff
    return a ^ (a >> 16)


def decode(seed, nodes, states, top, cuts):
    selected, plan = {}, {}

    def visit(i):
        if not i or i in selected:
            return
        draw = number(i, seed)
        k = next(k for cutoff, k in cuts[i] if draw < cutoff)
        if k == -1:
            op = 4
        else:
            op, a, b = nodes[i][0][k]
            visit(a)
            visit(b)
            if op == 6:
                op = selected[a]
        selected[i] = op
        if i in states:
            plan[states[i]] = op

    visit(top)
    return plan


def plans(track_order):
    dag = builder["graph"](13, request_from=10, stop_from=12, track_order=track_order)
    nodes, states, order = dag
    with localcontext() as context:
        context.prec = 36
        scores, seeds = recipe(track_order)
        cuts = choices(nodes, states, order, scores, track_order)
    for seed in seeds:
        yield decode(seed, nodes, states, order[-1], cuts)

def equations(hist, sizes, track_order):
    # For each flag compare all three questions for every marked profile
    # to a reference at the same total. Complement symmetry covers total 9.
    rows = Counter()
    for (p, q, d, when), count in hist.items():
        flag = when == d if track_order else d == 13
        rows[p, q, flag] += count
        rows[flip(p), 16-q, flag] += count

    def scaled(p, q, flag):
        scale = builder["scale"]
        den = 2*sizes[p]
        assert scale % den == 0
        return rows[p, q, flag]*(scale//den)

    return [scaled(p, q, b)-scaled(r, q, b) for b in (1, 0)
            for p, q, r in builder["differences"]]+[1]


def verify(histograms, weights, sizes, track_order):
    sums = Counter()
    mass = sum(weights)
    for h, w in zip(histograms, weights, strict=True):
        assert type(w) is int and w > 0
        for (p, q, d, when), count in h.items():
            for x, k in ((p, q), (flip(p), 16-q)):
                flag = when == d if track_order else d == 13
                sums[x, k, flag] += count*w
                sums[x, when] += count*w

    laws, times = defaultdict(set), defaultdict(set)
    assert len(sizes) == 100
    for p, n in sizes.items():
        den = 2*16*n*mass
        row = tuple(Fraction(sums[p, q, b], den) for b in (0, 1) for q in T)
        t = sum(p)
        laws[t].add(row)
        times[t].add(Fraction(sums[p, 13], den))
    return laws, times


def check(track_order, legal, groups):
    print('order' if track_order else 'count', flush=True)
    sizes = Counter(groups[0].values())
    digest = sha256()
    hs = []
    for plan in plans(track_order):
        digest.update((repr(sorted(plan.items()))+"\n").encode("ascii"))
        hs.append(checker["replay"](plan, 13, legal, groups, request_from=10,
                                    track_order=track_order))
    print("plans, cases", len(hs), len(hs)*len(legal), flush=True)
    print("decoded SHA-256", digest.hexdigest(), flush=True)
    columns = [(equations(h, sizes, track_order), i) for i, h in enumerate(hs)]
    solution = builder["exact"](columns)
    assert solution and len(solution) == len(hs)
    by_index = {i: w for w, i in solution}
    weights = [by_index[j] for j in range(len(hs))]
    print("digits in total tickets", len(str(sum(weights))))
    laws, times = verify(hs, weights, sizes, track_order)
    for t in T:
        assert len(laws[t]) == 1
        row = next(iter(laws[t]))
        assert sum(row) == Fraction(1, 16)
        print(t, "Q with flag false then true", *[round(float(16*x), 8) for x in row])
        low, high = min(times[t]), max(times[t])
        print("range for a request after 13 given the address",
              round(float(16*low), 8), round(float(16*high), 8))
        assert low != high

    weights[0] += 1
    control, _ = verify(hs, weights, sizes, track_order)
    print("single-ticket perturbation", [len(control[t]) for t in T])
    assert all(len(control[t]) > 1 for t in T)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    data = checker["boards"]()
    for mode in (False, True):
        check(mode, *data)
