"""Exact recovery with trusted group totals and individual historical reads.

Run with python -I evidence.py (Python 3.10+ standard library).
SPDX-License-Identifier: Apache-2.0
"""
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement, product
from math import comb, prod


def worlds(groups):
    """Each pair counts already done and still missing IDs in one group."""
    return prod(comb(a + b, a) for a, b in groups)


def splits(caps, total):
    """Bounded compositions in increasing lexicographic order."""
    if not caps:
        if total == 0:
            yield ()
        return
    for r in range(max(0, total - sum(caps[1:])), min(total, caps[0]) + 1):
        for tail in splits(caps[1:], total - r):
            yield (r,) + tail


def multiplicities(a, b, r):
    """Counts of possible histories by duplicates for a particular r-set."""
    n = a + b
    return [(x, comb(r, x) * comb(n-r, a-x))
            for x in range(max(0, r-b), min(r, a)+1)]


@cache
def terminal(groups, d, q, hard):
    """Optimal success count and replay sizes with no more reads."""
    caps = tuple(a + b for a, b in groups)
    missing = sum(b for a, b in groups)
    target = min(sum(caps), max(0, missing + d - q))
    totals = range(target+1) if hard else (target,)
    best = (-1, None)
    candidates = (sizes for r in totals for sizes in splits(caps, r))
    for sizes in candidates:
        r = sum(sizes)
        if hard and sum(min(a, size) for (a, b), size in zip(groups, sizes, strict=True)) > d:
            continue
        limit = min(d, q + r - missing)
        dist = {0: 1}
        for (a, b), size in zip(groups, sizes, strict=True):
            new = {}
            for x, count in multiplicities(a, b, size):
                for y, ways in dist.items():
                    if x + y <= limit:
                        new[x+y] = new.get(x+y, 0) + count * ways
            dist = new
        count = sum(dist.values())
        if count > best[0]:
            best = count, sizes
    return best


def answers(groups, i):
    """After one status read, remove that ID and handle it exactly."""
    a, b = groups[i]
    for pair in ((a-1, b), (a, b-1)):
        if min(pair) >= 0:
            yield groups[:i] + (pair,) + groups[i+1:]


@cache
def adaptive(groups, d, q, t, hard):
    """Success count and next group (None means finish)."""
    best = terminal(groups, d, q, hard)[0], None
    if t and best[0] < worlds(groups):
        for i, (a, b) in enumerate(groups):
            if a and b:
                count = sum(adaptive(g, d, q, t-1, hard)[0] for g in answers(groups, i))
                if count > best[0]:
                    best = count, i
    return best


@cache
def scheduled(groups, d, q, reads, hard):
    """Use exactly these read counts. Their order has no effect."""
    for i, t in enumerate(reads):
        if t:
            left = reads[:i] + (t-1,) + reads[i+1:]
            return sum(scheduled(g, d, q, left, hard) for g in answers(groups, i))
    return terminal(groups, d, q, hard)[0]


def fixed(groups, d, q, t, hard):
    caps = tuple(a + b for a, b in groups)
    return max((scheduled(groups, d, q, reads, hard), reads)
               for reads in splits(caps, min(t, sum(caps))))


def resolved(a, b, j):
    """Numerator of Pr(all identities known after j reads) in a random order."""
    n = a + b
    return comb(n, a) if j >= n else comb(j, a) + comb(j, b)


def exact_service(groups, budget):
    """Hard zero duplicates, target zero omissions. All budgets through budget.

    adaptive_cdf[t] counts combinations of group orders (color strings) whose
    resolution costs sum to at most t. fixed_best[t] uses a predetermined split.
    """
    adaptive_cdf = fixed_best = [1] * (budget+1)
    for a, b in groups:
        cdf = [resolved(a, b, j) for j in range(min(budget, max(a+b-1, 0))+1)]
        mass = [x-y for x, y in zip(cdf, [0] + cdf)]
        adaptive_cdf = [sum(adaptive_cdf[t-j] * mass[j] for j in range(min(t+1, len(cdf))))
                        for t in range(budget+1)]
        fixed_best = [max(fixed_best[t-j] * cdf[j] for j in range(min(t+1, len(cdf))))
                      for t in range(budget+1)]
    return adaptive_cdf, fixed_best


