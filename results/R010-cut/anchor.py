# SPDX-License-Identifier: Apache-2.0
"""R010 r1 A. Visibility of the record for a second approval. No real data."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations, product

B = range(4)
Y = range(4, 8)
pairs = list(combinations(B, 2))  # available, inside B


def tournaments():
    # A complete visible label names the winner of each available pair.
    scores = Counter()
    for choices in product((0, 1), repeat=6):
        deg = Counter(p[i] for p, i in zip(pairs, choices))
        scores[tuple(sorted(deg[x] for x in B))] += 1
        certain = sum(d for d in deg.values() if d < 3)
        identified = sum(d for d in deg.values() if d == 1)
        assert certain >= 3 and certain + 3 * identified >= 6
    print("orientations", sorted(scores.items()))


def visible(order_kind):
    # The label is the ranking and y. To make one vertex lose every game
    # and tie the others in score, reverse the top against the third.
    logs = defaultdict(list)
    for order, y, p in product(permutations(B), Y, pairs):
        first, second = sorted(p, key=order.index)
        cycle = order_kind == "cycle" and {first, second} == {order[0], order[2]}
        x = second if cycle else first
        logs[order, y, x].append(p)

    counts = defaultdict(Counter)
    draws = defaultdict(Counter)
    for (_, y, x), possible in logs.items():
        for p in possible:
            counts[p][len(possible)] += 1
            draws[p][x, y] += 1
    assert len(draws) == 6
    assert all(len(d) == 8 and set(d.values()) == {12} for d in draws.values())
    risk = {(F(c[1] + c[2], 96), F(c[1], 96)) for c in counts.values()}
    assert risk == ({(F(1, 2), F(1, 6))} if order_kind == "rank" else {(1, 0)})
    print(order_kind, "logs", len(logs), "risk per input", *next(iter(risk)))


def split(labels, states):
    # The exact swap is one of 2 x 4 possibilities at each input.
    assert 4 % labels == 0
    size = 4 // labels
    pre, post = defaultdict(Counter), defaultdict(Counter)
    for pair, bit, y in product(pairs, (0, 1), Y):
        x = pair[bit]
        label, offset = divmod(y - 4, size)
        secret = offset * 2 + bit
        assert label < labels and secret < states
        recovered = pair[secret % 2], 4 + label * size + secret // 2
        assert recovered == (x, y)
        pre[label][pair] += 1
        post[label, x, y][pair] += 1
    assert len(pre) == labels and len(post) == 16
    assert all(len(c) == 6 and set(c.values()) == {states} for c in pre.values())
    assert all(len(c) == 3 and set(c.values()) == {1} for c in post.values())
    print("public, private, draws, logs", labels, states, 48, len(post))


def capacity():
    # For one label, how many distinct (x,y) outputs can it support?
    profiles = list(product(range(5), repeat=4))
    cap = [max(sum(c) for c in profiles
               if all(c[i] + c[j] <= k for i, j in pairs)) for k in range(1, 9)]
    assert cap == [1, 4, 5, 8, 9, 12, 13, 16]
    assert all(sum(c) == 0 or any(c[i] + c[j] == 0 for i, j in pairs)
               for c in profiles if all(c[i] + c[j] <= 1 for i, j in pairs))
    print("profiles", len(profiles), "capacities", *cap)


def other_sizes():
    # Five drops, four labels. The last drop uses the label for x.
    logs = defaultdict(set)
    prefixes = defaultdict(Counter)
    for pair in pairs:
        by_label = defaultdict(list)
        for x, y in product(pair, range(5)):
            label = y if y < 4 else x
            logs[label, x, y].add(pair)
            prefixes[label][pair] += 1
            by_label[label].append((x, y))
        assert sorted(map(len, by_label.values())) == [2, 2, 3, 3]
    assert len(logs) == 20 and all(len(inputs) == 3 for inputs in logs.values())
    assert all(len(c) == 6 and set(c.values()) == {2, 3} for c in prefixes.values())

    edges = list(combinations(range(5), 2))
    best = len(edges)
    full = []
    for winners in product(*edges):
        counts = Counter(winners)
        certain = sum(d for d in counts.values() if d < 4)
        if certain < best:
            best, full = certain, []
        if certain == best:
            full.append(sum(d == 1 for d in counts.values()))
    assert (best, min(full)) == (6, 0)
    print("five drops, swaps", len(logs), "five excluded, best counts", best, min(full))


if __name__ == "__main__":
    tournaments()
    visible("rank")
    visible("cycle")
    capacity()
    for public in (1, 2, 4):
        split(public, 8 // public)
    other_sizes()
