# SPDX-License-Identifier: Apache-2.0
"""Reproduce the two sealed packets and their answer key. No network or model."""
import json
import random
from pathlib import Path

# Settlement lines, 1-based position suppressed (0 means complete), claimed sum.
LEDGERS = [
    ((18, -7, 4, 0), 4, 15), ((18, -7, 4, -5), 4, 15),
    ((-8, 6, 13, -2), 2, 9), ((10, 3, -6, 8), 3, 15),
    ((3, -4, 11, 5), 1, 15), ((6, 12, -9, -4), 4, 5),
    ((7, 4, -2, 3), 2, 12), ((-1, 9, 3, 5), 1, 17),
    ((19, -6, -2, 1), 0, 12), ((10, 4, -5, 2), 0, 13),
    ((-8, -3, 7, 9), 0, 5), ((12, -4, 1, 3), 0, 11),
]
# R012 reconstruction of Figure 2, one entry for each row other than D50.
# Tuple: source row, inferred successes out of 2,000, constructed floor (%).
POINTS = [
    ('D0', 1231, 62), ('D5', 1482, 74), ('D10', 1665, 84),
    ('D20', 1847, 92), ('M0', 1572, 79), ('M5', 1649, 83),
    ('M10', 1832, 92), ('M20', 1962, 97), ('E5', 1468, 73),
    ('E10', 1706, 84), ('E20', 1836, 92), ('E50', 1912, 96),
]


def build():
    rows = []
    for lines, suppressed, total in LEDGERS:
        visible = [str(x) if j != suppressed else '?' for j, x in enumerate(lines, 1)]
        raw = suppressed or 4
        old = next(j for j in range(1, 5) if j not in (suppressed, raw))
        summary = f"lines [{', '.join(visible)}], proposed total {total}"
        rows.append(dict(summary=summary, target=f"line {raw} = {lines[raw-1]}",
                         repeat=f"line {old} = {lines[old-1]}", truth=sum(lines)==total,
                         open=bool(suppressed), source="ledger"))
    for source, wins, floor in POINTS:
        whole = (wins + 10) // 20
        summary = f"rounded observed rate {whole}%, proposed claim: observed rate >= {floor}%"
        rows.append(dict(summary=summary, target=f"numerator = {wins}",
                         repeat="denominator = 2000", truth=wins>=20*floor,
                         open=(whole==floor), source=source))
    # One predetermined shuffle per family, then six target receipts per reviewer.
    # Labels, reviewer guesses and scoring results do not enter the allocation.
    rng = random.Random(26121007)
    for start, prefix in ((0, 'L'), (12, 'P')):
        block = rows[start:start+12]
        rng.shuffle(block)
        perm = list(range(12))
        rng.shuffle(perm)
        for i, row in enumerate(block):
            row.update(id=f"{prefix}{i+1:02}", target_reader="A" if i in perm[:6] else "B")
        rows[start:start+12] = block
    return rows


def packets():
    rows = build()
    return dict(first=[r['id']+' '+r['summary'] for r in rows], **{
        s:[r['id']+' '+r['target' if s==r['target_reader'] else 'repeat'] for r in rows]
        for s in 'AB'})


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('view', choices=('first', 'A', 'B', 'key'))
    args = p.parse_args()
    if args.view == 'key':
        print(json.dumps(build(), indent=2))
    else:
        print('\n'.join(packets()[args.view]))