def labelled(groups, d, q, hard):
    """Small oracle. Ignore compression and enumerate labelled histories, replay
    masks, fixed read masks and all possible next membership queries.
    """
    masks, offset = [], 0
    for a, b in groups:
        masks.append(((1 << (a+b))-1) << offset)
        offset += a+b
    full = (1 << offset)-1
    events = tuple(x for x in range(full+1)
                   if all((x & m).bit_count() == a
                          for m, (a, b) in zip(masks, groups, strict=True)))
    assert len(events) == worlds(groups)

    @cache
    def finish(states):
        best = 0
        for r in range(full+1):
            if hard and any((r & x).bit_count() > d for x in states):
                continue
            best = max(best, sum((r & x).bit_count() <= d and
                                 (full ^ (r | x)).bit_count() <= q for x in states))
        return best

    def children(states, query):
        bins = {}
        for x in states:
            bins.setdefault(x & query, []).append(x)
        return [tuple(part) for part in bins.values()]

    @cache
    def solve(states, t):
        best = finish(states)
        if t:
            for i in range(offset):
                parts = children(states, 1 << i)
                if len(parts) == 2:
                    best = max(best, sum(solve(p, t-1) for p in parts))
        return best

    for t in range(offset+1):
        predetermined = max(sum(finish(p) for p in children(events, query))
                            for query in range(full+1) if query.bit_count() == t)
        yield solve(events, t), predetermined


def checks():
    cases = 0
    kinds = [(a, n-a) for n in range(1, 6) for a in range(n+1)]
    for count in (1, 2, 3):
        for groups in combinations_with_replacement(kinds, count):
            n = sum(a+b for a, b in groups)
            if n > 5:
                continue
            ac, fc = exact_service(groups, n)
            for d, q, hard in product(range(2), range(2), (False, True)):
                for t, pair in enumerate(labelled(groups, d, q, hard)):
                    x = adaptive(groups, d, q, t, hard)[0]
                    y = fixed(groups, d, q, t, hard)[0]
                    assert pair == (x, y), (groups, d, q, hard, t)
                    if d == q == 0 and hard:
                        assert pair == (ac[t], fc[t])
                    cases += 1
    print("labelled comparisons", cases)


def examples():
    groups = ((2, 1),) * 100
    den = worlds(groups)
    ac, fc = exact_service(groups, 200)
    assert ac[180] == sum(comb(100, i) * 2**(100-i) for i in range(20, 101))
    assert fc[180] == 3**80
    omissions = sum((20-i) * comb(100, i) * 2**(100-i) for i in range(20))
    print("two batches, worst expected omissions for this policy", format(omissions/den, ".12g"))
    for name, row in (("adaptive", ac), ("fixed", fc)):
        need = next(t for t, x in enumerate(row) if 100*x >= 99*den)
        print(name, "180 reads", format(row[180]/den, ".12g"), "99% needs", need)
    den = comb(300, 100)
    need = next(t for t in range(301) if 100*resolved(200, 100, t) >= 99*den)
    print("single total 180 reads", format(resolved(200, 100, 180)/den, ".12g"),
          "99% needs", need)
    groups = ((3, 2),) * 2
    print("two groups of five, d=0 q=1. Columns are adaptive, fixed")
    for t in range(9):
        row = []
        for hard in (False, True):
            x = adaptive(groups, 0, 1, t, hard)[0]
            y = fixed(groups, 0, 1, t, hard)[0]
            row.append((str(Fraction(x, worlds(groups))), str(Fraction(y, worlds(groups)))))
        print(t, "joint", *row[0], "hard", *row[1])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    checks()
    examples()
