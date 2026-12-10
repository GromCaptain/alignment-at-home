# SPDX-License-Identifier: Apache-2.0
"""Print the eight cells for each split and orientation, indexed by 4*wrong+2*A+B."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def cells(rows, rev):
    eight = [0]*8
    missing = [0]*3
    labels = [0,0]
    for row in rows:
        gold, n = row[0], row[-1]
        p,a,b = row[1+3*rev:4+3*rev]
        for i,v in enumerate((p,a,b)):
            if not v:
                missing[i] += n
        p = p or 1
        labels[gold-1] += n
        eight[4*(p!=gold)+2*(p!=a)+(p!=b)] += n
    return dict(cells=eight,missing_PAB=missing,labels_12=labels)


def tables():
    counts = json.loads((HERE/'counts.json').read_text(encoding='utf-8'))['counts']
    return {s:{key:cells(rows,i) for i,key in enumerate(['original','reversed'])}
            for s,rows in counts.items()}


if __name__ == '__main__':
    assert tables() == json.loads((HERE/'cells.json').read_text(encoding='utf-8'))
    for split,orders in tables().items():
        for order,values in orders.items():
            print(split,order,values)
