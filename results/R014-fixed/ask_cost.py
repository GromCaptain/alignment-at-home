# SPDX-License-Identifier: Apache-2.0
"""A nearly minimum enrollment test when asking changes behavior."""
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fresh
from asking import g

v,delta=F(".01"),F(".002")
c=F(".332")-g+delta/2
p=(F(".44"),F(".196")-F(".056")*v,F(".364")+F(".056")*v)
d=tuple(s-c for s in (F(".5"),F("1.5"),F("-.5")))
t=F(".00186579013426204534")
a=F(".05260")
b=20-19*a*F(".9984")
cap=80_000_000


def rows(k):
    return [1+k*x for x in d]


def masses(k):
    return [w/z for w,z in zip(p,rows(k))]


def moment(k):
    return sum(w*x for w,x in zip(masses(k),d))


def check():
    eps=F("1e-17")
    assert moment(t-eps)>0>moment(t+eps)
    bounds=list(zip(masses(t-eps),masses(t+eps)))
    for m in bounds[0]:
        for y in bounds[1]:
            for n in bounds[2]:
                small=F(".2")-(3*y-n)/2
                assert F(".198")<small/m<F(".208")
                assert 0<F(".088")+g-small<delta
                assert 0<m-small-(F(".352")-g)<delta
    z=rows(t)
    lo,hi=F(".9984"),F("1.0022")
    assert lo<min(z)<=max(z)<hi
    i,j=[sum(w*fresh.log(x)[k] for w,x in zip(p,z)) for k in (0,1)]
    lower=F(".9")*fresh.log(19)[0]/(j+2*eps)
    r=sum(w*fresh.root_up(1/x,2) for w,x in zip(p,z))
    assert fresh.log(b)[1]/2+cap*(r-1)<fresh.log(F("1e-6"))[0]
    err=abs(sum(masses(t))-1)*fresh.log(b*hi)[1]/(i*a)
    l=(1-err-1/b)/(1/(a*lo)-1/b)
    h=(1+err-1/(b*hi))/(1/a-1/(b*hi))
    assert 0<l<h and h+F("1e-6")<F(".05")
    upper=((1-l)*fresh.log(b*hi)[1]+l*fresh.log(a)[1])/i
    assert lower>2866444 and upper<2869490 and upper/lower<F('1.0011')
    print("information, failure bounds",float(i),float(l),float(h))
    print("mean enrollment lower, upper, ratio",float(lower),float(upper),float(upper/lower))


def replay(lines):
    z=rows(t)
    w=fresh.Product()
    for line in lines:
        s=line.strip()
        if s not in ("D","1","0"):
            raise ValueError("use D or one privatized bit on each line")
        w.add(z[("D","1","0").index(s)])
        if w.compare(b)>=0:
            return "certificate",w.n
        if w.compare(a)<=0 or w.n==cap:
            return "stop without certificate",w.n
    return "unfinished",w.n


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("enable assertions")
    if len(sys.argv)==1:
        check()
    elif sys.argv[1:]==["replay"]:
        print(*replay(sys.stdin))
    else:
        raise SystemExit("usage: python -I ask_cost.py [replay]")
