# SPDX-License-Identifier: Apache-2.0
"""R013 audit-total: independent check of the separate-observer integer bound.

Written by vladmesh via paseka-agent from the definitions in count.md; it does
not import or reuse the upstream programs. Only the charge table
count_costs.txt is read as data.

Model (count.md, "What must be protected"): 16 named records, 4 rows of 4;
total T in {7,8,9}; verdict yes iff sum_i max(x_i,4-x_i) > 10. The auditor
reads distinct records (cap 13), may ask once "T == q?" (q in 7,8,9) after at
least `first` reads, and must stop only when every board consistent with the
reads and the reply has the same verdict. A silent stop (no question) is
recorded as Q=8 with request/order flags false. Views: L = last new record,
D = number of distinct reads, A = reads at request time.
  count   : (Q, L, [D=13])     group 1 of the table
  request : (Q, L, [A>=13])    group 2
  length  : (Q, L, [D=13])     group 3   } "separate": sum of the two charges
  order   : (Q, L, [A=D])      group 4   }

Checks:
 1. zero sums: for every address j (all 16, by brute force over named boards),
    every T, q, flag and group, sum_y charge = 0;
 2. maximum total charge over all exact deterministic adaptive policies, by an
    explicit decision graph over (row counts, last-record row and bit, q,
    reply, A) states;
 3. W and the bound delta >= -M/W by brute force over named boards.
Usage: python3 -I -S -B lower_bound.py <count_costs.txt>
"""
import sys
from fractions import Fraction
from itertools import product
from math import comb

TS = (7, 8, 9)
GROUPS = ("count", "request", "length", "order")


def verdict(counts):
    return sum(max(c, 4 - c) for c in counts) > 10


def dual(p):
    b, o, *rest = p
    return (1 - b, 3 - o) + tuple(sorted(4 - n for n in rest))


def load_costs(path):
    cost = {g: {} for g in GROUPS}
    rows = 0
    for line in open(path, encoding="ascii"):
        if not line.strip():
            continue
        name, *vals = line.split()
        p = tuple(int(c) for c in name)
        vals = [int(v) for v in vals]
        assert len(vals) == 24
        rows += 1
        for gi, g in enumerate(GROUPS):
            for fi, flag in enumerate((1, 0)):
                for qi, q in enumerate(TS):
                    v = vals[6 * gi + 3 * fi + qi]
                    for key in ((p, q, flag), (dual(p), 16 - q, flag)):
                        assert cost[g].get(key, v) == v
                        cost[g][key] = v
    return cost, rows


def board_counts(y):
    return [((y >> (4 * i)) & 15).bit_count() for i in range(4)]


def profile(y, j):
    c = board_counts(y)
    b = (y >> j) & 1
    i = j // 4
    others = sorted(c[:i] + c[i + 1:])
    return (b, c[i] - b) + tuple(others)


BOARDS = [y for y in range(1 << 16) if y.bit_count() in TS]


def all_profiles():
    return {profile(y, 0) for y in BOARDS}


def check_zero_sums(cost):
    bad = 0
    for g in GROUPS:
        for j in range(16):
            acc = {}
            for y in BOARDS:
                p = profile(y, j)
                t = y.bit_count()
                for q in TS:
                    for flag in (0, 1):
                        acc[t, q, flag] = acc.get((t, q, flag), 0) + cost[g][p, q, flag]
            bad += sum(1 for v in acc.values() if v != 0)
    return bad


