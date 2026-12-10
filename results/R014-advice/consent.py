# SPDX-License-Identifier: Apache-2.0
"""Fresh permission. Check adverse worlds, capped optima and a rate test."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import test
from matching import ROUTES
from robust import maximize, D


def family(t,delta):
    return tuple(x/10 for x in (2+t,1-t,1-t,2+t,3-t-10*delta,t+10*delta,t,1-t))


def gain(x,route,t,c,delta,v,first=False):
    # Designated cases decline the correct plan only.
    z = family(t,delta)
    blocked = (0,3) if first else (4,)
    assert min(z)>=0 and all(z[i]>=v for i in blocked) and sum(z)==1
    result = F(0)
    for i,m in enumerate(z):
        if i>>2!=x:
            continue
        ask = len(route)==2
        a = route[(i>>1)&1] if ask else route
        if ask:
            result -= c*m
        if a!="-":
            executed = m-(v if i in blocked and a=="AB"[i&1] else 0)
            result += executed*(D-int(a!="AB"[i&1]))
    return result


def check(c,delta,v):
    g = F(".05")-7*c/10-delta-v/4
    k = F(".025")+2*c/5+delta+v/4
    assert g>=0
    t = F(".25")+3*c
    pivot = (k*t+g)/(k+g)
    assert t<=pivot<=1
    routes = [(x,r) for x in range(2) for r in ROUTES if r!="-"]
    gains = {u:[gain(x,r,u,c,delta,v) for x,r in routes] for u in (t,pivot,F(1))}
    for (x,r),a,b,z in zip(routes,gains[t],gains[pivot],gains[F(1)]):
        assert (g+k)*b==k*a+g*z
        if x==0:
            assert a<=0
        else:
            assert a<=g and b<=0
    for h in (F(0),F(".03"),5*k/2,F(1)):
        f = min(F(1),2*h/(5*k))
        p = [f/2 if (x,r)==(0,"AB") else f if (x,r)==(1,"A-") else 0
             for x,r in routes]+[f*g]
        rows = [([int(i==x) for i,r in routes]+[0],1) for x in range(2)]
        for u in (t,F(1)):
            rows.append(([-a for a in gains[u]]+[1],0))
            for x,m in enumerate((F(".6"),F(".4"))):
                rows.append(([-a if i==x else 0 for (i,r),a in zip(routes,gains[u])]+[0],h*m))
        assert all(sum(a*b for a,b in zip(row,p))<=rhs for row,rhs in rows)
        assert maximize(rows,[0]*len(routes)+[1])[0]==f*g


def joint():
    for v in map(F,("0",".012",".02",".03",".031")):
        for first in (True,False):
            edge = F(".20")-5*v/6 if first else F(".15")+5*v/6
            sign = 1 if first else -1
            p = edge+sign*F(1,10000) if v<=F(".03") else F(".175")
            t = 1-3*p
            x = 0 if first else 1
            def value(r):
                return gain(x,r,t,F(".05"),F(0),v,first)
            assert max(map(value,ROUTES))==0
            assert all(value(r)<0 for r in ROUTES if len(r)==2)
            if first:
                assert value("A")<0 and value("B")<0
                assert value("AB")/2==F(".06")-F(".30")*p-v/4
            else:
                assert value("A-")==F(".30")*p-F(".045")-v/4
    print("10 joint adverse laws checked")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    joint()
    for c in (F(0),F(".05"),F(1,14)):
        for fraction in (F(0),F(1,2),F(1)):
            delta = fraction*(F(".05")-7*c/10)
            limit = 4*(F(".05")-7*c/10-delta)
            for v in (F(0),limit/3,limit):
                check(c,delta,v)
    print("108 two-world checks passed, including repeated boundaries")
    test(1000,F(".06"),F(".04"))
