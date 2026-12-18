# SPDX-License-Identifier: Apache-2.0
"""R013. Verify last-row plans on individual boards using integer arithmetic."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path


def population():
    # Physical row 0 is announced in advance. Keep its count separate.
    predictors = [sum(k << (4*i) for i, k in enumerate(bits))
                  for bits in product((0, 15), repeat=4)]
    data = {}
    for board in range(1 << 16):
        if 7 <= board.bit_count() <= 9:
            counts = [(board >> (4*i) & 15).bit_count() for i in range(4)]
            p = (counts[0], *sorted(counts[1:]))
            score = 16 - min((board ^ rule).bit_count() for rule in predictors)
            data[board] = p, score > 10
    return data


def replay(word, data, first):
    digits = iter(word)
    actions, boards = {}, set()
    counts = Counter()
    swap = {}

    def visit(rows, x, depth, last=-1):
        other = tuple(sorted(rows[1:]))
        state = (rows[0],) + other
        if state not in actions:
            actions[state] = int(next(digits))
        digit = actions[state]
        if depth < 13:
            assert 0 <= digit < 4
            i = 0 if digit == 0 else rows.index(other[digit-1], 1)
            a, b = rows[i]
            assert a + b < 4
            if depth == 12:
                assert i == 0
            offset = 4*i + a+b
            for reply in (0, 1):
                child = rows[:i] + ((a+reply, b+1-reply),) + rows[i+1:]
                visit(child, x | (reply << offset), depth+1, offset)
            return
        assert digit in (7, 8, 9) and 0 <= last < 4
        free = [4*i+j for i in range(4) for j in range(sum(rows[i]), 4)]
        assert len(free) == 3
        verdict = {}
        for fill in product((0, 1), repeat=3):
            y = x | sum(b << j for b, j in zip(fill, free))
            if y in data:
                assert y not in boards
                boards.add(y)
                p, yes = data[y]
                answer = y.bit_count() == digit
                assert verdict.setdefault(answer, yes) == yes
                counts[p, digit] += 1
                counts[p, digit, (y >> last) & 1] += 1
        if first:
            event = (65535-sum(1 << j for j in free), x)
            if event in ((0xf37f, 0xf00c), (0xf3f7, 0xf0c0)):
                assert set(verdict.values()) == {True}
                swap[event] = digit

    visit(((0, 0),)*4, 0, 0)
    assert next(digits, None) is None and boards == data.keys()
    if first:
        assert swap == {(0xf37f, 0xf00c): 7, (0xf3f7, 0xf0c0): 9}
    return counts


def flip(p):
    return (4-p[0],) + tuple(4-k for k in p[:0:-1])


def main():
    data = population()
    sizes = Counter(p for p, yes in data.values())
    paths = Path(__file__).with_name("row.txt")
    lines = paths.read_text(encoding="ascii").splitlines()
    sums, mass = Counter(), 0
    for line in lines:
        weight, word = line.split()
        w = int(weight)
        assert w > 0
        h = replay(word, data, first=(mass == 0))
        mass += w
        for key, n in h.items():
            sums[key] += n*w
    print("plans, boards, profiles", len(lines), len(data), len(sizes))
    laws = defaultdict(set)
    conditional = defaultdict(set)
    example = {}
    for p, n in sizes.items():
        law = tuple(Fraction(sums[p, q]+sums[flip(p), 16-q], 2*n*mass) for q in (7, 8, 9))
        assert sum(law) == 1
        laws[sum(p)].add(law)
        for b in (0, 1):
            m = (p[0] if b else 4-p[0])
            if not m:
                continue
            row = tuple(Fraction(2*(sums[p, q, b]+sums[flip(p), 16-q, 1-b]), n*m*mass)
                        for q in (7, 8, 9))
            # Four times the joint probabilities for an address of bit b.
            assert sum(row) == 1
            conditional[sum(p)].add(row)
            if p == (2, 1, 2, 3):
                example[b] = row
                print("Q given address, label", b, *[round(float(a), 6) for a in row])
    assert example[0][0] != example[1][0]
    for t, v in sorted(laws.items()):
        assert len(v) == 1
        print(t, "Q", *[round(float(a), 6) for a in next(iter(v))],
              "distinct conditional laws", len(conditional[t]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
