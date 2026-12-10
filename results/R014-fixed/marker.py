# SPDX-License-Identifier: Apache-2.0
"""One pre-existing bit, separate samples, no limit on report switching."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from transport import solve,dot,read

A,S,Q = F(2,27),F(".20"),F(".30")
M = [F(".94"),F(".02"),F(".04")]
FLAG = [F(".04"),F(".02"),F(".04")]


def rate(q):
    if q<=A:
        return F(".90")
    return S+F(".10")+(6*(q-S) if q>=S else F(".60")*(S-q)/(S-A))


def columns(strength,flag):
    marked = [strength*f+(1-strength)*m/10 for f,m in zip(FLAG,M)]
    return marked if flag else [m-x for m,x in zip(M,marked)]


def gains(w,q):
    # Rows: implement 0, implement 1, return. Columns: Y=W, Y!=W,
    # Y!=W with protected return. Arm fees apply on every disposition.
    return [[q*((F(1,4)-(x!=y) if x!=2 else 0)-F(".05"))
             +(1-q)*(F(".03")-F(r,4))
             for y,r in [(w,0),(1-w,0),(1-w,1)]] for x in range(3)]


def tables(q,strength,p=None):
    if p is None:
        p = rate(q)
    for w in (0,1):
        share = F(".04") if w else F(".96")
        for flag in (0,1):
            b = [v/2 for v in columns(strength,flag)]
            mass = sum(b)
            a = [mass*share*p,mass*(1-share)*p,mass*(1-p)]
            yield a,b,mass*share,gains(w,q)


def case(q,strength):
    return {"strata":[dict(name=f"W={i//2}, flag={i%2}",rows=a,cols=b,group=h,gain=c)
                       for i,(a,b,h,c) in enumerate(tables(q,strength))]}


def floor(q,strength,source=tables):
    return 2*sum(solve(*row)[0] for row in source(q,strength))


def quadratic(a,m,b,allow_zero=False):
    # Bernstein coefficients on [0,1] for samples at 0,1/2,1.
    k = 2*m-(a+b)/2
    return min(a,b)>=0 and k>0 and (allow_zero or min(a,b)>0)


def segment(left,right,strength,depth=0,source=tables):
    # Interpolate feasible prices, then bound the quadratic dual value.
    ends = [list(source(q,strength)) for q in (left,right)]
    mid = F(0)
    for first,last in zip(*ends):
        _,_,t,u,v = solve(*first)
        _,_,s,y,z = solve(*last)
        avg = lambda p,r:[(i+j)/2 for i,j in zip(p,r)]
        mid += (t+s)*first[2]/2-dot(avg(first[0],last[0]),avg(u,y))-dot(first[1],avg(v,z))
    lo,hi = floor(left,strength,source),floor(right,strength,source)
    if quadratic(lo,2*mid,hi,True):
        return [(left,right,lo,2*mid,hi)]
    assert depth<20
    middle = (left+right)/2
    return segment(left,middle,strength,depth+1,source)+segment(middle,right,strength,depth+1,source)


def critical():
    x,y = F(".69"),F(".70")
    lo,hi = floor(S,x),floor(S,y)
    assert lo<0<hi
    root = x-lo*(y-x)/(hi-lo)
    assert floor(S,root)==0
    for q,r in [(A,S),(S,Q)]:
        pieces = segment(q,r,root)
        for l,h,a,m,b in pieces:
            assert (a>0 or l==S) and (b>0 or h==S)
        print("quadratic pieces",len(pieces))
    return root


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    root = critical()
    print("critical strength",root,float(root))
    for j in range(11):
        strength = F(j,10)
        print(strength,*[float(floor(q,strength)) for q in (A,S,Q)])
    data = case(S,F(".8"))
    assert read(json.loads(json.dumps(data,default=str)))["lower_mean"]==F(".0028")
