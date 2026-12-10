"""Final transfer to RTE2 and RTE3 development sets."""
import hashlib
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import fresh


def pool(folder,i):
    with fresh.c.archive(folder,'rte.zip') as archive:
        root = ET.fromstring(archive.read(f'rte/rte{i}_dev.xml'))
    rows = []
    for item in root:
        p,h = [''.join(item.find(t).itertext()).strip() for t in ('t','h')]
        assert p and h and item.get('entailment') in ('YES','NO')
        rows.append((item.get('id'),p,h,int(item.get('entailment')=='YES')))
    for group,row in zip(fresh.c.components([r[1:3] for r in rows]),rows):
        yield (group,*row)


def batches(folder):
    old = (fresh.panel.batch(folder)+fresh.replication.batch(folder)+
           sum(fresh.batches(folder),[]))
    seen = {fresh.c.normalized(t) for r in old for t in r[3:5]}
    for i in (2,3):
        name = 'RTE'+str(i)
        out = []
        for row in fresh.study.representatives(list(pool(folder,i)),'last/'+name):
            keys = {fresh.c.normalized(t) for t in row[2:4]}-{''}
            if keys & seen:
                continue
            seen.update(keys)
            out.append((name,*row))
        yield out


if __name__=='__main__':
    a,b = batches(Path(sys.argv[1]))
    data = fresh.panel.questions(a+b).encode('ascii')
    with Path(sys.argv[2]).open('xb') as f:
        f.write(data)
    print(len(a),len(b),hashlib.sha256(data).hexdigest())
