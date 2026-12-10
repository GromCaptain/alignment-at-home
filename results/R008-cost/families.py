"""Additional edited-caption diagnostic. Generate questions or check local estimates."""
import argparse
from fractions import Fraction as Q
from math import comb
import hashlib
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import context
import improved
import inputs
import rank
import reserve
import robust
import split
import terminal


def partial(x,e,first,score,captions,p):
    """Expected fixed rank cost under independent per-caption context availability."""
    ids = rank.order(x,first,16)
    n = len(ids)
    choices = {i:([(first[i],1-p),(score[i],p)] if i in captions else [(first[i],1)])
               for i in ids}
    def key(i,v):
        return -v,abs(x[i]),i
    hits = [j for j in ids if e[j]]
    survival = [sum(t*Q(comb(u,b+1),comb(n,b+1)) for u,t in rank.sizes(n,4))
                for b in range(min(n,len(hits)+1))]
    saved = 0
    for i in ids:
        for v,t in choices[i]:
            poly = [Q(1)]
            for j in hits:
                if j==i:
                    continue
                later = sum(q for z,q in choices[j] if key(j,z)>key(i,v))
                poly = [a*(1-later)+b*later for a,b in zip(poly+[0],[0]+poly)]
            saved += t*sum(a*b for a,b in zip(poly,survival))
    return n-saved


def questions(folder):
    batch = reserve.panels(folder)[-1]
    packet = context.enrich(folder,[batch],[[1]*len(batch)],['test'])
    out = []
    for line in packet:
        _,s,p,h,_,extra = json.loads(line)
        if s!='cad':
            continue
        (a,b),edits = extra
        ps = sorted(t for t,u in edits if u==b)
        hs = sorted(u for t,u in edits if t==a)
        assert len(ps)==len(hs)==2
        target = [(a,b),(ps[0],b),(ps[1],b),(a,hs[0]),(a,hs[1])].index((p,h))
        out.append(json.dumps([len(out)+1,target,a,b,*ps,*hs]))
    return ('\n'.join(out)+'\n').encode('ascii')


def report(folder,estimates):
    _,rows,first,_ = list(robust.extra(folder))[-1]
    ids = [i for i,r in enumerate(rows) if r[0]=='cad']
    if (len(estimates)!=len(ids) or
            any(type(v)!=int or not 0<=v<=100 for v in estimates)):
        raise ValueError('need one integer entailment estimate per family, 0 to 100')
    score = list(first)
    for i,p in zip(ids,estimates,strict=True):
        score[i] = 100-p if rows[i][-2]>0 else p
    print('SHA256 of compact JSON estimates without newline',
          hashlib.sha256(json.dumps(estimates,separators=(',',':')).encode()).hexdigest())
    x = [r[-2] for r in rows]
    e = [int((r[-2]>0)!=r[-1]) for r in rows]
    for p in (Q(0),Q(1,4),Q(1,2),Q(3,4),Q(9,10),Q(1)):
        cost = partial(x,e,first,score,set(ids),p)
        if p in (0,1):
            assert cost==rank.mean([e[i] for i in rank.order(x,score if p else first,16)],4)
        print('context availability, expected fixed reads',float(p),float(cost))
    for cut in (5,10,15,20,50):
        print('cut, flagged, fixed and flexible split reads',cut,sum(v>=cut for v in score),
              *[float(split.replay(x,score,e,b,cut)[0]) for b in (False,True)])
    for name,keep in [('captions',ids),('whole',range(len(rows)))]:
        x = [rows[i][-2] for i in keep]
        e = [int((rows[i][-2]>0)!=rows[i][-1]) for i in keep]
        for method,s in [('first',first),('family',score)]:
            v = [s[i] for i in keep]
            print(name,method,'n, wrong, flagged, caught',len(x),sum(e),
                  sum(t>=50 for t in v),sum(y for y,t in zip(e,v) if t>=50))
            for adaptive in (False,True):
                d = 0 if adaptive else 16
                bits = [e[i] for i in rank.order(x,v,d)]
                print('adaptive' if adaptive else 'fixed','wrong',sum(bits),
                      'rank, banded',float(rank.mean(bits,5-int(d>0))),
                      float(robust.replay(x,v,e,d)[0]))
                for sure in (True,False):
                    _,_,floor = split.plan(len(bits),sum(bits),adaptive,sure)
                    cost,bad,q = split.replay(x,v,e,adaptive,sure=sure)
                    print('sure mode',sure,'floor, split, failure, cleanup',
                          *map(float,(floor,cost,bad,q)))
            print('bundle, terminal',float(improved.mean(e,x,v)),
                  float(terminal.replay(e,x,v)[0]))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--questions',type=Path)
    g.add_argument('--estimates',type=Path)
    a = p.parse_args()
    if a.questions:
        with a.questions.open('xb') as f:
            f.write(questions(a.data))
    else:
        report(a.data,json.loads(a.estimates.read_text(encoding='utf-8-sig')))
