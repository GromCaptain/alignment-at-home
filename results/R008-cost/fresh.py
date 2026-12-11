"""Two further batches. Run locally with the pinned transfer inputs."""
from collections import defaultdict
from pathlib import Path
import hashlib
import sys
import xml.etree.ElementTree as ET

from batches import study, panel, replication

c = study.corpora


def dev(folder):
    with c.archive(folder, 'rte.zip') as archive:
        root = ET.fromstring(archive.read('rte/rte1_dev.xml'))
    rows = []
    for item in root:
        p,h = [''.join(item.find(t).itertext()).strip() for t in ('t','h')]
        assert p and h and item.get('value') in ('TRUE','FALSE')
        rows.append((item.get('id'),p,h,int(item.get('value')=='TRUE')))
    for group,row in zip(c.components([r[1:3] for r in rows]),rows):
        yield ('RTE1',group,*row)


def batches(folder):
    old = panel.batch(folder)+replication.batch(folder)
    used = {(s,g) for s,g,*_ in old if s!='RTE1'}
    seen = {c.normalized(t) for r in old for t in r[3:5]}
    pool = defaultdict(list)
    for s,g,*r in (list(dev(folder))+
                   [x for x in c.rte(folder) if x[0]!='RTE1']+
                   list(panel.exam.load(folder))):
        if (s,g) not in used:
            pool[s].append((g,*r))
    def take(name,n):
        out = []
        for row in study.representatives(pool[name],'cost/'+name):
            keys = {c.normalized(t) for t in row[2:4]}-{''}
            if keys & seen:
                continue
            seen.update(keys)
            out.append((name,*row))
            if len(out)==n:
                break
        assert len(out)==n,(name,len(out))
        return out
    a = take('RTE1',400)
    b = sum((take(s,100) for s in ('RTE2','RTE3','cad','cb')),[])
    return a,study.shuffle(b,'cost/mixed')


if __name__=='__main__':
    a,b = batches(Path(sys.argv[1]))
    data = panel.questions(a+b).encode('ascii')
    with Path(sys.argv[2]).open('xb') as f:
        f.write(data)
    print(hashlib.sha256(data).hexdigest())
