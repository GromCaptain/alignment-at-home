"""Reconstruct the two original batches. Local inputs only."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'R008-transfer'
sys.path.insert(0,str(OLD))
import panel
import replication
import study


def read(name):
    return json.loads((OLD/name).read_text(encoding='ascii'))


def original(folder):
    for rows,scores in [(panel.batch(folder),read('readers.json')[0]),
                        (replication.batch(folder),read('reviews.json')[0])]:
        yield [(name,p,h,x,y) for (name,g,i,p,h,y),x in zip(rows,scores,strict=True)]


def packet(batches):
    return ''.join(json.dumps([i,name,p,h,int(x>0)])+'\n'
                   for i,(name,p,h,x,y) in enumerate((r for b in batches for r in b),1))


if __name__=='__main__':
    with Path(sys.argv[2]).open('x',encoding='ascii',newline='\n') as f:
        f.write(packet(original(Path(sys.argv[1]))))
