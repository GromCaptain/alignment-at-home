"""Sharp prices when audit outcomes can change which answers are deferred."""
from fractions import Fraction as F
from functools import lru_cache
import json
from math import comb
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import optimum as o
from unknown import audit,contract


@lru_cache(maxsize=200000)
def count(a,i,t,s):
    # Miss all s flips. At least t land among the i served unread correct.
    return sum(comb(i,j)*comb(a,s-j) for j in range(max(t,0,s-a),min(i,s)+1))


def choices(m,c,w,sure):
    D = m//5
    for v in range(w+1):  # total unread wrong
        for d in range(min(D,v),min(D,c+v)+1):
            a = max(0,d-v)
            t = (m-d)//20-max(0,v-d)+1
            if sure and t<=0:
                continue
            if d>=v and d<D and (m-d)%20 and d<c+v:
                continue  # end of plateau dominates, or defer all unread
            yield a,v,d,t


def params(m,key):
    d,v,i = key
    return max(0,d-v),i,(m-d)//20-max(0,v-d)+1


def reward(key):
    d,v,i = key
    return i+max(v,d)


def solve(n,m,w,sure):
    c = n-w
    active = [0,(m-m//5)//20+1]
    active = sorted(set(s for s in active if s<=c))
    columns = list(choices(m,c,w,sure))
    def prob(key,s):
        return F(count(*params(m,key),s),comb(c,s))
    def vector(key):
        return [F(1)]+[prob(key,s) for s in active]
    def price(y):
        coeff = [(s,p/comb(c,s)) for s,p in zip(active,y[1:]) if p]
        best = None
        for a,v,d,t in columns:
            def flat(i):
                return sum(q*(count(a,i+1,t,s)-count(a,i,t,s)) for s,q in coeff)>=1
            i = audit.first(0,c-a-1,flat)
            key = d,v,i
            gain = reward(key)-y[0]-sum(q*count(a,i,t,s) for s,q in coeff)
            if best is None or gain>best[0]:
                best = gain,key
        return best
    for _ in range(c+2):
        y,lottery = o.simplex(len(active)+1,vector,price)
        worst,s = max((sum(p*prob(key,s) for key,p in lottery),s) for s in range(c+1))
        if worst<=F(1,20):
            return dict(n=n,m=m,w=w,sure=sure,reads=str(n-y[-1]),
                        dual=[str(y[0]),{str(s):str(p) for s,p in zip(active,y[1:-1]) if p}],
                        lottery=[[*key,str(p)] for key,p in lottery])
        assert s not in active
        active.append(s)
    raise AssertionError


def cases(folder):
    for rows,scores in [(o.u.panel.batch(folder),o.u.read(o.u.HERE/'readers.json')[0]),
                        (o.u.replication.batch(folder),o.u.read(o.u.HERE/'reviews.json')[0])]:
        n = len(rows)
        w = sum((x>0)!=r[-1] for x,r in zip(scores,rows,strict=True))
        for m in (n,(n+1)//2,80,20,1):
            yield n,m,w


if __name__=='__main__':
    out = []
    for case in cases(Path(sys.argv[1])):
        out.append([solve(*case,sure) for sure in (False,True)])
        print(case,*[float(F(r['reads'])) for r in out[-1]],flush=True)
    with Path(sys.argv[2]).open('x',encoding='ascii') as f:
        print(json.dumps(out,indent=2),file=f)
