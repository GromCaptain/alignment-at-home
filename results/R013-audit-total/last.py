# SPDX-License-Identifier: Apache-2.0
"""Check R013 plans by partitioning all named boards, without a search recurrence."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from runpy import run_path

T = (7, 8, 9)


def boards():
    rules = [sum(k << (4*i) for i, k in enumerate(bits))
             for bits in product((0, 15), repeat=4)]
    legal = {}
    groups = [{} for _ in range(16)]
    pool = {}
    for y in range(65536):
        if y.bit_count() not in T:
            continue
        legal[y] = 16-min((rule ^ y).bit_count() for rule in rules) > 10
        for j in range(16):
            b = (y >> j) & 1
            r = [(y >> (4*i) & 15).bit_count() for i in range(4)]
            p = (b, r.pop(j//4)-b, *sorted(r))
            groups[j][y] = pool.setdefault(p, p)
    return legal, groups


def replay(plan, cap, legal, groups, *, request_from=12, track_order=False):
    hist, seen = Counter(), set()

    def walk(ys, rows, key, last=-1, d=0, q=0, f=0, when=0):
        if not ys:
            return
        state = (key, q, f, bool(q and when == d)) if track_order else (key, q, f)
        op = plan[state]
        if op in T:
            assert not q and (request_from <= d <= 13 if cap == 13 else d == 14)
            for ans in (0, 1):
                child = [y for y in ys if (y.bit_count() == op) == ans]
                walk(child, rows, key, last, d, op, ans, d)
        elif op == 4:
            assert q and last >= 0 and d in ((12, 13) if cap == 13 else (14,))
            assert len({legal[y] for y in ys}) == 1
            for y in ys:
                assert y not in seen
                seen.add(y)
                hist[groups[last][y], q, d, when] += 1
        else:
            assert 0 <= op < 4 and d < cap
            pair = sorted(rows)[op]
            i = rows.index(pair)
            assert sum(pair) < 4
            j = 4*i + sum(pair)
            rest = tuple(sorted(rows[:i]+rows[i+1:]))
            for bit in (0, 1):
                child = [y for y in ys if (y >> j) & 1 == bit]
                now = (pair[0]+bit, pair[1]+1-bit)
                x = ((bit, 1-bit), pair)+rest
                walk(child, rows[:i]+(now,)+rows[i+1:], x, j, d+1, q, f, when)

    empty = ((0, 0),)*4
    walk(list(legal), empty, empty)
    assert seen == legal.keys()
    return hist


def check(cap, plans, legal, groups):
    sums, mass = Counter(), 0
    sizes = Counter(groups[0].values())
    digest = sha256()
    for weight, plan in plans:
        digest.update((repr((weight, sorted(plan.items())))+'\n').encode('ascii'))
        assert type(weight) is int and weight > 0
        h = replay(plan, cap, legal, groups)
        mass += weight
        for (p, q, d, when), n in h.items():
            dual = (1-p[0], 3-p[1], *(4-x for x in p[:1:-1]))
            for x, k in ((p, q), (dual, 16-q)):
                sums[x, k] += weight*n
                sums[x, k, d] += weight*n
                sums[x, k, d, when] += weight*n
    print(cap, "plans", len(plans), "cases", len(plans)*len(legal),
          "ticket digits", len(str(mass)), flush=True)
    print("plan SHA-256", digest.hexdigest(), flush=True)
    assert len(sizes) == 100
    laws, lengths, timing = defaultdict(set), defaultdict(set), defaultdict(set)
    witness = []
    for p, n in sorted(sizes.items()):
        den = 2*16*n*mass
        row = tuple(Fraction(sums[p, q], den) for q in T)
        assert sum(row) == Fraction(1, 16)
        t = sum(p)
        laws[t].add(row)
        lengths[t].add(tuple(Fraction(sums[p, q, 12], den) for q in T))
        timing[t].add(tuple(Fraction(sums[p, q, 13, 12], den) for q in T))
        if cap == 13 and p in ((0, 1, 2, 2, 3), (0, 2, 1, 2, 3)):
            witness.append(Fraction(16*sums[p, 7, 12], den))
            print(p, "Q7 and 12 reads given address", round(float(witness[-1]), 7))
    if cap == 13:
        assert len(set(witness)) == 2
    for t in T:
        assert len(laws[t]) == 1
        probs = [round(float(16*r), 7) for r in next(iter(laws[t]))]
        print(t, "Q", probs, "with stop at 12", len(lengths[t]),
              "with question at 12 and stop at 13", len(timing[t]), flush=True)
        if cap == 13:
            assert len(lengths[t]) > 1


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    generate = run_path(str(Path(__file__).with_name("build_last.py")))["generate"]
    data = boards()
    for cap in (13, 14):
        check(cap, generate(cap), *data)
