# SPDX-License-Identifier: Apache-2.0
"""Replay frozen-cut certification, shifts, and prospective validation costs."""
from fractions import Fraction as Q
from itertools import product
from math import ceil, log, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native import ARMS, HALF, KEEP, TABLE, cut, margins, portfolio
from refusals import completions


def freeze(arms, table, keep):
    # Assign one original arm to each row of each synthetic arm.
    low = tuple(int(b < a) for a, b in zip(*arms))
    sources = (low, tuple(1-i for i in low))
    cuts = []
    for selector in sources:
        counts = tuple(arms[i][u] for u, i in enumerate(selector))
        _, rows, cols = cut(counts, table, keep)
        cuts.append((selector, rows, cols))
    return cuts


def scores(cuts, arms, table, keep):
    advice = [0, 0]
    bridge = reflection = 0
    for selector, rows, cols in cuts:
        for u, i in enumerate(selector):
            if u not in rows:
                advice[i] += arms[i][u]*HALF
        bridge += HALF*sum(table[u][v] for u in rows for v in range(len(keep)) if v not in cols)
        reflection += HALF*sum(keep[v] for v in cols)
    return (*advice, bridge, reflection)


def rotate(d):
    t = [list(row) for row in TABLE]
    for u, v, change in ((0,0,-d), (3,2,-d), (0,2,d), (3,0,d)):
        t[u][v] += change
    return t


def stress():
    cases = 0
    # Deliberately freeze on a different population with reversed row orderings.
    frozen = freeze(((0, 2), (2, 0)), ((1, 1), (1, 1)), (1, 1))
    for cells in product(range(2), repeat=4):
        table = (cells[:2], cells[2:])
        rows, cols = margins(table)
        vectors = list(product(*(range(n+1) for n in rows)))
        for arms in product(vectors, repeat=2):
            for keep in product(*(range(n+1) for n in cols)):
                assert portfolio(arms, (HALF, HALF), table, keep) <= sum(scores(frozen, arms, table, keep))
                cases += 1
    print("frozen-certificate transfer comparisons", cases)
    # For each observed 2x2 table and TV budget, enumerate every completion.
    cases = 0
    for cells in product(range(4), repeat=4):
        ref = (cells[:2], cells[2:])
        rows, cols = margins(ref)
        others = list(completions(((0, 0), (0, 0)), rows, cols))
        for tv in range(sum(cells)+1):
            feasible = [t for t in others if sum(abs(x-y) for r, s in zip(t, ref)
                        for x, y in zip(r, s)) <= 2*tv]
            assert max(t[0][0] for t in feasible) == cells[0]+min(tv//2, cells[1], cells[2])
            cases += 1
    print("fixed-margin drift budgets", cases)
    matched = []
    for d in range(201):
        h = portfolio(ARMS, (HALF, HALF), rotate(d), KEEP)
        if h == 111+d:
            matched.append(d)
    assert matched == list(range(max(matched)+1))
    print("TV stress witness attains the upper bound through d =", max(matched))


def design():
    # Harm score widths. The alternative advantage score has twice each width.
    widths = (HALF, HALF, 1, 1)
    fees = (1, 1, 4, 2)
    tail = log(40)
    target = .009
    factor = tail*sum(w*sqrt(f) for w, f in zip(widths, fees))/(2*target**2)
    sizes = [1000*ceil(factor*w/sqrt(f)/1000) for w, f in zip(widths, fees)]
    radius = sqrt(tail/2*sum(w*w/n for w, n in zip(widths, sizes)))
    cost = sum(c*n for c, n in zip(fees, sizes))
    advantage = .023-2*radius
    print("validation sample sizes A,B,bridge,reflection", sizes, "fee units", cost)
    print("simultaneous harm upper, advantage lower", f"{.111+radius:.8f}", f"{advantage:.8f}")
    print("members to repay historical audit at .001 utility per fee unit", ceil(.001*cost/advantage))
    print("safe pilot advice share from marginal evidence only", Q(125, 325))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    cert = freeze(ARMS, TABLE, KEEP)
    print("per-stream certificate", *(str(x) for x in scores(cert, ARMS, TABLE, KEEP)))
    stress()
    design()
