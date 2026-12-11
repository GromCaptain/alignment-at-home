# SPDX-License-Identifier: Apache-2.0
"""Reproduce the six-period pre-booking example using only synthetic inputs."""
from heapq import heappop, heappush
from itertools import combinations, product


def largest_loss(ceilings, windows):
    """Return a sharp total and one attaining allocation for integer upper limits.

    ceilings[t] is the maximum in period t, or None if no limit is known.
    A window (a, b, limit) constrains periods a through b-1.
    """
    size = len(ceilings)
    graph = [[] for _ in range(size + 1)]
    for stop, limit in enumerate(ceilings, start=1):
        graph[stop].append((stop - 1, 0))
        if limit is not None:
            if type(limit) is not int or limit < 0:
                raise ValueError("period limits must be nonnegative integers")
            graph[stop - 1].append((stop, limit))
    for start, stop, limit in windows:
        if not (0 <= start < stop <= size and type(limit) is int and limit >= 0):
            raise ValueError("invalid interval")
        graph[start].append((stop, limit))

    distance = [None] * (size + 1)
    distance[0] = 0
    queue = [(0, 0)]
    while queue:
        cost, start = heappop(queue)
        if cost != distance[start]:
            continue
        for stop, weight in graph[start]:
            candidate = cost + weight
            if distance[stop] is None or candidate < distance[stop]:
                distance[stop] = candidate
                heappush(queue, (candidate, stop))
    if distance[-1] is None:
        return None, None
    allocation = tuple(b - a for a, b in zip(distance, distance[1:]))
    return distance[-1], allocation


def brute_profiles(ceilings, windows):
    """Enumerate physical allocations directly, grouping by violated declarations."""
    best = [0] * (len(windows) + 1)
    for counts in product(*(range(limit + 1) for limit in ceilings)):
        violated = sum(sum(counts[a:b]) > cap for a, b, cap in windows)
        best[violated] = max(best[violated], sum(counts))
    return tuple(max(best[:budget + 1]) for budget in range(len(best)))


def checked_profiles(ceilings, windows):
    best = [0] * (len(windows) + 1)
    for budget in range(len(windows) + 1):
        for waived in combinations(range(len(windows)), budget):
            valid = [item for i, item in enumerate(windows) if i not in waived]
            total, counts = largest_loss(ceilings, valid)
            assert sum(counts) == total
            assert all(0 <= n <= cap for n, cap in zip(counts, ceilings))
            assert all(sum(counts[a:b]) <= cap for a, b, cap in valid)
            best[budget] = max(best[budget], total)
    assert tuple(best) == brute_profiles(ceilings, windows)
    return best


def main():
    windows = [(0, 3, 7), (2, 6, 11), (1, 5, 8)]
    frontier = []
    for size in range(7):
        schedules = []
        for guarded in combinations(range(6), size):
            ceilings = tuple(0 if period in guarded else 5 for period in range(6))
            best = checked_profiles(ceilings, windows)
            schedules.append(best)
            if size <= 1:
                print("fallback period", guarded[0] + 1 if guarded else 0,
                      "max losses with 0..3 invalid limits", *best)
        frontier.append(tuple(min(values) for values in zip(*schedules)))
    print("minimum possible losses in the worst case by number of fallback periods")
    for size, limits in enumerate(frontier):
        print(size, *limits)
    for errors in range(4):
        fewest = []
        for displaced in range(4):
            feasible = [k for k, row in enumerate(frontier)
                        if row[errors] + k * displaced <= 16]
            fewest.append(min(feasible, default=None))
        print("invalid limits", errors, "minimum periods for 0..3 new losses each", fewest)

    # Exhaust every assignment of three small interval limits and every
    # per-period limit on this grid, including zero and redundant constraints.
    grid = 0
    for ceilings in product(range(3), repeat=3):
        for limits in product(range(4), repeat=3):
            small = list(zip((0, 1, 0), (2, 3, 3), limits))
            checked_profiles(ceilings, small)
            grid += 1
    assert largest_loss((None, None), [(0, 2, 6)])[0] == 6
    assert largest_loss((None, None), [(0, 1, 6)]) == (None, None)
    assert largest_loss((None, 0, None), [(0, 2, 3), (1, 3, 4)])[0] == 7
    print("verified", grid, "small frames and all 64 six-period schedules")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main()
