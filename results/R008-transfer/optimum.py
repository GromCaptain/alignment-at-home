"""Exact pointwise inspection prices. Standard library, rational column generation."""
from fractions import Fraction as F
import json
from math import comb
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unknown as u


def options(w,l,sure):
    # All v>l have identical constraints. Only the largest can improve the objective.
    return list(range(min(w,l)+1))+([w] if w>l and not sure else [])


def col(c,l,i,j):
    return [F(1)]+[F(comb(i,s),comb(c,s)) if j+s>l else F(0)
                  for s in range(min(c,l+1)+1)]


def price(c,w,l,sure,y):
    # For fixed unread mistakes j the reduced reward is discretely concave
    # in unread correct i. Find the first maximizer from forward increments.
    best = None
    for j in options(w,l,sure):
        start = max(1,l+1-j)
        coef = [(s,y[s+1]/comb(c,s)) for s in range(start,len(y)-1) if y[s+1]]
        def flat(i):
            return sum(q*comb(i,s-1) for s,q in coef)>=1
        i = u.audit.first(0,c-1,flat)
        gain = i+j-sum(a*b for a,b in zip(y,col(c,l,i,j)))
        best = max(best or (gain,i,j),(gain,i,j))
    return best


def solve(k,w,l,sure=False):
    c = k-w
    def choose(y):
        gain,i,j = price(c,w,l,sure,y)
        return gain,(i,j)
    dual,lottery = simplex(min(c,l+1)+2,lambda key:col(c,l,*key),choose)
    return dict(k=k,w=w,limit=l,sure=sure,reads=str(k-dual[-1]),
                dual=list(map(str,dual[:-1])),lottery=[[i,j,str(p)] for (i,j),p in lottery])


def simplex(m,vector,choose):
    unit = [[F(int(i==j)) for j in range(m)] for i in range(m)]
    # Each row holds B inverse and the current basic mass. Start with slacks.
    rows = [v+[F(1) if i==0 else F(1,20)] for i,v in enumerate(unit)]
    basis = [(-1,i) for i in range(m)]
    dual = [F(0)]*(m+1)
    for iteration in range(5000):
        y = dual[:-1]
        if min(y)<0:
            j = y.index(min(y))
            entering,a,gain = (-1,j),unit[j],-y[j]
        else:
            gain,entering = choose(y)
            if gain<=0:
                return dual,[(key,r[-1]) for key,r in zip(basis,rows) if key[0]>=0 and r[-1]]
            a = vector(entering)
        h = [sum(x*b for x,b in zip(r,a)) for r in rows]
        # Lexicographic ratio breaks degenerate ties.
        pivot = min((i for i in range(m) if h[i]>0),
                    key=lambda i:[x/h[i] for x in [rows[i][-1]]+rows[i][:-1]])
        p = [x/h[pivot] for x in rows[pivot]]
        for i in range(m):
            if h[i]:
                rows[i] = [x-h[i]*b for x,b in zip(rows[i],p)]
        rows[pivot] = p
        basis[pivot] = entering
        dual = [x+gain*b for x,b in zip(dual,p)]
    raise ArithmeticError('iteration cap')


def cases(folder):
    for rows,scores in [(u.panel.batch(folder),u.read(u.HERE/'readers.json')[0]),
                        (u.replication.batch(folder),u.read(u.HERE/'reviews.json')[0])]:
        n = len(rows)
        order = sorted(range(n),key=lambda i:-abs(scores[i]))
        for m in (n,(n+1)//2,80,20,1):
            k,l = u.contract(n,m)
            w = sum((scores[i]>0)!=rows[i][-1] for i in order[:k])
            yield n,m,k,w,l


if __name__=='__main__':
    out = []
    for n,m,k,w,l in cases(Path(sys.argv[1])):
        out.append([solve(k,w,l,sure) for sure in (False,True)])
        print(n,m,*[float(F(r['reads'])) for r in out[-1]],flush=True)
    with Path(sys.argv[2]).open('x',encoding='ascii') as f:
        print(json.dumps(out,indent=2),file=f)
