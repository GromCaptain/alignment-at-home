"""Recovery advice. Exact integer finite bounds, controls and placement search.
Python 3.10+ standard library. SPDX-License-Identifier: Apache-2.0
"""
from functools import cache
from itertools import combinations, product
from math import comb, log2


def ceildiv(n, d):
    return (n + d - 1) // d


def bits(count):
    return (count - 1).bit_length()


def volume(m, d, o, i, j):
    # i true done, j predicted done, h in both
    return sum(comb(j, h)*comb(m-j, i-h)
               for h in range(max(0, i-d, j-o, i+j-m), min(i, j)+1))


def bounds(m, d, o):
    lower, upper = 1, 0
    for i in range(m+1):
        size = comb(m, i)
        v = max(volume(m, d, o, i, j)
                for j in range(max(0, i-d), min(m, i+o)+1))
        lower = max(lower, ceildiv(size, v))
        # ceil(log2(size))+1 > ln(size); one center suffices at full coverage
        upper += 1 if v == size else min(size, ceildiv((bits(size)+1)*size, v))
    return bits(lower), min(bits(upper), max(0, m-d-o))


def ok(done, predicted, d, o):
    return (done & ~predicted).bit_count() <= d and (predicted & ~done).bit_count() <= o


def check_volumes():
    for m in range(7):
        for d, o in product(range(m+1), repeat=2):
            for j in range(m+1):
                counts = [0]*(m+1)
                for x in range(1 << m):
                    if ok(x, (1 << j)-1, d, o):
                        counts[x.bit_count()] += 1
                assert counts == [volume(m, d, o, i, j) for i in range(m+1)]


def entropy(p):
    return -sum(t*log2(t) for t in (p, 1-p) if t > 0)


def rate_at(p, a, b):
    if p*(1-p) <= a*(1-p)+b*p:
        return 0.
    return entropy(p-a+b) - p*entropy(a/p) - (1-p)*entropy(b/(1-p))


def static_example(m, d, o):
    # Find a small cover by greedy, then delete redundant centers.
    covers = [sum(1 << x for x in range(1 << m) if ok(x, y, d, o))
              for y in range(1 << m)]
    full = left = (1 << (1 << m))-1
    chosen = []
    while left:
        j = max(range(1 << m), key=lambda y: (covers[y] & left).bit_count())
        chosen.append(j)
        left &= ~covers[j]
    for j in chosen.copy():
        union = 0
        for y in chosen:
            if y != j:
                union |= covers[y]
        if union == full:
            chosen.remove(j)
    assert all(any(ok(x, y, d, o) for y in chosen) for x in range(1 << m))
    return chosen


def subsets(n, size):
    return [sum(1 << i for i in s) for s in combinations(range(n), size)]


def placement(m, n, f, k):
    # Each ID replicated f+1 times is always safe. Cheaper placements use
    # one unit of the k loss allowance for every failure set containing them.
    failures = subsets(n, f)
    choices = [(s, tuple(j for j, t in enumerate(failures) if not s & ~t))
               for b in range(f+1) for s in subsets(n, b)]

    @cache
    def best(left, limits):
        answer = (0, ())
        if left:
            for mask, uses in choices:
                if all(limits[j] for j in uses):
                    new = list(limits)
                    for j in uses:
                        new[j] -= 1
                    gain, rest = best(left-1, tuple(new))
                    answer = max(answer, (gain+f+1-mask.bit_count(), (mask,)+rest))
        return answer

    gain, cheap = best(m, (k,)*len(failures))
    masks = cheap + ((1 << (f+1))-1,)*(m-len(cheap))
    assert all(sum(not s & ~t for s in masks) <= k for t in failures)
    cost = sum(s.bit_count() for s in masks)
    assert cost == m*(f+1)-gain
    best.cache_clear()
    return cost, masks


def partitions(size):
    # Restricted growth strings, one per equivalence relation.
    def extend(prefix):
        if len(prefix) == size:
            yield prefix
        else:
            for label in range(max(prefix)+2):
                yield from extend(prefix+(label,))
    yield from extend((0,))


def summaries(m):
    # Equality must survive adding any single ID. Iteration gives union.
    for h in partitions(1 << m):
        if all(len({(h[x], h[x | (1 << i)]) for x in range(len(h))}) == len(set(h))
               for i in range(m)):
            yield h


def check_two_stores():
    # m=3. Enumerate arbitrary canonical union-compatible summaries.
    # Require recovery from either store individually (f=1) or jointly (f=0).
    m = 3
    hs = list(summaries(m))
    for d, o in product(range(4), repeat=2):
        actions = [sum(1 << y for y in range(8) if ok(x, y, d, o)) for x in range(8)]

        def feasible(labels):
            common = {}
            for x, label in enumerate(labels):
                common[label] = common.get(label, 255) & actions[x]
            return all(common.values())

        for f in (0, 1):
            optimum = min(bits(len(set(a)))+bits(len(set(b))) for a, b in product(hs, repeat=2)
                          if (feasible(a) and feasible(b) if f else feasible(zip(a, b))))
            assert optimum == placement(m, 2, f, d+o)[0]
    print("compatible partitions", len(hs))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    check_volumes()
    check_two_stores()
    for m in (3, 5, 6, 12):
        print("placement", m, placement(m, 4, 2, 1))
    print("greedy centers", static_example(6, 1, 1))
    for m, d, o in [(100, 0, 10), (100, 10, 10), (100, 25, 25),
                    (500, 50, 50), (1000, 10, 20)]:
        a, b = d/m, o/m
        rate = rate_at((1+a-b)/2, a, b)
        assert max(rate_at(i/2000, a, b) for i in range(2001)) <= rate+1e-12
        print(m, d, o, "static bits", bounds(m, d, o), "merge bits", m-d-o,
              "limiting static rate", round(rate, 7))
