# SPDX-License-Identifier: Apache-2.0
"""R015 r1. Exhaustive synthetic schedules. Standard library, no file inputs."""
from collections import Counter
from itertools import product

# Each of 40 equally weighted cases runs twice, once per assignment.
# X, Y denote demand from A, B. E is the first window AFTER review.
E, L = 1, 2
CELLS = [(1, 1), (1, 0), (0, 1), (0, 0)]
SIZE = (10, 6, 6, 18)
HALF = (5, 3, 3, 9)


def schedule(early):
    """Align the first k names in each block to achieve minimum changes."""
    return [(x, y, E if i < k else L)
            for (x, y), size, k in zip(CELLS, SIZE, early)
            for i in range(size)]


def miss(x, y, a, b, *, late_notice=False, capacity=1, until=3):
    """Process rescue requests at their last effective window, then commit."""
    for window in range(until + 1):
        need_a = x and a == window
        need_b = y and b == window
        if need_a and late_notice:
            return True
        if int(need_a) + int(need_b) > capacity:
            return True
    return False


def losses(early, late, **options):
    return sum(miss(x, y, a, b, **options)
               for a, plan in [(E, early), (L, late)]
               for x, y, b in schedule(plan))


def margins(early, late):
    rows = [(a, x, y, b) for a, plan in [(E, early), (L, late)]
            for x, y, b in schedule(plan)]
    return [Counter(row[:j] + row[j + 1:] for row in rows) for j in range(4)]


def movements(early, late):
    return sum(left != right for left, right in zip(schedule(early), schedule(late)))


def candidates():
    # Exhaust counts of early B windows, without solving for the hidden cell.
    return [v for v in product(*(range(n + 1) for n in SIZE)) if sum(v) == 20]


def matches(v):
    return v[0] + v[1] == v[0] + v[2] == 8


def exact():
    target = margins(HALF, HALF)
    arms = [v for v in candidates() if matches(v)]
    assert len(arms) == 7
    pairs = [(e, l) for e, l in product(arms, repeat=2) if margins(e, l) == target]
    assert len(pairs) == 7
    results = []
    for e, l in pairs:
        m = movements(e, l)
        total = losses(e, l)
        assert losses(e, l, until=99) == total
        assert losses(e, l, capacity=2) == 0
        assert losses(e, l, until=1) == e[0]
        assert losses(e, e) == 10
        assert sum(miss(x, y, E, b) for x, y, b in schedule(e)) == e[0]
        results.append((e[0], l[0], total, m))
    print("B early with both needs (A early, A late), misses /80, min changes /40")
    for result in sorted(results):
        print(*result)
    assert sorted(results) == [(t, 10-t, 2*t, 8*abs(t-5)) for t in range(2, 9)]


def coarsen():
    # Keep pooled XYD and per-arm XY and D. Widen XD and YD by one
    # either side of eight in each arm. Find the first tie and strict loss.
    arms = [v for v in candidates()
            if 7 <= v[0]+v[1] <= 9 and 7 <= v[0]+v[2] <= 9]
    pairs = [(e, l) for e, l in product(arms, repeat=2)
             if tuple(a+b for a, b in zip(e, l)) == SIZE]
    frontier = {}
    for e, l in pairs:
        r = losses(e, l)
        frontier[r] = min(frontier.get(r, 41), movements(e, l))
    print("wider reports:", len(pairs), "tables, misses -> min changes", sorted(frontier.items()))
    assert frontier[12] == 4 and min(v for r, v in frontier.items() if r > 12) == 8


def controls():
    cases = schedule(HALF)
    base = sum(miss(x, y, 0, L, late_notice=i < 6)
               for i, (x, y, _) in enumerate(cases))
    assert base == 6
    stagger = sum(miss(x, y, E, L) for x, y, _ in cases)
    same = sum(miss(x, y, E, E) for x, y, _ in cases)
    assert (stagger, same) == (0, 10)
    # Identical demand bits, no extra independent randomness.
    assert sum(miss(x, x, E, E) for x, _, _ in cases) == 16
    assert sum(miss(x, x, E, L) for x, _, _ in cases) == 0
    # Keeping the old notice defect after a pure delay preserves all six.
    assert sum(miss(x, y, E, L, late_notice=i < 6)
               for i, (x, y, _) in enumerate(cases)) == base
    print("immediate, staggered, same window /40:", base, stagger, same)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks execute.")
    controls()
    exact()
    coarsen()
