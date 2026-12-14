# SPDX-License-Identifier: Apache-2.0
"""R013 r1. Replay explicit policies. Compare verdicts within each transcript."""

from collections import Counter
from itertools import product


def precommitted(rows):
    return 8, (4, 4, 4, 3)


def two(rows):
    # The first two reads are in the row that will be left partial.
    return 7 + sum(rows[3][:2]), (4, 4, 4, 2)


def twelve(rows):
    s = sum(map(sum, rows[:3]))
    return {5: 9, 7: 7}.get(s, 8), (4, 4, 4, 0)


def threshold_three(rows):
    return (7 if sum(rows[3][:3]) <= 1 else 9), (4, 4, 4, 3)


def threshold_nine(rows):
    a = [sum(row[:3]) for row in rows[:3]]
    low = [i for i in range(3) if a[i] <= 1]
    high = [i for i in range(3) if a[i] >= 2]
    question, pair = (7, low) if len(low) >= 2 else (9, high)
    return question, tuple(3 if i in pair[:2] else 4 for i in range(4))


def wrong_row(rows):
    return 7 + sum(rows[0][:2]), (4, 4, 4, 2)


def fixed_middle(rows):
    return 8, (4, 4, 4, 0)


def fixed_omissions(rows):
    return threshold_nine(rows)[0], (3, 3, 4, 4)


def check(policy):
    history = {}
    costs = Counter()
    for labels in product((0, 1), repeat=16):
        t = sum(labels)
        if not 7 <= t <= 9:
            continue
        rows = [labels[i:i+4] for i in range(0, 16, 4)]
        k, sizes = policy(rows)
        obs = tuple(r[:s] for r, s in zip(rows, sizes))
        key = obs, k, t == k
        yes = sum(max(r.count(0), r.count(1)) for r in rows) > 10
        history.setdefault(key, set()).add(yes)
        costs[sum(sizes)] += 1
    conflicts = sum(len(v) == 2 for v in history.values())
    print(policy.__name__, "reads", dict(costs), "transcripts", len(history),
          "ambiguous", conflicts)
    return conflicts


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for policy in (precommitted, two, twelve, threshold_three, threshold_nine):
        assert check(policy) == 0
    for mutant in (wrong_row, fixed_middle, fixed_omissions):
        assert check(mutant) > 0
