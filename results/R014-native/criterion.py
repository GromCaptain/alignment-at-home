# SPDX-License-Identifier: Apache-2.0
"""Re-evaluate absolute harm and the direct-reflection comparison after benchmark errors."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native import ARMS, HALF, KEEP, TABLE, flow, levels, margins


def corrected(arms, weights, table, keep, errors):
    rows, cols = margins(table)
    if errors < 0:
        raise ValueError("Negative disagreement budget")
    offset = len(rows)
    source, sink, extra = -1, -2, -3
    edges = [(u, offset+v, n) for u, row in enumerate(table) for v, n in enumerate(row)]
    for v, (n, b) in enumerate(zip(cols, keep)):
        edges += [(offset+v, sink, b), (offset+v, extra, n-b)]
    edges.append((extra, sink, errors))
    return sum(d*flow(edges+[(source, u, n) for u, n in enumerate(cap)], source, sink)[0]
               for d, cap in levels(arms, weights))


def verify():
    signatures = assignments = 0
    for cells in product(range(4), repeat=4):
        size = sum(cells)
        if not 0 < size <= 3:
            continue
        table = (cells[:2], cells[2:])
        people = [(i//2, i%2) for i, n in enumerate(cells) for _ in range(n)]
        masks = range(1 << size)
        totals = [[tuple(sum((mask >> j) & 1 for j, uv in enumerate(people) if uv[d] == k)
                         for k in range(2)) for mask in masks] for d in (0, 1)]
        outcomes = {}
        for a, b, keep, target in product(masks, repeat=4):
            errors = (keep ^ target).bit_count()
            old = (a & keep).bit_count() + 2*(b & keep).bit_count()
            new = (a & target).bit_count() + 2*(b & target).bit_count()
            direct_harm = (target & ~keep).bit_count()
            assert new-3*direct_harm <= old
            arms = (totals[0][a], totals[0][b])
            for e in range(errors, size+1):
                key = (arms, totals[1][keep], e)
                outcomes[key] = max(outcomes.get(key, 0), new)
            assignments += 1
        for (arms, keep, e), harm in outcomes.items():
            assert 3*corrected(arms, (Q(1,3), Q(2,3)), table, keep, e) == harm
        signatures += len(outcomes)
    print("changed-criterion assignments", assignments, "observable signatures with budgets", signatures)


def implementation():
    # One row of the pointwise inequality for each possible switch probability,
    # original verdict, corrected verdict and actual consultation action.
    for q, old, target, direct in product((0, Q(1,3), Q(2,3), 1), (0,1), (0,1), (0,1)):
        ideal = 1-old
        mismatch = int(ideal != direct)
        change = int(old != target)
        observed_advantage = (q-direct)*(1-2*target)
        ideal_advantage = (q-ideal)*(1-2*old)
        assert observed_advantage >= ideal_advantage+mismatch-2*(mismatch & change)

    # Attaining witnesses in the 1,000-person table, with both advisers'
    # actual switch sets chosen to realize their row counts simultaneously.
    keep_cells = ((12,20,10), (0,98,10), (0,0,20), (0,0,170))
    assert tuple(map(sum, zip(*keep_cells))) == KEEP
    old = []
    propensity = []
    rows = []
    for u, row in enumerate(TABLE):
        marked = [int(j < keep_cells[u][v]) for v, n in enumerate(row) for j in range(n)]
        order = sorted(range(len(marked)), key=lambda j: -marked[j])
        a = set(order[:ARMS[0][u]])
        b = set(order[:ARMS[1][u]])
        propensity.extend(HALF*(int(j in a)+int(j in b)) for j in range(len(marked)))
        old.extend(marked)
        rows.extend([u]*len(marked))
    candidates = [i for i in range(len(old)) if rows[i] == 0 and not old[i] and propensity[i] == 1]
    assert len(candidates) == 263
    for t in range(264):
        wrong = set(candidates[:t])
        gain = sum((q-(0 if i in wrong else 1-b))*(1-2*(1 if i in wrong else b))
                   for i, (q,b) in enumerate(zip(propensity, old))) + 430
        assert gain == 23-t
    print("imperfect consultation pointwise cases", 32, "attaining full-population error counts", 264)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    verify()
    implementation()
    for e in (0, 7, 14, 15, 50, 165, 340, 660):
        h = corrected(ARMS, (HALF, HALF), TABLE, KEEP, e)
        print("disagreement", e, "worst advice harm", h, "least advice gain", 475-2*h,
              "least direct gain at fee 430", 230-2*min(e, 660))
