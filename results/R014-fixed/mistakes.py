# SPDX-License-Identifier: Apache-2.0
"""Joint uncertainty about the original group and the criterion of loss."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fresh as f

C=Q(".0007")
A,B,H=Q("19.02"),Q(".0525"),Q(20)
CAP=50_000_000


def pointwise():
    for left,basic,extra,record,true,changed in product((0,1),repeat=6):
        r=(9*basic+extra)/Q(10) if left else Q(extra)
        target=1 if changed else r
        upper=(record*(r-Q(".8"))+Q(".7")*(record!=true)
               +Q(".9")*changed+Q(".1")*(1-extra))
        assert true*(target-Q(".8"))<=upper


def moment(g,t):
    boxes=[[f.factors(t,z,v) for v in f.balance(t,z)] for z in (0,1)]
    lo=hi=0
    for z,p,j in f.plan(g):
        d=f.weight(z)*Q(-8 if j==2 else 1,5)+C
        values=[p*d/row[j] for row in boxes[z]]
        lo+=min(values)
        hi+=max(values)
    return lo,hi


@lru_cache(None)
def tune(g):
    lo,hi=(Q(".003"),Q(".006")) if not g else (Q(".016"),Q(".020"))
    assert moment(g,lo)[1]<0<moment(g,hi)[0]
    for _ in range(64):
        t=(lo+hi)/2
        a,b=moment(g,t)
        assert a>0 or b<0
        if a>0:
            hi=t
        else:
            lo=t
    assert hi-lo<Q("1e-21")
    return lo,tuple(f.balance(lo,z)[0] for z in (0,1))


@lru_cache(None)
def factor(g,side,hurt,extra,loss,z):
    t,v=tune(g)
    pi=Q(".1") if side=="L" else Q(1)
    escape=(1-hurt)*(1-loss)
    d=Q(".2")-2*(pi if extra else 1-pi)*escape
    adjust=(2*extra-1)*v[z] if side=="L" and not hurt else 0
    return (1-t*(f.weight(z)*d+Q(".2")*extra*escape)+adjust)/(1+t*C)


def verify(g):
    t,v=tune(g)
    tab={(z,j):f.factors(t,z,v[z])[j]/(1+t*C) for z in (0,1) for j in range(4)}
    for side in "LR":
        for h,e,l,z in product((0,1),repeat=4):
            value=factor(g,side,h,e,l,z)
            assert value>0 and (g or value>=Q(".99"))
            if not (e and not h and not l):
                j=0 if h or side=="R" else 3 if e else 2-l
                assert value==tab[z,j]
    assert all(Q(".96")<x<(Q("1.006") if not g else Q("1.03")) for x in tab.values())
    pairs=[(p,tab[z,j]) for z,p,j in f.plan(g)]
    assert abs(sum(p/x for p,x in pairs)-1)<Q("1e-18")
    lo,hi=[sum(p*f.log(x)[i] for p,x in pairs) for i in (0,1)]
    assert hi-lo<Q("1e-18")
    r=sum(p*f.root_up(1/x,2) for p,x in pairs)
    assert f.log(H)[1]/2+CAP*(r-1)<f.log(Q("1e-6"))[0]
    print("group",g,"t",float(t),"log growth",float(lo))
    return lo,hi


def check():
    pointwise()
    i,j=verify(0)
    k,_=verify(1)
    lower=Q(".9")*f.log(19)[0]/(j+Q("1e-17"))
    floor=B*Q(".99")
    assert (1-floor)/(A-floor)<Q(".05")
    gross=f.log(A*Q("1.006"))[1]/i
    err=Q("1e-18")*gross/B
    l=(1-err-1/A)/(1/floor-1/A)
    h=(1+err-1/(A*Q("1.006")))/(1/B-1/(A*Q("1.006")))
    assert 0<l<h and h+Q(".000002")<Q(".05")
    first=((1-l)*f.log(A*Q("1.006"))[1]+l*f.log(B)[1])/i
    total=first+(1-l)*f.log(H*Q("1.03"))[1]/k
    assert i>0 and k>0 and lower>1814103 and total<1886326 and total/lower<Q('1.04')
    print("necessary, sufficient separate, ratio",float(lower),float(total),float(total/lower))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    check()
