# SPDX-License-Identifier: Apache-2.0
"""R013 r1. Minimize worst-case label reads, choosing when and what to ask."""

from functools import cache
from itertools import combinations, product

TOTALS = (7, 8, 9)
START = ((0, 0),) * 4  # (observed zeros, observed ones) per row


@cache
def verdicts(state):
    possible = set()
    for counts in product(*(range(ones, 5 - zeros) for zeros, ones in state)):
        total = sum(counts)
        if total in TOTALS:
            possible.add((total, sum(abs(k - 2) for k in counts) > 2))
    return possible


@cache
def moves(state):
    """One pair of successors per distinct kind of unread record."""
    choices = []
    for i, (z, o) in enumerate(state):
        if z + o == 4 or (i and state[i] == state[i - 1]):
            continue
        rest = state[:i] + state[i + 1:]
        choices.append(tuple(tuple(sorted(rest + (new,)))
                             for new in ((z + 1, o), (z, o + 1))))
    return choices


@cache
def depth(state, totals, menu=(), deadline=0):
    """Additional reads. Infeasible branches cost zero and cannot raise a max."""
    if len({v for t, v in verdicts(state) if t in totals}) < 2:
        return 0
    best = 1 + min(max(depth(child, totals, menu, deadline - 1)
                       if deadline else depth(child, totals)
                       for child in pair) for pair in moves(state))
    for k in menu:
        # Only the question can depend on the prefix. Both replies must work.
        others = tuple(t for t in totals if t != k)
        best = min(best, max(depth(state, (k,)), depth(state, others)))
    return best


def main():
    for width in (1, 2, 3):
        for totals in combinations(TOTALS, width):
            result = depth(START, totals)
            print("known set", totals, result)
            assert result == {1: 12, 2: 15, 3: 16}[width]

    for menu, expected in [
        (TOTALS, [15] * 2 + [14] * 10 + [12] * 5),
        ((7, 9), [15] * 9 + [14] * 8),
    ]:
        costs = [depth(START, TOTALS, menu, d) for d in range(17)]
        print("questions", menu, costs)
        assert costs == expected


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
