# SPDX-License-Identifier: Apache-2.0
"""Zero-error service on hidden permutations. All examples are finite and synthetic."""

from functools import lru_cache
from itertools import permutations, product
from math import factorial, prod


def formula(sizes, target, weights=None):
    ws = weights or [[1] * k for k in sizes]
    return min(prod(factorial(k) // factorial(k - r) for k, r in zip(sizes, rs))
               for rs in product(*(range(k + 1) for k in sizes))
               if sum(sum(sorted(w, reverse=True)[:r]) for w, r in zip(ws, rs)) >= target)


def greedy(sizes, target):
    labels = 1
    for k in sorted(sizes):
        r = min(k, target)
        labels *= factorial(k) // factorial(k - r)
        target -= r
    return labels


def decoder_sets(sizes, histories=None):
    """Enumerate all readers' return/abstain tables, independently of the formula."""
    groups, offset = [], 0
    for k in sizes:
        groups.append(tuple(range(offset, offset + k)))
        offset += k
    if histories is None:
        histories = [sum(t, ()) for t in product(*(permutations(g) for g in groups))]
    choices = [(-1,) + g for g in groups for _ in g]
    by_served = {}
    for answers in product(*choices):
        positive = [(i, a) for i, a in enumerate(answers) if a != -1]
        served = sum(1 << i for i, _ in positive)
        compatible = sum(1 << h for h, row in enumerate(histories)
                         if all(row[i] == a for i, a in positive))
        if compatible:
            by_served.setdefault(served, set()).add(compatible)
    return len(histories), by_served


def exact_cover(count, masks):
    """Find a minimum cover by branching on an uncovered history. No formula input."""
    maximal = []
    for m in sorted(set(masks), key=lambda x: (-x.bit_count(), x)):
        if not any((m & known) == m for known in maximal):
            maximal.append(m)
    options = [[m for m in maximal if m >> j & 1] for j in range(count)]

    @lru_cache(None)
    def search(left):
        if not left:
            return 0
        gains = max((left & m).bit_count() for m in maximal)
        lower = (left.bit_count() + gains - 1) // gains
        branch = min((o for j, o in enumerate(options) if left >> j & 1), key=len)
        best = left.bit_count()  # every history has at least one candidate
        for m in sorted(branch, key=lambda x: -(x & left).bit_count()):
            if best == lower:
                break
            best = min(best, 1 + search(left & ~m))
        return best
    return search((1 << count) - 1)


def oracle(data, service):
    """Compare adaptive chosen identities to one set of identities fixed in advance."""
    n, by_served = data
    choices = [masks for served, masks in by_served.items() if service(served)]
    adaptive = exact_cover(n, set().union(*choices))
    fixed = min(exact_cover(n, masks) for masks in choices)
    return adaptive, fixed


def main():
    cases = 0
    for sizes in [(1,), (2,), (3,), (4,), (1, 2), (2, 2), (2, 3)]:
        data = decoder_sets(sizes)
        trace = []
        for s in range(sum(sizes) + 1):
            adaptive, fixed = oracle(data, lambda served: served.bit_count() >= s)
            assert adaptive == fixed == formula(sizes, s) == greedy(sizes, s)
            trace.append(adaptive)
            cases += 1
        print(f"{sizes}: {trace}")
    data = decoder_sets((2, 4))
    assert oracle(data, lambda b: b.bit_count() >= 2) == (2, 2)
    assert oracle(data, lambda b: (b & 3) and (b >> 2)) == (8, 8)
    weights = ((1, 1), (5, 1, 1))
    flat = sum(weights, ())
    score = lambda b: sum(v for j, v in enumerate(flat) if b >> j & 1)
    assert oracle(decoder_sets((2, 3)), lambda b: score(b) >= 5) == (3, 3)
    assert formula((2, 3), 5, weights) == 3
    linked = decoder_sets((2, 2), [(0, 1, 2, 3), (1, 0, 3, 2)])
    assert oracle(linked, lambda b: b.bit_count() == 4) == (2, 2)
    print(f"{cases} thresholds: adaptive cover, fixed cover, formula and greedy agree.")
    print("(2,4): two anywhere needs 2 labels; one per group needs 8.")
    print("(2,3) weighted target 5: 3 labels. (2,2) linked flips, full service: 2.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions check the examples.")
    main()
