"""Further representatives from the four mixed test sources."""
from collections import defaultdict
import hashlib
from pathlib import Path
import sys

import fresh
import last


def batches(folder):
    old = (fresh.panel.batch(folder)+fresh.replication.batch(folder)+
           sum(fresh.batches(folder),[])+sum(last.batches(folder),[]))
    seen = {fresh.c.normalized(t) for r in old for t in r[3:5]}
    # K,M use dev IDs. Only exclude test group IDs from test.
    used = {(s,g) for s,g,*_ in fresh.panel.batch(folder)+fresh.batches(folder)[1]}
    pool = defaultdict(list)
    for s,g,*r in list(fresh.c.rte(folder))+list(fresh.panel.exam.load(folder)):
        if s!='RTE1' and (s,g) not in used:
            pool[s].append((g,*r))
    out = {}
    for s in sorted(pool):
        rows = []
        for row in fresh.study.representatives(pool[s],'reserve/'+s):
            keys = {fresh.c.normalized(t) for t in row[2:4]}-{''}
            if keys & seen:
                continue
            seen.update(keys)
            rows.append((s,*row))
        out[s] = rows
    return out


def panels(folder):
    data = batches(folder)
    mixed = fresh.study.shuffle(data['cad']+data['cb'],'reserve/mixed')
    return data['RTE2'],data['RTE3'],mixed


if __name__=='__main__':
    rows = panels(Path(sys.argv[1]))
    data = fresh.panel.questions(sum(rows,[])).encode('ascii')
    with Path(sys.argv[2]).open('xb') as f:
        f.write(data)
    print(list(map(len,rows)),hashlib.sha256(data).hexdigest())
