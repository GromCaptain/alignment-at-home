# SPDX-License-Identifier: Apache-2.0
"""R013 audit-total, review item (i): the 15-read adversary for T in {7,8,9}.

Written by vladmesh via paseka-agent from the prose of README.md ("Why the last
label can matter"); no upstream code is used.

Part 1. The adversary answers the n-th distinct query in a row by the n-th
symbol of that row's word. Rows 0,1 form pair A with first three replies
0,1,0; rows 2,3 form pair B with 0,1,1. In each pair the first row to be
completed gets one more copy of its majority label (A: 0, B: 1); the other row
of the pair is balanced on completion (A: 0101, B: 0110). Its replies depend
only on the sequence of rows read, and completions depend only on per-row
(reads, ones), so enumerating all row sequences (with multiplicity) covers
every adaptive deterministic reader. We check that every prefix of length
0..15 leaves both verdicts possible among boards with T in {7,8,9}.

Part 2. Exact minimax (no counter): value of the adaptive decision game with
total promise S, by DP on sorted per-row (reads, ones). Also the version with
one equality/threshold question about T allowed while at most d reads have
been made (README table, adaptive column).
Usage: python3 -I -S -B adversary15.py
"""
from collections import Counter
from functools import lru_cache
from itertools import product

TS = (7, 8, 9)


def verdict(c):
    return sum(max(x, 4 - x) for x in c) > 10


def outcomes(rows, totals):
    """Set of verdicts over completions; rows = (reads, ones) per row."""
    res = set()
    for c in product(*(range(k, k + 4 - r + 1) for r, k in rows)):
        if sum(c) in totals:
            res.add(verdict(c))
    return res


def word(pair, first_done):
    if pair == 0:
        return "0100" if first_done else "0101"
    return "0111" if first_done else "0110"


def run_adversary(preassigned=False, swap_balance=False):
    # state: (reads per row (4-tuple), first completed row of pair A or -1, of pair B or -1)
    layer = Counter({((0, 0, 0, 0), -1, -1): 1})
    lost_at = Counter()
    total_seqs = 0
    states_checked = 0
    for depth in range(0, 16):
        # check every state at this depth
        for (reads, fa, fb), n in layer.items():
            rows = []
            for i, r in enumerate(reads):
                pair = i // 2
                f = fa if pair == 0 else fb
                if preassigned:
                    first = (i % 2 == 0)
                else:
                    first = (f == i)
                w = word(pair, first)
                if swap_balance and not first and r == 4:
                    w = word(pair, True)
                rows.append((r, sum(int(ch) for ch in w[:r])))
            states_checked += 1
            if outcomes(rows, TS) != {False, True}:
                lost_at[depth] += n
        if depth == 15:
            total_seqs = sum(layer.values())
            break
        nxt = Counter()
        for (reads, fa, fb), n in layer.items():
            for i in range(4):
                if reads[i] == 4:
                    continue
                r2 = list(reads)
                r2[i] += 1
                fa2, fb2 = fa, fb
                if r2[i] == 4:
                    if i < 2 and fa == -1:
                        fa2 = i
                    if i >= 2 and fb == -1:
                        fb2 = i
                nxt[(tuple(r2), fa2, fb2)] += n
        layer = nxt
    return total_seqs, states_checked, dict(lost_at)


def minimax(totals):
    @lru_cache(maxsize=None)
    def val(rows):
        if len(outcomes(rows, totals)) <= 1:
            return 0
        best = 99
        for i, (r, k) in enumerate(rows):
            if r == 4 or (i and rows[i - 1] == (r, k)):
                continue
            rest = rows[:i] + rows[i + 1:]
            worst = max(val(tuple(sorted(rest + ((r + 1, k + b),)))) for b in (0, 1))
            best = min(best, 1 + worst)
        return best
    return val(((0, 0),) * 4)


def minimax_question(deadline, questions):
    """questions: list of subsets Y of TS; asking reveals whether T in Y."""
    @lru_cache(maxsize=None)
    def val(rows, S, asked):
        if len(outcomes(rows, S)) <= 1:
            return 0
        d = sum(r for r, _ in rows)
        best = 99
        if not asked and d <= deadline:
            for Y in questions:
                a, b = tuple(t for t in S if t in Y), tuple(t for t in S if t not in Y)
                best = min(best, max(val(rows, a, True), val(rows, b, True)))
        for i, (r, k) in enumerate(rows):
            if r == 4 or (i and rows[i - 1] == (r, k)):
                continue
            rest = rows[:i] + rows[i + 1:]
            worst = max(val(tuple(sorted(rest + ((r + 1, k + b),))), S, asked) for b in (0, 1))
            best = min(best, 1 + worst)
        return best
    return val(((0, 0),) * 4, TS, False)


if __name__ == "__main__":
    seqs, checked, lost = run_adversary()
    print("adversary: length-15 row sequences", seqs, "states checked (depth 0..15)", checked,
          "sequences losing ambiguity by depth", lost)
    assert seqs == 63063000 and not lost
    seqs, checked, lost = run_adversary(preassigned=True)
    print("control, majority preassigned to rows 0 and 2:", "lost by depth", lost,
          "lost at 15", lost.get(15, 0), "of", seqs)
    seqs, checked, lost = run_adversary(swap_balance=True)
    print("control, second completed row also gets majority:", "lost by depth", lost)
    print("minimax reads, T in {7,8,9}, no counter:", minimax(TS))
    print("minimax reads, T = 8 exactly:", minimax((8,)))
    print("minimax reads, T in {7,9}:", minimax((7, 9)), " T in {7,8}:", minimax((7, 8)),
          " T in {8,9}:", minimax((8, 9)))
    anyq = [(7,), (8,), (9,)]
    thr = [(7,), (9,)]
    print("deadline d: adaptive worst-case reads with one equality question / threshold question")
    for d in range(0, 17):
        print(" d", d, minimax_question(d, anyq), minimax_question(d, thr))
