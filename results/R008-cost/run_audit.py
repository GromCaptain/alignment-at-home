"""One local, resumable audit. Keep the journal private and use one writer."""
import argparse
import json
import os
from pathlib import Path
from secrets import SystemRandom
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import flexaudit
import improved
import rank
import robust
import split


def append(file,row):
    file.write(json.dumps(row,separators=(',',':'))+'\n')
    file.flush()
    os.fsync(file.fileno())


def validate(spec):
    if set(spec)!={'mode','confidence','risk'}:
        raise ValueError('need mode, confidence and risk')
    mode,x,v = (spec[k] for k in ('mode','confidence','risk'))
    if len(x)<80 or not isinstance(x,list) or not isinstance(v,list):
        raise ValueError('need two arrays and at least 80 items')
    rank.order(x,v,0)
    if mode not in ('fixed','all','bundle','banded','split-fixed','split-flex'):
        raise ValueError('unknown mode')
    return mode,x,v


def start(spec,path):
    validate(spec)
    with path.open('x',encoding='ascii') as f:
        append(f,spec)


class Tape:
    """Persist each random choice before using it. Replay in exact call order."""
    def __init__(self,file,log):
        self.file,self.log,self.pos = file,log,0
        self.fresh = SystemRandom()

    def event(self,kind,key,n,generate):
        if self.pos<len(self.log):
            tag,arg,value = self.log[self.pos]
            if (tag,arg)!=(kind,key):
                raise ValueError('inconsistent journal')
        else:
            value = generate()
        if type(value)!=int or not 0<=value<n:
            raise ValueError('invalid label or random draw')
        if self.pos>=len(self.log):
            append(self.file,[kind,key,value])
        self.pos += 1
        return value

    def randrange(self,n):
        return self.event('draw',n,n,lambda:self.fresh.randrange(n))

    def shuffle(self,items):
        for i in range(len(items)-1,0,-1):
            j = self.randrange(i+1)
            items[i],items[j] = items[j],items[i]

    def sample(self,items,k):
        pool = list(items)
        self.shuffle(pool)
        return pool[:k]


def resume(spec,path,ask):
    mode,x,v = validate(spec)
    with path.open('r+',encoding='ascii') as f:
        lines = f.readlines()
        if not lines or any(not s.endswith('\n') for s in lines):
            raise ValueError('incomplete journal, do not redraw')
        head,*log = map(json.loads,lines)
        if head!=spec:
            raise ValueError('inputs changed')
        f.seek(0,2)
        rng = Tape(f,log)
        seen = set()

        def inspect(i):
            if i in seen:
                raise ValueError('duplicate read')
            seen.add(i)
            return rng.event('label',i,2,lambda:ask(i))

        if mode=='bundle':
            out,_ = improved.audit(x,v,inspect,rng=rng)
        elif mode=='banded':
            bands,defer = robust.layout(x,v)
            out,_ = flexaudit.audit([int(t>0) for t in x],bands,defer,inspect,rng=rng)
        elif mode.startswith('split-'):
            out,_ = split.audit(x,v,inspect,adaptive=mode=='split-flex',rng=rng)
        else:
            out,_ = rank.audit(x,v,inspect,d=16 if mode=='fixed' else 0,rng=rng)
        if rng.pos<len(log):
            raise ValueError('unused journal entries')
        return dict(reads=len(seen),deferred=out.count(None),answers=out)


def ask(i):
    print(f'Exact label for zero-based index {i} (0 or 1)? ',file=sys.stderr,flush=True)
    return int(input())


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['start','resume'])
    p.add_argument('spec',type=Path)
    p.add_argument('journal',type=Path)
    a = p.parse_args()
    spec = json.loads(a.spec.read_text(encoding='utf-8-sig'))
    if a.action=='start':
        start(spec,a.journal)
    print(json.dumps(resume(spec,a.journal,ask)))
