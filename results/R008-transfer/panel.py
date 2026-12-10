"""Additional output-only panel. Never send text over the network here."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import exam
import study as s


def batch(folder):
    suites = defaultdict(list)
    for name,*row in list(s.corpora.rte(folder))+list(exam.load(folder)):
        suites[name].append(row)
    sample = [(name,*row) for name,rows in sorted(suites.items())
              for row in s.representatives(rows,'panel/'+name)[:80]]
    assert len(sample)==400
    return s.shuffle(sample,'panel/mixed')


def questions(rows):
    return ''.join(json.dumps([i,p,h],ensure_ascii=True)+'\n'
                   for i,(_,g,item,p,h,y) in enumerate(rows,1))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('local_output',type=Path)
    a = p.parse_args()
    b = questions(batch(a.data)).encode('ascii')
    with a.local_output.open('xb') as f:
        f.write(b)
    print(hashlib.sha256(b).hexdigest())
