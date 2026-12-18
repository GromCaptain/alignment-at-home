# SPDX-License-Identifier: Apache-2.0
"""R014 r1. What if the two notices give different keep counts by route?"""

from itertools import combinations_with_replacement, product
from math import ceil, log


def audit():
    # Scoring one person. Missing answers receive both charges.
    for s, k, g, ms, mk in product((0, 1), repeat=5):
        harm = (ms or (s and not g)) + (mk or (k and g))
        regret = (ms or s != g) + (mk or k == g)
        assert s*k <= harm and (s == k) <= regret

    # Two equal groups, switch exactly in group 1. Vary only the keepers.
    for k0, k1 in ((5, 2), (3, 0), (0, 0), (5, 0)):
        print("keeps, harm, regret per ten", k0, k1, k1, 5-k0+k1)

    # Coded rows. Each row has a known size, switch count and keep count.
    sizes = (420, 170, 170, 240)
    a = (330, 155, 0, 5)
    b = (305, 5, 150, 0)
    for t in range(99):
        summed = [0, 0]
        for switches, keeps, chosen in (
                (a, (42, 108, 20, 170), {0, 1}),
                (b, (42, 108-t, 20+t, 170), {0, 2})):
            losses = []
            for flags in product((0, 1), repeat=4):
                advice = sum(s for s, g in zip(switches, flags) if not g)
                protect = sum(k for k, g in zip(keeps, flags) if g)
                h = advice + protect
                e = h + sum(n-(s if g else k) for n, s, k, g
                            in zip(sizes, switches, keeps, flags))
                losses.append((h, e))
                if {i for i in range(4) if flags[i]} == chosen:
                    selected = h, e
            assert selected == tuple(map(min, zip(*losses)))
            assert selected == (sum(map(min, switches, keeps)),
                                1000-sum(abs(s-k) for s, k in zip(switches, keeps)))
            summed = [x+y for x, y in zip(summed, selected)]
        assert summed == [222+t, 814+2*t]
    sizes_needed = [ceil(log(40)/(2*gap**2)) for gap in (.014, .023)]
    print("audit truth table, group tests, sizes", 32, 99*2*16, sizes_needed)
    assert sizes_needed == [9411, 3487]


def profile(m, b, a, group):
    """Minimum and maximum group counts, first and last maximum, height."""
    rows = range(len(m))
    size = tuple(map(sum, m))
    n = sum(b)

    def cost(switch):
        # Exhaust cuts on the column side this time.
        return min(sum(b[j] for j, take in enumerate(bits) if take)
                   + sum(min(switch[i], sum(x for x, take in zip(row, bits)
                                             if not take))
                         for i, row in enumerate(m))
                   for bits in product((False, True), repeat=len(b)))

    top = cost(a)

    def greatest(g):
        # Enable only G switches, then all switches, then all G slots.
        inside = cost([a[i] if i in g else 0 for i in rows])
        extra = cost([size[i] if i in g else a[i] for i in rows]) - top
        return inside + extra

    def limit(g):
        return sum(min(k, sum(m[i][j] for i in g)) for j, k in enumerate(b))

    outside = set(rows) - group
    return n-limit(outside), n-greatest(outside), greatest(group), limit(group), top


def frontier(left, right, t, x=1, y=1):
    """Max x*h_left + y*h_right under r_left - r_right <= t."""
    low, first, _, _, h = left
    _, _, last, high, k = right
    if low - high > t:
        return None
    d = max(0, first - last - t)
    # Down on left or up on right. Pay for the cheaper lost unit first.
    move_left = min(d, first - low) if x <= y else max(0, d - (high - last))
    return x * (h - move_left) + y * (k - (d - move_left))


def study():
    m = ((390, 20, 10), (10, 150, 10), (10, 140, 20), (10, 30, 200))
    a, b = (330, 155, 0, 5), (305, 5, 150, 0)
    base = (12, 118, 210)
    for shift in (0, 23, 24, 28, 29):
        moved = (12+shift, 118-shift, 210)
        pa = profile(m, base, a, {1})
        pb = profile(m, moved, b, {1})
        qa = profile(m, base, a, {2})
        qb = profile(m, moved, b, {2})
        first = frontier(pa, pb, 0)
        second = frontier(qb, qa, 0)
        print("route shift, summed loss under row 1 or row 2 test", shift, first, second)
        if shift == 24:
            print("A1 B1 A2 B2", pa, pb, qa, qb)
        assert first == 222 and second == 222 + shift
        for t in range(99):
            assert frontier(qb, qa, t) == min(qa[-1]+qb[-1], 222 + shift + t)
            assert frontier(pa, pb, t) == min(pa[-1]+pb[-1], 222 + t)


def direct(word, nr, nc, group):
    """Label people. Keep all attainable group counts and best observed hits."""
    rows = [sum(1 << i for i, w in enumerate(word) if w//nc == u) for u in range(nr)]
    cols = [sum(1 << i for i, w in enumerate(word) if w%nc == v) for v in range(nc)]
    inside = sum(rows[u] for u in group)
    masks = range(1 << len(word))
    buckets = {}
    for k, s in product(masks, repeat=2):
        keep = tuple((k & c).bit_count() for c in cols)
        switch = tuple((s & r).bit_count() for r in rows)
        curve = buckets.setdefault((keep, switch), {})
        z = (k & inside).bit_count()
        curve[z] = max(curve.get(z, -1), (k & s).bit_count())
    return buckets


def check(n, nr, nc):
    counts = groups = comparisons = infeasible = 0
    for word in combinations_with_replacement(range(nr*nc), n):
        m = [[word.count(i*nc+j) for j in range(nc)] for i in range(nr)]
        for flags in product((0, 1), repeat=nr):
            g = {i for i in range(nr) if flags[i]}
            tests = []
            for (keep, switch), curve in direct(word, nr, nc, g).items():
                desc = profile(m, keep, switch, g)
                lo, a, b, hi, h = desc
                assert lo <= a <= b <= hi
                assert curve == {z: h - max(a-z, z-b, 0) for z in range(lo, hi+1)}
                counts += 1
                tests.append((desc, curve))
            for (p, one), (q, two) in product(tests, repeat=2):
                groups += 1
                for x, y in ((1, 1), (1, 3), (3, 1)):
                    got = [-1] * (2*n+1)
                    for i, l in one.items():
                        for j, r in two.items():
                            got[n+i-j] = max(got[n+i-j], x*l + y*r)
                    best = -1
                    for t in range(-n, n+1):
                        best = max(best, got[t+n])
                        bound = frontier(p, q, t, x, y)
                        assert bound == (None if best < 0 else best), (m, g, p, q, t, x, y)
                        comparisons += 1
                        infeasible += best < 0
    print("n rows cols profiles pairs checks infeasible", n, nr, nc,
          counts, groups, comparisons, infeasible)
    return counts, groups, comparisons, infeasible


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    audit()
    study()
    stats = [check(n, 2, 2) for n in range(1, 5)] + [check(3, 3, 2)]
    print("totals", *(sum(x) for x in zip(*stats)))
