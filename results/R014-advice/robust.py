# SPDX-License-Identifier: Apache-2.0
"""Small exact solver for partial calibration and report-conditional safeguards."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from matching import ROUTES, loss, solve, lines, endpoints

M = tuple(F(i,10) for i in (3,3,3,1))
D, C = F(1,4), F(1,20)
SEED = (2,1,1,2,3,0,0,1)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def unit(n,i):
    return tuple(F(i == j) for j in range(n))


def intersection(rows):
    a = [list(map(F, (*r,b))) for r,b in rows]
    for j in range(len(a)):
        k = next((k for k in range(j,len(a)) if a[k][j]),None)
        if k is None:
            return None
        a[k],a[j] = a[j],a[k]
        a[j] = [v/a[j][j] for v in a[j]]
        for k,r in enumerate(a):
            if k != j and r[j]:
                a[k] = [v-r[j]*w for v,w in zip(r,a[j])]
    return tuple(r[-1] for r in a)


def vertices(m, bounds):
    """Four unknown Y=1 masses in XS order. Each bound is (row, upper)."""
    if len(m)!=4 or min(m)<0 or sum(m)!=1:
        raise ValueError("invalid XS masses")
    rows = list(bounds)
    for i,mi in enumerate(m):
        rows.extend([(unit(4,i),mi),(tuple(-v for v in unit(4,i)),0)])
    out = set()
    for active in combinations(rows,4):
        t = intersection(active)
        if t is not None and all(dot(r,t)<=b for r,b in rows):
            out.add(tuple(v for mi,ti in zip(m,t) for v in (mi-ti,ti)))
    if not out:
        raise ValueError("inconsistent evidence")
    return sorted(out)


def maximize(rows, obj):
    """Max obj.x for x>=0 and A.x<=b with b>=0. Bland pivots, slack basis."""
    n,k = len(obj),len(rows)
    a = [list(map(F, (*r,*unit(k,i),b))) for i,(r,b) in enumerate(rows)]
    if any(r[-1]<0 for r in a):
        raise ValueError("origin must be feasible")
    z = [-F(v) for v in obj]+[F(0)]*(k+1)
    basis = list(range(n,n+k))
    while True:
        j = next((j for j,v in enumerate(z[:-1]) if v<0),None)
        if j is None:
            break
        choices = [(r[-1]/r[j],basis[i],i) for i,r in enumerate(a) if r[j]>0]
        if not choices:
            raise ValueError("unbounded")
        i = min(choices)[2]
        basis[i] = j
        a[i] = [v/a[i][j] for v in a[i]]
        for r in [*a,z]:
            if r is not a[i] and r[j]:
                coeff = r[j]
                for h,v in enumerate(a[i]):
                    if v:
                        r[h] -= coeff*v
    x = [F(0)]*(n+k)
    for j,r in zip(basis,a):
        x[j] = r[-1]
    x,y = x[:n],z[n:-1]
    # Weak duality gives global optimality independently of the pivot path.
    assert min(x+y)>=0 and all(dot(r,x)<=b for r,b in rows)
    assert all(sum(yi*r[j] for yi,(r,_) in zip(y,rows))>=v for j,v in enumerate(obj))
    assert dot(obj,x)==z[-1]==dot(y,[b for _,b in rows])
    return z[-1],x,y


def game(worlds,c=C,d=D,h=None,allow=lambda x,r:True):
    """Return guaranteed gain, non-default probabilities and dual weights."""
    routes = [(x,r) for x in range(2) for r in ROUTES if r!="-" and allow(x,r)]
    rows = [([int(i==x) for i,r in routes]+[0],1) for x in range(2)]
    tags = ["mass 0","mass 1"]
    for j,w in enumerate(worlds):
        assert min(w)>=0 and sum(w)==1
        g = [d-loss((r,"-") if x==0 else ("-",r),w,d,c) for x,r in routes]
        rows.append(([-v for v in g]+[1],0))
        tags.append(f"world {j}")
        if h is not None:
            for x in range(2):
                rows.append(([-v if i==x else 0 for (i,r),v in zip(routes,g)]+[0],
                             h*sum(w[4*x:4*x+4])))
                tags.append(f"cap {x} world {j}")
    v,p,q = maximize(rows,[0]*len(routes)+[1])
    return v,{r:str(u) for r,u in zip(routes,p[:-1]) if u},{t:str(u) for t,u in zip(tags,q) if u}


def evidence(delta=0):
    # e = m01 + m11 + t00 - t01 + t10 - t11. b = t10 + t11.
    return [((1,-1,1,-1),F(1,5)+delta-M[1]-M[3]),((0,0,1,1),F(1,10)+delta)]


def formula(c,delta,h):
    g = max(0,F(1,20)-7*c/10-delta)
    k = F(1,40)+2*c/5+delta
    return g*(1 if h is None else min(1,2*h/(5*k)))


def normalized(w):
    return tuple(F(v,sum(w)) for v in w)


def main():
    full = list(map(normalized,endpoints(SEED)))
    loose = vertices(M,evidence())
    for name,ws,opts in [
        ("all pairs",full,{}),("two bounds",loose,{}),
        ("only e",vertices(M,evidence()[:1]),{}),
        ("only b",vertices(M,evidence()[1:]),{}),
        ("respect X or defer, all pairs",full,dict(allow=lambda x,r:"BA"[x] not in r)),
        ("respect X or defer, two bounds",loose,dict(allow=lambda x,r:"BA"[x] not in r)),
        ("cap .03",loose,dict(h=F(3,100))),
        ("slack .01 and cap .03",vertices(M,evidence(F(1,100))),dict(h=F(3,100)))
    ]:
        print(name,len(ws),*game(ws,**opts))
    for delta in map(F,("0",".01",".015",".02",".05",".2")):
        ws = vertices(M,evidence(delta))
        for c in (F(0),F(1,40),C,F(1,14),F(1,10)):
            for h in (None,F(0),F(3,100),F(9,80)):
                assert game(ws,c,h=h)[0]==formula(c,delta,h)
    rows = lines(full,D,C)
    assert min(map(max,rows.values()))==D
    assert solve(rows)[0]==F(47,200)
    # Force buying in both strata (including paying to ignore S).
    buy = {p:r for p,r in rows.items() if all(len(x)==2 for x in p)}
    print("forced purchase loss",solve(buy))
    assert solve(buy)[0]==D
    print("120 frontier checks and exact dual certificates passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    main()
