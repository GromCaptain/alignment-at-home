# SPDX-License-Identifier: Apache-2.0
"""Private collection design and exact bounds for collect.md."""
from fractions import Fraction as F
from pathlib import Path
import sys
from itertools import product
from math import ceil, factorial
sys.path.insert(0,str(Path(__file__).resolve().parent))
from long_audit import log_bounds

half=F(1,2)
t=F(49,180)
A=F(".28")
u=(A-t/5)*F(5,4)
low=F(".0523")
outside=F(".88")
floor=low*outside
high=20-19*floor


def masses(side,extra,c):
    if side=="R":
        c=half-c
    if extra:
        return [c,0,F(".30")-c,F(".20")]
    return [F(".05"),c-F(".05"),0,half-c]


def rr(small,one):
    return F(3 if small==one else 1,4)


def factor(side,extra,index):
    # Cell indices (early loss, final loss) = 01, 00, 11, 10.
    plan=masses(side,extra,A)[index]
    s=masses(side,extra,t)[index]/5
    l=masses(side,extra,u)[index]*4/5
    assert s+l==plan
    if not plan:
        return (outside,outside)
    return tuple(plan*(rr(1,b)+4*rr(0,b))/(5*(s*rr(1,b)+l*rr(0,b)))
                 for b in (0,1))


def means(pair):
    return tuple(sum(rr(s,b)*pair[b] for b in (0,1)) for s in (0,1))


vertices=[(F(".8"),0),(0,0),(0,F(".8")),(F(".5"),F(".5"))]


def cells(x,y):
    rows=[]
    for side,p in (("L",x),("R",y)):
        for extra,w in ((1,p),(0,1-p)):
            for j,m in enumerate(masses(side,extra,A)):
                a,b=factor(side,extra,j)
                if a==b or w*m==0:
                    continue
                assert F(".9")<=min(a,b)<=max(a,b)<=F(117,110)
                lo,hi=[(13*log_bounds(a)[i]+7*log_bounds(b)[i])/20 for i in (0,1)]
                rows.append((lo,hi,w*m,side,extra,j,a,b))
    rows.sort(reverse=True)
    for r,s in zip(rows,rows[1:]):
        assert r[0]>s[1] or r[-2:]==s[-2:]
    return rows


def envelope(rows,budget):
    # Compare sums symbolically first, cancelling identical log pairs.
    terms={}
    for lo,hi,m,side,e,j,a,b in rows:
        take=min(m,budget)
        terms[a,b]=terms.get((a,b),0)+take
        budget-=take
    return terms


def dominates(rows,other):
    breaks={F(0),F(1)}
    for seq in (rows,other):
        t=0
        for row in seq:
            t+=row[2]
            breaks.add(t)
    for t in breaks:
        lhs,rhs=envelope(rows,t),envelope(other,t)
        gap=0
        for a,b in lhs.keys()|rhs.keys():
            w=lhs.get((a,b),0)-rhs.get((a,b),0)
            i=int(w<0)
            gap+=w*(13*log_bounds(a)[i]+7*log_bounds(b)[i])/20
        assert gap>=0,(t,float(gap))


def gradients():
    for side,extra in product("LR",(0,1)):
        for bits in product((0,1),repeat=4):
            pairs=[]
            for j,query in enumerate(bits):
                z=factor(side,extra,j)
                pairs.append(z if query or z[0]==z[1] else (1,1))
            for small in (0,1):
                a,b,d,e=[means(pair)[small] for pair in pairs]
                sign=1 if (side=="L")==bool(small) else -1
                if extra:
                    assert sign*(d-a)<=0 and b<=e
                else:
                    assert sign*(b-e)>=0 and b+d<=a+e


def design(budget):
    if not 0<budget<=1:
        raise ValueError("use a positive fraction at most one")
    left=budget
    out={}
    for _,_,m,s,e,j,*_ in cells(*vertices[0]):
        take=min(left,m)
        out[s,e,j]=take/m
        left-=take
    return out



def check():
    gradients()
    rows=cells(*vertices[0])
    for xy in vertices[1:]:
        dominates(rows,cells(*xy))
    need=F(".9")*(4*log_bounds(F(2))[0]+log_bounds(F(19,16))[0])
    mx=F(117,110)
    fail_hi=(1-1/(high*mx))/(1/low-1/(high*mx))
    fail_lo=(1-1/high)/(1/(low*F(".9"))-1/high)
    assert fail_hi<F(".04986") and high<20
    # E W^{-1/2} at cap at most exp(-11.5).
    assert sum(F("11.5")**i/factorial(i) for i in range(32))>50000
    upper_log_high=4*log_bounds(F(2))[1]+log_bounds(high*mx/16)[1]
    upper_log_low=log_bounds(16*low)[1]-4*log_bounds(F(2))[0]
    cost=(1-fail_lo)*upper_log_high+fail_lo*upper_log_low
    assert cost<F("2.747") and F("2.747001")/need<F("1.037")
    lo=hi=rate=0
    for l,h,m,s,e,j,a,b in rows:
        rate+=m
        lo+=l*m
        hi+=h*m
        assert h/l<F("1.0000001") and l>0
        print(s,e,j,"rate",rate,"information",float(lo),
              "mean histories above",float(need/hi),"below",float(F("2.747")/lo))
    assert design(F(".008"))["L",1,2]==F(".5")


def table(budget):
    probs=design(budget)
    info=sum(l*m*probs[s,e,j] for l,h,m,s,e,j,a,b in cells(*vertices[0]))
    print("history cap",ceil(50/info),"stop below or at",low,"pass above or at",high)
    print("branch early-loss extra final-loss | query probability | withholding input | factors")
    for s,e,j in product("LR",(0,1),range(4)):
        if s=="R" and e:
            continue
        a,b=factor(s,e,j)
        q=probs.get((s,e,j),0)
        if q or a!=1 and a==b:
            print(s,j//2,e,1-j%2,"|",q,"|",int(b<a),"|",a,b)
    print("Other supported histories multiply by one without querying.")
    print("Skipped random queries also multiply by one. Equal .88 factors always apply.")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    if len(sys.argv)==1:
        check()
    elif len(sys.argv)==2:
        table(F(sys.argv[1]))
    else:
        raise SystemExit("usage: python -I collect.py [positive query fraction up to one]")
