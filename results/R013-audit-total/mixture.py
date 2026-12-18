# SPDX-License-Identifier: Apache-2.0
"""R013 r1. Replay a private mixture on named records, then average exactly."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

QUESTIONS = (7, 8, 9)


def boards():
    data = {}
    for x in range(1 << 16):
        if x.bit_count() in QUESTIONS:
            profile = tuple(sorted(((x >> i) & 15).bit_count() for i in range(0, 16, 4)))
            yes = sum(max(n, 4 - n) for n in profile) > 10
            data[x] = profile, yes
    return data


def replay(code, data):
    digits = iter(code)
    actions, found, hist = {}, set(), Counter()

    def visit(rows, bits, depth, last=None):
        # Distinguish row names when following a plan. Reuse an action for
        # each repeated sorted state. Unseen records are taken in index order.
        key = tuple(sorted(rows))
        if key not in actions:
            actions[key] = int(next(digits))
        action = actions[key]
        options = sorted({pair for pair in rows if sum(pair) < 4})
        if action < 4:
            assert depth < 13 and action < len(options)
            i = rows.index(options[action])
            a, b = rows[i]
            for label in (0, 1):
                child = rows[:i] + ((a + label, b + 1 - label),) + rows[i + 1:]
                visit(child, bits | (label << (4 * i + a + b)), depth + 1, i)
            return
        assert action in QUESTIONS
        free = [4*i+j for i, row in enumerate(rows) for j in range(sum(row), 4)]
        verdict = {}
        # A question before 13 reads is allowed in the encoding only for
        # impossible branches. Never send such a request on a legal board.
        if depth < 13:
            low = bits.bit_count()
            assert low > 9 or low + len(free) < 7
            return
        for extra in product((0, 1), repeat=3):
            x = bits | sum(b << j for b, j in zip(extra, free))
            if x in data:
                assert x not in found
                found.add(x)
                profile, yes = data[x]
                reply = x.bit_count() == action
                assert verdict.setdefault(reply, yes) == yes
                hist[profile, action] += 1
                if profile == (1, 2, 2, 3):
                    count = ((x >> (4*last)) & 15).bit_count()
                    hist["last", count] += 1

    visit(((0, 0),) * 4, 0, 0)
    assert next(digits, None) is None and found == data.keys()
    return hist


def laws(weights, histograms, sizes):
    by_total = defaultdict(set)
    for p, n in sizes.items():
        opposite = tuple(4 - k for k in reversed(p))
        assert sizes[opposite] == n
        law = tuple(Fraction(sum(w * (h[p, q] + h[opposite, 16-q])
                                 for w, h in zip(weights, histograms)),
                             2 * n * sum(weights)) for q in QUESTIONS)
        assert sum(law) == 1
        by_total[sum(p)].add(law)
    return by_total


def main():
    data = boards()
    sizes = Counter(p for p, yes in data.values())
    lines = Path(__file__).with_name("plans.txt").read_text(encoding="ascii").splitlines()
    weights, histograms = [], []
    for line in lines:
        mass, code = line.split()
        assert int(mass) > 0
        weights.append(int(mass))
        histograms.append(replay(code, data))
    print("plans, boards, profiles, mass", len(lines), len(data), len(sizes), sum(weights))
    assert (len(lines), len(data), len(sizes)) == (20, 35750, 22)
    result = laws(weights, histograms, sizes)
    for t in QUESTIONS:
        assert len(result[t]) == 1
        print("T", t, "Q probabilities", *(str(q) for q in next(iter(result[t]))))
    # For one named physical row, condition on its original count.
    p = (1, 2, 2, 3)
    last = []
    for k in (1, 2):
        numerator = sum(w * (h["last", k] + h["last", 4-k])
                        for w, h in zip(weights, histograms))
        last.append(Fraction(numerator, 2 * sizes[p] * p.count(k) * sum(weights)))
    assert last[0] != last[1] and 2*sum(last) == 1
    print("probability of finishing in a named row with 1 or 2 ones", *map(str, last))
    changed = laws([weights[0]+1] + weights[1:], histograms, sizes)
    print("distinct laws with one extra ticket", [len(changed[t]) for t in QUESTIONS])
    assert any(len(v) > 1 for v in changed.values())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
