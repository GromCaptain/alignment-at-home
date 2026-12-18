# SPDX-License-Identifier: Apache-2.0
"""R013. Lower bounds for public flags at a cap of 13."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product
from math import comb, prod
from pathlib import Path
from runpy import run_path

population = run_path(str(Path(__file__).with_name("last_timing.py")))["population"]
T = (7, 8, 9)
EMPTY = ((0, 0),)*4
# Eight triples, in Q order. Each pair gives a flag's true then false costs.
# The separate-observers test uses the sum of the last two pairs.
TABLE = Path(__file__).with_name("count_costs.txt")


def charges():
    cost = {}
    for line in TABLE.read_text(encoding="ascii").splitlines():
        p, *values = line.split()
        x = tuple(map(int, p))
        dual = (1-x[0], 3-x[1], *(4-n for n in x[:1:-1]))
        keys = product(("count", "request", "length", "order"), (1, 0), T)
        for (case, flag, q), v in zip(keys, values, strict=True):
            cost[case, flag, x, q] = cost[case, flag, dual, 16-q] = int(v)
    # Address 0 suffices by symmetry. Enumerate named boards for this check.
    size = Counter()
    for y in range(65536):
        if y.bit_count() in T:
            b = y & 1
            rest = sorted((y >> shift & 15).bit_count() for shift in (4, 8, 12))
            size[b, (y & 15).bit_count()-b, *rest] += 1
    assert size == population(None, EMPTY)
    for case, flag, t, q in product(("count", "request", "length", "order"), (0, 1), T, T):
        assert sum(cost[case, flag, x, q]*n for x, n in size.items() if sum(x) == t) == 0
    return cost


def maximum(cost, case, first):
    def join(a, b):
        return None if a is None or b is None else a+b

    def choose(opts):
        return max((v for v in opts if v is not None), default=None)

    @cache
    def read(rows, q, f, mark):
        opts = []
        for i, (r, k) in enumerate(rows):
            if r < 4 and (not i or (r, k) != rows[i-1]):
                rest = rows[:i]+rows[i+1:]
                next_mark = mark and case == "request"
                opts.append(join(*(visit((r, k, bit), rest, q, f, next_mark)
                                   for bit in (0, 1))))
        return choose(opts)

    @cache
    def visit(last, rest, q, f, mark):
        rows = rest
        if last is not None:
            r, k, bit = last
            rows = tuple(sorted(rest+((r+1, k+bit),)))
        d = sum(n for n, _ in rows)
        opts = []
        if not q and d >= first:
            new_mark = (case == "request" and d == 13) or case == "separate"
            for t in T:
                opts.append(join(*(visit(last, rest, t, ans, new_mark) for ans in (0, 1))))
        if last is not None:
            h = population(last, rest)
            allowed = [p for p in h if not q or (sum(p) == q) == f]
            if not allowed:
                return 0
            verdicts = {abs(p[0]+p[1]-2)+sum(abs(a-2) for a in p[2:]) > 2
                        for p in allowed}
            if len(verdicts) == 1:
                # Silent stops get Q=8 and both question-related flags false.
                if case == "separate":
                    terms = (("length", d == 13), ("order", mark))
                else:
                    terms = ((case, d == 13 if case == "count" else mark),)
                opts.append(sum(cost[key, flag, p, q or 8]*h[p]
                                for key, flag in terms for p in allowed))
        if d < 13:
            opts.append(read(rows, q, f, mark))
        return choose(opts)

    value = visit(None, EMPTY, 0, 0, False)
    visit.cache_clear()
    read.cache_clear()
    return value


def diameter_bound(cost, case, maximum_charge):
    # For each possible board and view, find the range over its observations.
    views = ("length", "order") if case == "separate" else (case,)
    width = 0
    for counts in product(range(5), repeat=4):
        if sum(counts) not in T:
            continue
        profiles = set()
        for i, n in enumerate(counts):
            rest = sorted(counts[:i]+counts[i+1:])
            for b in (0, 1):
                if 0 <= n-b <= 3:
                    profiles.add((b, n-b, *rest))
        multiplicity = prod(comb(4, n) for n in counts)
        for key in views:
            values = [cost[key, flag, p, q] for p in profiles for flag, q in product((0, 1), T)]
            width += multiplicity*(max(values)-min(values))
    return Fraction(-maximum_charge, width)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    cost = charges()
    for case, first in (("count", 11), ("count", 10), ("request", 0), ("separate", 0)):
        v = maximum(cost, case, first)
        print(case, "first", first, "maximum", v, flush=True)
        assert (v < 0) == (first != 10)
        if v < 0:
            print("TV diameter at least", diameter_bound(cost, case, v), flush=True)
