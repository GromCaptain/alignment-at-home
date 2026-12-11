# SPDX-License-Identifier: Apache-2.0
"""Lost proxy state. Compare extremal windows with all cancellations."""
from itertools import product
from fractions import Fraction as Q
from pathlib import Path
import runpy


def violation(plan, first, d):
    return any(a in first and b != a and 0 <= s-f < d
               for _, f, a, _ in plan for s, _, b, _ in plan)


def windows(plan, first, d, j, g, cancel=True):
    """Return None if receipt can fail, else maximum late count.
    Evaluate only change points of integer interval indicators.
    """
    if violation(plan, first, d):
        return None
    points = {0}
    for s, f, _, _ in plan:
        points.update(x for x in (s, f, f+g, s-j, s-d-j) if x >= 0)
    worst = 0
    for v, a in product(points, first):
        t = max(0, v-g)
        hit = any(s <= v < f and b == a for s, f, b, _ in plan)
        if cancel or not hit:
            # First succeeds. Drop a covering job there if necessary.
            now = sum(w for s, f, b, w in plan if f > t and
                      ((b == a and f <= v) or (b != a and s <= v+j)))
            worst = max(worst, now)
        if hit:
            # Retry succeeds. Separation excludes opposite occupations
            # through retry, except those already finished by v.
            retry = sum(w for s, f, b, w in plan if f > t and
                        ((b != a and f <= v) or (b == a and s <= v+d+j)))
            worst = max(worst, retry)
    return worst


def brute(plan, first, d, j, g):
    worst = 0
    for bits in product(range(2), repeat=len(plan)):
        kept = [x for x, bit in zip(plan, bits) if bit]
        at = {t: a for s, f, a, _ in kept for t in range(s, f)}
        for t, delay, a in product(range(max(at, default=-1)+1), range(g+1), first):
            v = t+delay
            for h in range(1, d+1):
                u, box = (v+h, 1-a) if at.get(v) == a else (v, a)
                if at.get(u) == box:
                    return None
                worst = max(worst, sum(w for s, f, b, w in kept if f > t and
                                       (s <= u or (b != box and s <= u+j))))
    return worst


def gap(a, b, first, d, j, g):
    assert g >= 1
    return max(g, g+j if 1-b in first else 0,
               (d+j if a == b else d) if a in first else 0)


def pairs(plan, first, d, j, g):
    return all(s-f >= gap(a, b, first, d, j, g) for _, f, a, _ in plan
               for s, _, b, _ in plan if f <= s)


def rate(first, d, j, g, s):
    """Minimum ticks per job. Return number of R jobs per L, None for all R."""
    a, c, e, b = [s+gap(x, y, first, d, j, g) for x, y in product(range(2), repeat=2)]
    assert c+e >= b
    r = max(1, 1+(a-c-e)//b)
    options = [(Q(b), None), (Q(a), 0)]
    options += [(Q(max(a, c+e+(i-1)*b), i+1), i) for i in {1, r, r+1}]
    return min(options, key=lambda x: x[0])


def periodic(word, first, d, j, g, s):
    # Independent finite test for words with a given cyclic lane order.
    # Enumerate feasible integer spacings up to beating the incumbent.
    target, _ = rate(first, d, j, g, s)
    n = len(word)
    minimum = [s+gap(word[i], word[(i+1) % n], first, d, j, g) for i in range(n)]
    def distribute(i, left, distances):
        if i == n:
            for a in range(n):
                total = 0
                for off in range(1, n+1):
                    total += distances[(a+off-1) % n]
                    if total < s+gap(word[a], word[(a+off) % n], first, d, j, g):
                        return
            assert Q(sum(distances), n) >= target
            return
        for extra in range(left+1):
            distribute(i+1, left-extra, distances+[minimum[i]+extra])
    distribute(0, (n*target).__ceil__()-1-sum(minimum), [])


def main():
    m = runpy.run_path(str(Path(__file__).with_name("memory.py")))
    n = 0
    for p in m["plans"](0, 3):
        for args in product([(0,), (0, 1)], (1, 2), (0, 2), (0, 1, 2)):
            w = windows(p, *args)
            assert w == brute(p, *args)
            if args[-1] and all(x[3] for x in p):
                assert pairs(p, *args) == (w is not None and w <= 1)
            n += 1
    print(n, "window comparisons")
    example = [(0, 1, 1, 1), (1, 2, 1, 1), (2, 4, 0, 1),
               (5, 6, 1, 1), (6, 7, 1, 1)]
    assert [windows(example, (0,), 1, 4, 2, x) for x in (False, True)] == [3, 4]
    print("deletion reversal 3 to 4")
    count = 0
    for args in product([(0,), (0, 1)], (1, 3, 5), (0, 2, 5), (1, 2, 4), (1, 2)):
        for length in range(1, 6):
            for word in product(range(2), repeat=length):
                periodic(word, *args)
                count += 1
    print(count, "periodic orders checked for strict improvement")
    for g in (1, 2, 4, 8):
        for first in [(0,), (0, 1)]:
            print("G", g, "first", first, "ticks per job and R count", rate(first, 8, 8, g, 1))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