# ---------------------------------------------------------------- the game
class Game:
    """Explicit graph of exact deterministic policies (row-symmetric states).

    State: (lrow, beta, others, q, rho, da) where lrow=(reads, ones) of the row
    holding the last new record (including it), beta its bit, others the sorted
    (reads, ones) of the other three rows, q in {0,7,8,9} (0 = not asked),
    rho the reply, da the number of distinct reads when asked (-1 if not).
    The root has lrow=None.
    """

    def __init__(self, terms, cap=13, first=0):
        # terms: list of (group, flagfun) where flagfun(d, da, asked) -> 0/1
        self.terms, self.cap, self.first = terms, cap, first
        self.memo = {}
        self.nodes = [None]  # node 0 = empty branch, value 0
        self.compl = {}

    def completions(self, lrow, beta, others):
        key = (lrow, beta, others)
        if key in self.compl:
            return self.compl[key]
        rows = [lrow] + list(others)
        out = []
        for c in product(*(range(k, k + 4 - r + 1) for r, k in rows)):
            if sum(c) not in TS:
                continue
            m = 1
            for (r, k), x in zip(rows, c):
                m *= comb(4 - r, x - k)
            p = (beta, c[0] - beta) + tuple(sorted(c[1:]))
            out.append((sum(c), verdict(c), p, m))
        self.compl[key] = out
        return out

    def node(self, lrow, beta, others, q, rho, da):
        key = (lrow, beta, others, q, rho, da)
        if key in self.memo:
            return self.memo[key]
        d = (lrow[0] if lrow else 0) + sum(r for r, _ in others)
        acts, stop = [], None
        if lrow is not None:
            comp = [x for x in self.completions(lrow, beta, others)
                    if not q or (x[0] == q) == bool(rho)]
            if not comp:
                self.memo[key] = 0
                return 0
            if len({v for _, v, _, _ in comp}) == 1:
                asked = q != 0
                qq = q if asked else 8
                stop = {}
                for _, _, p, m in comp:
                    for g, ff in self.terms:
                        k = (g, p, qq, ff(d, da, asked))
                        stop[k] = stop.get(k, 0) + m
        if not q and d >= self.first:
            for qn in TS:
                a = self.node(lrow, beta, others, qn, 0, d)
                b = self.node(lrow, beta, others, qn, 1, d)
                if a is not None and b is not None:
                    acts.append((("ask", qn), a, b))
        if d < self.cap:
            if lrow is None:
                cand = [(None, (0, 0))]
            else:
                cand = [(None, lrow)] + [(i, o) for i, o in enumerate(others)]
            seen = set()
            for i, row in cand:
                if row[0] == 4:
                    continue
                if i is None:
                    rest = others
                else:
                    rest = tuple(sorted(others[:i] + others[i + 1:] + (lrow,)))
                if (i is None, row, rest) in seen:
                    continue
                seen.add((i is None, row, rest))
                ch = []
                for bit in (0, 1):
                    ch.append(self.node((row[0] + 1, row[1] + bit), bit, rest, q, rho, da))
                if ch[0] is not None and ch[1] is not None:
                    acts.append((("read", i is None, row), ch[0], ch[1]))
        if not acts and stop is None:
            self.memo[key] = None
            return None
        self.nodes.append((acts, stop))
        nid = len(self.nodes) - 1
        self.memo[key] = nid
        return nid

    def build(self):
        sys.setrecursionlimit(100000)
        self.root = self.node(None, None, ((0, 0),) * 3, 0, 0, -1)
        assert self.root is not None
        return self

    def maximum(self, cost):
        val = [0] * len(self.nodes)
        for i in range(1, len(self.nodes)):
            acts, stop = self.nodes[i]
            best = None
            if stop is not None:
                best = sum(cost[g][p, q, f] * m for (g, p, q, f), m in stop.items())
            for _, a, b in acts:
                v = val[a] + val[b]
                if best is None or v > best:
                    best = v
            val[i] = best
        return val[self.root]


def F_count(d, da, asked):
    return int(d == 13)


def F_request(d, da, asked):
    return int(asked and da >= 13)


def F_order(d, da, asked):
    return int(asked and da == d)


CASES = {
    "count": [("count", F_count)],
    "request": [("request", F_request)],
    "separate": [("length", F_count), ("order", F_order)],
    "length": [("length", F_count)],
    "order": [("order", F_order)],
}


def width(cost, groups):
    w = 0
    for y in BOARDS:
        ps = {profile(y, j) for j in range(16)}
        for g in groups:
            vals = [cost[g][p, q, f] for p in ps for q in TS for f in (0, 1)]
            w += max(vals) - min(vals)
    return w


def main(path):
    cost, rows = load_costs(path)
    profs = all_profiles()
    print("table rows", rows, "profiles", len(profs),
          "covered", all((p, q, f) in cost["count"] for p in profs for q in TS for f in (0, 1)))
    print("nonzero zero-sum violations over 16 addresses x 4 groups:", check_zero_sums(cost))
    results = {}
    for name, first, cap in (("count", 11, 13), ("count", 10, 13), ("request", 0, 13),
                             ("separate", 0, 13), ("separate", 0, 14),
                             ("length", 10, 13), ("order", 0, 13)):
        g = Game(CASES[name], cap=cap, first=first).build()
        m = g.maximum(cost)
        line = f"{name:9s} first {first:2d} cap {cap}: nodes {len(g.nodes)-1:6d} max {m}"
        if m < 0:
            groups = [gg for gg, _ in CASES[name]]
            w = width(cost, groups)
            bound = Fraction(-m, w)
            line += f"  W {w}  delta >= {bound} = {float(bound):.6g}"
        print(line, flush=True)
        results[name, first, cap] = m
    return results


if __name__ == "__main__":
    main(sys.argv[1])
