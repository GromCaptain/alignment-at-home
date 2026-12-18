# SPDX-License-Identifier: Apache-2.0
"""R010 r1. Enumerate linked approvals and check the handoff protocols."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product


def subsets(s, n):
    return [frozenset(c) for c in combinations(sorted(s), n)]


U = frozenset(range(8))
PAIRS = subsets(U, 2)
BLOCKS = subsets(U, 4)
PLANES = [b for b in BLOCKS if len({x ^ y for x, y in combinations(b, 2)}) == 3]
OTHERS = [b for b in BLOCKS if b not in PLANES]


def local(family, e):
    return [b for b in family if e <= b]


def parallel(b):
    return tuple(sorted(min(b, U - b, key=lambda x: min(x))))


def product_rule(first, second):
    for e in PAIRS:
        left, right = local(first, e), local(second, e)
        for b, c in product(left, right):
            yield e, b, c, None, F(1, len(left) * len(right))


def handoff(mode):
    # The first issuer draws a plane. The second sees e and the message only.
    for e in PAIRS:
        planes = local(PLANES, e)
        alternatives = local(OTHERS, e)
        assert len(planes) == 3 and len(alternatives) == 12
        if mode == "bit":
            # P(m = 0 | first index) and P(m = 0 | missing index)
            p, q = (F(1), F(1, 2), F(0)), (F(0), F(1, 2), F(1))
            for i, b in enumerate(planes):
                for m, send in enumerate((p[i], 1 - p[i])):
                    for c in alternatives:
                        j, = [k for k, a in enumerate(planes) if a & c == e]
                        receive = (q[j], 1 - q[j])[m] / 6
                        if send * receive:
                            yield e, b, c, m, send * receive / 3
        else:
            labels = list(range(3)) if mode == "index" else list(map(parallel, planes))
            assert len(set(labels)) == 3
            for b, m in zip(planes, labels):
                saved = planes[labels.index(m)]
                assert saved == b
                choices = [c for c in alternatives if len(c & saved) == 3]
                assert len(choices) == 8
                for c in choices:
                    yield e, b, c, m, F(1, 24)


def audit(name, rows, expected, public=False):
    first, second = defaultdict(Counter), defaultdict(Counter)
    logs, risk, messages = defaultdict(Counter), Counter(), set()
    for e, b, c, m, prob in rows:
        assert e <= b & c and prob > 0
        first[b][e] += prob
        second[c][e] += prob
        messages.add(m)
        logs[b, c, m if public else None][e] += prob
    for channel in (first, second):
        for e in PAIRS:
            assert sum(weights[e] for weights in channel.values()) == 1
        for b, weights in channel.items():
            assert set(weights) == set(subsets(b, 2)) and len(set(weights.values())) == 1
        if name.startswith("pass"):
            assert set(channel) == set(PLANES if channel is first else OTHERS)
            assert all(w == (F(1, 3) if channel is first else F(1, 12))
                       for weights in channel.values() for w in weights.values())
    counts = Counter()
    for (b, c, _), weights in logs.items():
        counts[len(weights)] += 1
        if expected is not None:
            assert set(weights) == set(subsets(b & c, 2))
            if name != "pass-bit":
                assert len(set(weights.values())) == 1
        if len(weights) == 1:
            risk.update(weights)
    values = [risk[e] for e in PAIRS]
    if expected is not None:
        assert set(values) == {expected}
    print(name, len(messages), sorted(counts.items()), min(values), max(values))
    return counts


def check_intersections():
    assert len(PLANES) == 14 and len(OTHERS) == 56
    assert len({parallel(b) for b in PLANES}) == 7
    for triple in subsets(U, 3):
        assert len(local(PLANES, triple)) == 1
    for b in BLOCKS:
        for family in (BLOCKS, PLANES, OTHERS):
            k = len(local(family, PAIRS[0]))
            assert sum(len(b & c) == 2 for c in family) == (
                2 * k + 3 * ((b in family) + (U - b in family)))
    # Every pair of different parallel classes meets at one withdrawal pair.
    for b, c in combinations(PLANES, 2):
        assert len(b & c) == (0 if parallel(b) == parallel(c) else 2)


def main():
    check_intersections()
    print("rule messages [(possible pairs, logs)] min-risk max-risk")
    audit("same", product_rule(BLOCKS, BLOCKS), F(2, 5))
    audit("planes", product_rule(PLANES, PLANES), F(2, 3))
    audit("split", product_rule(PLANES, OTHERS), F(1, 3))
    audit("pass-bit", handoff("bit"), F(1, 9))
    good = audit("pass-index", handoff("index"), 0)
    assert set(good) == {3}
    exposed = audit("pass-index-visible", handoff("index"), None, True)
    assert exposed[1] > 0
    assert audit("pass-class-visible", handoff("class"), 0, True) == good


if __name__ == "__main__":
    main()
